"""MCP tools setup and initialization."""
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from .config import MCP_SERVERS

# Global variable to store tools
_tools_cache = None
_client = None

async def initialize_mcp_tools():
    """
    Initialize and retrieve tools from MCP servers.

    Returns:
        list: List of LangChain-compatible tools from both HRMS and Accounting MCP servers
    """
    global _tools_cache, _client

    if _tools_cache is not None:
        return _tools_cache

    # Create MultiServerMCPClient with both servers
    _client = MultiServerMCPClient(MCP_SERVERS)

    # Get all tools from both MCP servers
    tools = await _client.get_tools()

    _tools_cache = tools
    return tools

def get_tools():
    """
    Synchronous wrapper to get MCP tools.
    Uses asyncio.run which may block - for LangGraph dev use --allow-blocking flag.

    Returns:
        list: List of LangChain-compatible tools
    """
    try:
        # Try to get running loop
        loop = asyncio.get_running_loop()
    except RuntimeError:
        # No running loop, safe to use asyncio.run
        return asyncio.run(initialize_mcp_tools())
    else:
        # Running in async context, use run_in_executor
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future = executor.submit(lambda: asyncio.run(initialize_mcp_tools()))
            return future.result()
