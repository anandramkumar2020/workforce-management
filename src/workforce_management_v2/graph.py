"""
Main entry point for Workforce Management Agent V2.

This module creates and exports the LangGraph workflow instance.
It's the entry point referenced in langgraph.json for LangGraph Studio.
"""
from langchain_openai import ChatOpenAI

from .config import AgentConfiguration
from .tools_manager import MCPToolsManager
from .agent import WorkforceAgent
from .graph_builder import WorkflowGraph


def create_graph():
    """
    Create and return the compiled LangGraph workflow.

    This function is called lazily to avoid blocking initialization
    at module import time.

    Returns:
        Compiled LangGraph instance
    """
    # Initialize configuration
    config = AgentConfiguration()

    # Initialize tools manager and get tools
    tools_manager = MCPToolsManager(config.mcp_servers)
    tools = tools_manager.get_tools()

    # Create the LLM brain for the agent
    llm_brain = ChatOpenAI(
        model=config.model_name,
        api_key=config.openai_api_key,
        temperature=0
    )

    # Create the WorkforceAgent (the actual agent)
    # Agent = Brain (LLM) + Capabilities (Tools) + Instructions (System Prompt)
    workforce_agent = WorkforceAgent(
        brain=llm_brain,
        capabilities=tools,
        instructions=config.system_prompt
    )

    # Build the LangGraph workflow
    workflow_builder = WorkflowGraph(
        agent=workforce_agent,
        tools=tools
    )

    # Compile and return the graph
    return workflow_builder.build_graph()


# Create the graph instance (this is what LangGraph Studio will use)
graph = create_graph()
