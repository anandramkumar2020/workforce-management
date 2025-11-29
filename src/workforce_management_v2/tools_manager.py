"""MCP Tools Manager for Workforce Management Agent V2."""
import asyncio
from typing import List, Optional
from langchain_mcp_adapters.client import MultiServerMCPClient


class MCPToolsManager:
    """
    Manager class for MCP (Model Context Protocol) tools.

    This class handles initialization and caching of tools from multiple MCP servers.
    It manages connections to both HRMS and Accounting MCP servers and provides
    a unified interface for accessing all available tools.

    Attributes:
        mcp_servers_config (dict): Configuration for MCP server connections
        _tools_cache (Optional[List]): Cached list of tools to avoid re-initialization
        _client (Optional[MultiServerMCPClient]): MCP client instance
    """

    def __init__(self, mcp_servers_config: dict):
        """
        Initialize the MCPToolsManager.

        Args:
            mcp_servers_config: Dictionary containing MCP server configurations
        """
        self.mcp_servers_config = mcp_servers_config
        self._tools_cache: Optional[List] = None
        self._client: Optional[MultiServerMCPClient] = None

    async def initialize_tools(self) -> List:
        """
        Initialize and retrieve tools from MCP servers asynchronously.

        Connects to configured MCP servers (HRMS and Accounting) and retrieves
        all available tools. Results are cached to avoid repeated initialization.

        Returns:
            List of LangChain-compatible tools from both MCP servers
        """
        if self._tools_cache is not None:
            return self._tools_cache

        # Create MultiServerMCPClient with both servers
        self._client = MultiServerMCPClient(self.mcp_servers_config)

        # Get all tools from both MCP servers
        tools = await self._client.get_tools()

        self._tools_cache = tools
        return tools

    def get_tools_sync(self) -> List:
        """
        Synchronous wrapper to get MCP tools (DEPRECATED - use for backwards compatibility only).

        This method uses asyncio.run which blocks. For LangGraph dev, use --allow-blocking flag
        or preferably refactor to use async initialize_tools() directly.

        Returns:
            List of LangChain-compatible tools

        Note:
            This method handles both cases:
            - No running event loop: uses asyncio.run()
            - Existing event loop: uses run_in_executor to avoid conflicts
        """
        try:
            # Try to get running loop
            loop = asyncio.get_running_loop()
        except RuntimeError:
            # No running loop, safe to use asyncio.run
            return asyncio.run(self.initialize_tools())
        else:
            # Running in async context, use run_in_executor
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(lambda: asyncio.run(self.initialize_tools()))
                return future.result()

    # Alias for backwards compatibility
    get_tools = get_tools_sync
