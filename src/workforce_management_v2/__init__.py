"""
Workforce Management V2 - Class-Based Architecture

This version refactors the original implementation into a class-based architecture
familiar to C++/Java developers, with clear separation of concerns.

Key Concepts:
- WorkforceAgent: The actual agent (LLM + Tools + System Prompt)
- reasoning_node: A graph node that uses the WorkforceAgent (not the agent itself)
- WorkflowGraph: LangGraph orchestration builder
"""

from .agent import WorkforceAgent
from .graph_builder import WorkflowGraph
from .config import AgentConfiguration
from .tools_manager import MCPToolsManager

__all__ = [
    "WorkforceAgent",
    "WorkflowGraph",
    "AgentConfiguration",
    "MCPToolsManager",
]
