"""Agent node implementation with MessagesState."""
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage
from langgraph.graph import MessagesState

from .config import MODEL_NAME, OPENAI_API_KEY, SYSTEM_PROMPT
from .tools import get_tools

# Initialize LLM
llm_instance = ChatOpenAI(
    model=MODEL_NAME,
    api_key=OPENAI_API_KEY,
    temperature=0
)

# Get MCP tools
tools = get_tools()

async def agent_node(state: MessagesState) -> Dict[str, Any]:
    """
    Main async agent node that processes user messages and decides which tools to call.

    This node:
    1. Adds system prompt to guide agent behavior
    2. Binds all MCP tools to the LLM
    3. Asynchronously invokes LLM with conversation history
    4. Returns AI response (may include tool calls)

    Args:
        state: MessagesState containing conversation history

    Returns:
        Dict with updated messages
    """
    # Create system message with workforce management instructions
    system_message = SystemMessage(content=SYSTEM_PROMPT)

    # Bind all MCP tools to LLM
    llm = llm_instance.bind_tools(tools)

    # Async invoke LLM with system message and conversation history
    response = await llm.ainvoke([system_message] + state["messages"])

    # Return updated messages
    return {"messages": [response]}
