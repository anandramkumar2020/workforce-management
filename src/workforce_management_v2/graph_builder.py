"""WorkflowGraph builder for LangGraph orchestration."""
from typing import List
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

from .agent import WorkforceAgent


class WorkflowGraph:
    """
    Builder class for the LangGraph workflow.

    This class constructs the LangGraph workflow that orchestrates the agent's
    execution. It creates a graph with two main nodes:

    1. reasoning_node: Invokes the WorkforceAgent to process messages
    2. tools: Executes tool calls requested by the agent

    The graph implements a cycle:
    START -> reasoning_node -> [decision] -> tools -> reasoning_node -> [decision] -> END

    The decision point (tools_condition) checks if the agent requested tool calls:
    - If yes: route to tools node
    - If no: route to END (return final response)

    Attributes:
        agent (WorkforceAgent): The intelligent agent instance
        tools (List): Available tools for the agent
    """

    def __init__(self, agent: WorkforceAgent, tools: List):
        """
        Initialize the WorkflowGraph builder.

        Args:
            agent: The WorkforceAgent instance that will process messages
            tools: List of tools that the agent can use
        """
        self.agent = agent
        self.tools = tools

    def build_graph(self):
        """
        Build and compile the LangGraph workflow.

        Constructs a StateGraph with:
        - reasoning_node: Calls agent.process() to get LLM response
        - tools: Executes any tool calls requested by the LLM
        - Conditional routing based on whether tools are needed
        - Loop back to reasoning_node after tools execute

        Returns:
            Compiled LangGraph instance ready for execution

        Note:
            The node is named "reasoning_node" (not "agent") to avoid confusion.
            The actual agent is the WorkforceAgent class, not this graph node.
        """
        # Create state graph with MessagesState
        builder = StateGraph(MessagesState)

        # Add nodes
        # reasoning_node: Where the agent's brain (LLM) processes messages
        builder.add_node("reasoning_node", self.agent.process)

        # tools: Where tool calls are executed
        builder.add_node("tools", ToolNode(self.tools))

        # Define the workflow edges
        # Start -> reasoning_node
        builder.add_edge(START, "reasoning_node")

        # reasoning_node -> conditional decision
        # If LLM requested tools: go to tools node
        # If no tools needed: go to END
        builder.add_conditional_edges("reasoning_node", tools_condition)

        # After tools execute, loop back to reasoning_node
        # This allows the agent to see tool results and decide next steps
        builder.add_edge("tools", "reasoning_node")

        # Compile and return the graph with checkpointer for conversation memory
        # checkpointer = MemorySaver()
        # return builder.compile(checkpointer=checkpointer)

        # Compile and return the graph to run in LangGraph Studio
        return builder.compile()
