"""LangGraph workflow definition for Workforce Management Agent."""
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from .agent import agent_node, tools

# Build the workforce management agent graph
builder = StateGraph(MessagesState)

# Add nodes
builder.add_node("agent", agent_node)
builder.add_node("tools", ToolNode(tools))  # ToolNode handles async tool invocation

# Add edges
builder.add_edge(START, "agent")

# Conditional edge: use built-in tools_condition for proper async handling
builder.add_conditional_edges("agent", tools_condition)

# After tools execute, loop back to agent
builder.add_edge("tools", "agent")

# Compile the graph
graph = builder.compile()
