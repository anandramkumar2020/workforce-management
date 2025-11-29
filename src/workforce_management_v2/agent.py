"""WorkforceAgent class - The actual intelligent agent."""
from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage
from langgraph.graph import MessagesState


class WorkforceAgent:
    """
    The Workforce Management Agent - This is the ACTUAL AGENT.

    An agent consists of three core components:
    1. Brain: The LLM (Language Model) that provides reasoning capability
    2. Capabilities: The tools/functions the agent can use
    3. Instructions: The system prompt that guides behavior

    This class encapsulates all three components and provides the logic
    for processing user messages and deciding which tools to call.

    IMPORTANT: This is NOT just a "node" in the graph. This is the complete
    intelligent agent system. The graph's "reasoning_node" simply invokes
    this agent's process() method.

    Attributes:
        brain (ChatOpenAI): The LLM that powers the agent's reasoning
        capabilities (List): Tools available to the agent
        instructions (str): System prompt defining agent behavior
        llm_with_tools (ChatOpenAI): LLM with tools bound for invocation
    """

    def __init__(
        self,
        brain: ChatOpenAI,
        capabilities: List,
        instructions: str
    ):
        """
        Initialize the Workforce Management Agent.

        Args:
            brain: The LLM (ChatOpenAI instance) - the "brain" of the agent
            capabilities: List of tools the agent can use - the "capabilities"
            instructions: System prompt - the "instructions" for the agent
        """
        self.brain = brain
        self.capabilities = capabilities
        self.instructions = instructions

        # Bind tools to LLM so it knows what it can do
        self.llm_with_tools = brain.bind_tools(capabilities)

    async def process(self, state: MessagesState) -> Dict[str, Any]:
        """
        Process user messages and return LLM response.

        This method is called by the graph's "reasoning_node". It:
        1. Adds system instructions to the conversation
        2. Invokes the LLM with conversation history
        3. Returns the LLM's response (may include tool calls)

        The LLM will analyze the user's message and decide whether to:
        - Call one or more tools to get information
        - Respond directly to the user

        Args:
            state: MessagesState containing conversation history

        Returns:
            Dictionary with updated messages containing the LLM's response
        """
        # Create system message with agent instructions
        system_message = SystemMessage(content=self.instructions)

        # Invoke LLM with system instructions and conversation history
        # The LLM will decide if it needs to call any tools
        response = await self.llm_with_tools.ainvoke(
            [system_message] + state["messages"]
        )

        # Return the response (may contain tool calls or direct answer)
        return {"messages": [response]}
