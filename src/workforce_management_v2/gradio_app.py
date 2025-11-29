"""
Gradio interface for Workforce Management Agent V2 with live execution tracking.

This enhanced interface provides:
- Real-time node execution visualization
- Tool call tracking
- Architecture information
- Clean, educational UI for teaching and demos
"""
import asyncio
import uuid
from typing import List, Dict, Any, Tuple
import gradio as gr
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

from .graph import graph
from .config import AgentConfiguration
from .tools_manager import MCPToolsManager
from .agent import WorkforceAgent
from .graph_builder import WorkflowGraph

# Initialize configuration and components for the UI
config = AgentConfiguration()
tools_manager = MCPToolsManager(config.mcp_servers)
tools = tools_manager.get_tools()

llm_brain = ChatOpenAI(
    model=config.model_name,
    api_key=config.openai_api_key,
    temperature=0
)

workforce_agent = WorkforceAgent(
    brain=llm_brain,
    capabilities=tools,
    instructions=config.system_prompt
)


class ExecutionTracker:
    """
    Tracks graph execution in real-time for visualization.

    This class monitors which nodes are executing, what tools are being called,
    and maintains a log of the execution flow for display purposes.
    """

    def __init__(self):
        """Initialize the execution tracker."""
        self.current_node: str = ""
        self.tool_calls: List[Dict[str, str]] = []
        self.execution_log: List[str] = []
        self.agent_status: str = "Idle"
        self.messages_log: List[str] = []
        self.latest_state_message: str = ""

    def update_node(self, node_name: str):
        """
        Update the currently executing node.

        Args:
            node_name: Name of the node now executing
        """
        self.current_node = node_name
        self.execution_log.append(f"→ Entered {node_name}")

        if node_name == "reasoning_node":
            self.agent_status = "Analyzing query..."
        elif node_name == "tools":
            self.agent_status = "Executing tools..."
        else:
            self.agent_status = node_name

    def add_tool_call(self, tool_name: str, status: str = "running"):
        """
        Add a tool call to the tracker.

        Args:
            tool_name: Name of the tool being called
            status: Status of the tool call (running, completed, failed)
        """
        self.tool_calls.append({"name": tool_name, "status": status})
        self.execution_log.append(f"  🔧 Tool: {tool_name} ({status})")

    def update_tool_status(self, tool_name: str, status: str):
        """
        Update the status of a tool call.

        Args:
            tool_name: Name of the tool
            status: New status
        """
        for tool in self.tool_calls:
            if tool["name"] == tool_name:
                tool["status"] = status
                break

    def format_status_display(self) -> str:
        """
        Format the current status for display.

        Returns:
            Formatted string showing current execution state
        """
        lines = []
        lines.append("🔄 **Execution Status**")
        lines.append("")

        # Current node
        node_icon = "⚡" if self.current_node else "💤"
        lines.append(f"**Current Node:** {self.current_node or 'Idle'} {node_icon}")

        # Agent status
        lines.append(f"**Agent Status:** {self.agent_status}")

        # Tool calls
        if self.tool_calls:
            lines.append("")
            lines.append("**Tool Calls:**")
            for tool in self.tool_calls:
                status_icon = "✓" if tool["status"] == "completed" else "⏳"
                lines.append(f"  • {tool['name']} {status_icon}")

        return "\n".join(lines)

    def format_execution_log(self) -> str:
        """
        Format the execution log for display.

        Returns:
            Formatted execution log
        """
        if not self.execution_log:
            return "No execution yet..."

        return "\n".join(self.execution_log[-20:])  # Last 20 entries

    def add_message(self, msg_type: str, content: str, is_tool_call: bool = False):
        """
        Add a message to the messages log.

        Args:
            msg_type: Type of message (HumanMessage, AIMessage, ToolMessage)
            content: Message content
            is_tool_call: Whether this is a tool call
        """
        if msg_type == "HumanMessage":
            icon = "👤"
        elif msg_type == "AIMessage":
            icon = "🤖"
        elif msg_type == "ToolMessage":
            icon = "🔧"
        else:
            icon = "📨"

        preview = content[:100] + "..." if len(content) > 100 else content
        self.messages_log.append(f"{icon} {msg_type}: {preview}")

        # Update latest state message for detailed view
        self.latest_state_message = f"**{msg_type}**\n```\n{content}\n```"

    def format_messages_log(self) -> str:
        """
        Format the messages log for display.

        Returns:
            Formatted messages flowing through the system
        """
        if not self.messages_log:
            return "No messages yet..."

        return "\n".join(self.messages_log[-10:])  # Last 10 messages

    def reset(self):
        """Reset the tracker for a new query."""
        self.current_node = ""
        self.tool_calls = []
        self.execution_log = []
        self.agent_status = "Idle"
        self.messages_log = []
        self.latest_state_message = ""


class GradioAppV2:
    """
    Enhanced Gradio interface for Workforce Management Agent V2.

    Provides a clean, educational interface with real-time execution tracking
    to showcase the class-based architecture and agent workflow.
    """

    def __init__(self):
        """Initialize the Gradio app."""
        self.graph = graph
        self.config = config
        self.agent = workforce_agent
        self.tracker = ExecutionTracker()
        self.session_id = str(uuid.uuid4())  # Unique session ID for checkpointing

    async def process_query_with_tracking(
        self,
        user_input: str
    ) -> Tuple[str, str, str, str]:
        """
        Process user query and track execution in real-time.

        Args:
            user_input: User's query string

        Yields:
            Tuple of (status_display, messages_log, state_display, final_response)
        """
        if not user_input.strip():
            yield ("No query entered", "", "", "Please enter a query.")
            return

        # Reset tracker
        self.tracker.reset()
        self.tracker.agent_status = "Starting..."

        # Log the human message
        self.tracker.add_message("HumanMessage", user_input)

        # Initial yield
        yield (
            self.tracker.format_status_display(),
            self.tracker.format_messages_log(),
            self.tracker.latest_state_message,
            "Processing..."
        )

        final_response = ""

        # Stream graph execution with checkpointing config
        async for event in self.graph.astream(
            {"messages": [HumanMessage(content=user_input)]},
            config={"configurable": {"thread_id": self.session_id}},
            stream_mode="updates"
        ):
            for node_name, state_update in event.items():
                # Update current node
                self.tracker.update_node(node_name)

                # Process messages
                if "messages" in state_update:
                    messages = state_update["messages"]
                    if not isinstance(messages, list):
                        messages = [messages]

                    for msg in messages:
                        msg_type = type(msg).__name__

                        # Check for tool calls
                        if hasattr(msg, 'tool_calls') and msg.tool_calls:
                            tool_calls_str = []
                            for tool_call in msg.tool_calls:
                                tool_name = tool_call.get('name', 'unknown')
                                tool_args = tool_call.get('args', {})
                                self.tracker.add_tool_call(tool_name, "running")
                                tool_calls_str.append(f"{tool_name}({tool_args})")

                            # Log AI message with tool calls
                            self.tracker.add_message(
                                "AIMessage",
                                f"Calling tools: {', '.join(tool_calls_str)}",
                                is_tool_call=True
                            )

                        # Extract content
                        if hasattr(msg, 'content') and msg.content:
                            content = msg.content

                            if msg_type == "AIMessage":
                                final_response = content
                                self.tracker.agent_status = "Response ready"
                                # Log AI response
                                if not (hasattr(msg, 'tool_calls') and msg.tool_calls):
                                    self.tracker.add_message("AIMessage", content)

                            elif msg_type == "ToolMessage":
                                # Log tool response
                                self.tracker.add_message("ToolMessage", content)

                        # Mark tools as completed after execution
                        if node_name == "tools" and self.tracker.tool_calls:
                            for tool in self.tracker.tool_calls:
                                if tool["status"] == "running":
                                    tool["status"] = "completed"

                # Yield updated status
                yield (
                    self.tracker.format_status_display(),
                    self.tracker.format_messages_log(),
                    self.tracker.latest_state_message,
                    final_response or "Processing..."
                )

        # Final yield
        self.tracker.current_node = ""
        self.tracker.agent_status = "Complete"
        yield (
            self.tracker.format_status_display(),
            self.tracker.format_messages_log(),
            self.tracker.latest_state_message,
            final_response or "No response generated"
        )

    def process_query_sync(self, user_input: str):
        """
        Synchronous wrapper for async query processing.

        Args:
            user_input: User's query string

        Yields:
            Tuple of (status_display, execution_log, final_response)
        """
        # Get or create event loop
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

        # Run the async generator
        async_gen = self.process_query_with_tracking(user_input)

        while True:
            try:
                result = loop.run_until_complete(async_gen.__anext__())
                yield result
            except StopAsyncIteration:
                break

    def reset_conversation(self):
        """
        Reset conversation by generating a new thread ID.

        This clears the conversation history and starts fresh.

        Returns:
            Tuple of reset values for all UI components
        """
        self.session_id = str(uuid.uuid4())
        self.tracker.reset()
        return ("", "Ready to process queries...", "", "No messages yet...", "Conversation reset!")

    def get_architecture_display(self) -> str:
        """
        Get formatted architecture information.

        Returns:
            Formatted string describing the agent
        """
        return """
🤖 **What This Agent Can Do**

**Available Tools:**
• **HRMS Tools:**
  - Get list of all employees
  - Get detailed employee information

• **Accounting Tools:**
  - Get payslip details for employees

**How It Works:**
1. You ask a question in plain English
2. The AI agent analyzes your question
3. It decides which tools to use (HRMS or Accounting)
4. Gets the data from those systems
5. Formats and presents the answer to you

**Powered By:**
- AI Model: GPT-4o-mini
- Connected Systems: HRMS & Accounting
        """.strip()

    def create_interface(self) -> gr.Blocks:
        """
        Build the Gradio user interface.

        Returns:
            Gradio Blocks interface
        """
        with gr.Blocks(
            title="Workforce Management Agent"
        ) as demo:
            gr.Markdown("# Workforce Management Agent")
            gr.Markdown("*Powered by AI + HRMS & Accounting Integration*")

            with gr.Row():
                # Left column: Query panel
                with gr.Column(scale=1):
                    gr.Markdown("### 💬 Query Panel")

                    user_input = gr.Textbox(
                        label="Your Query",
                        placeholder="e.g., List all employees",
                        lines=3
                    )

                    with gr.Row():
                        submit_btn = gr.Button("🚀 Submit Query", variant="primary", size="lg")
                        clear_btn = gr.Button("🗑️ Clear", variant="secondary", size="lg")

                    gr.Markdown("### 📝 Example Queries")
                    examples = gr.Markdown("""
                    - List all employees
                    - Get employee details for employee ID 1005
                    - Show payslip for employee 1012
                    - Get accounting details for employee 1023
                    """)

                    # Architecture panel (collapsible)
                    with gr.Accordion("ℹ️ About This Agent", open=False):
                        architecture_info = gr.Markdown(self.get_architecture_display())

                # Right column: Execution and results
                with gr.Column(scale=2):
                    gr.Markdown("### 🔄 Live Status & Results")

                    # Status display
                    status_display = gr.Markdown(
                        value="Ready to process queries...",
                        label="Current Status"
                    )

                    gr.Markdown("---")

                    # Messages flowing through the system
                    gr.Markdown("**📨 Conversation Flow:**")
                    messages_log = gr.Textbox(
                        label="What's happening (You → Agent → Tools → Agent)",
                        lines=6,
                        max_lines=8,
                        interactive=False
                    )

                    # Latest state message detail
                    with gr.Accordion("🔍 View Message Details", open=False):
                        state_display = gr.Markdown(
                            value="No messages yet...",
                            label="Message Detail"
                        )

                    gr.Markdown("---")

                    # Final response
                    final_response = gr.Textbox(
                        label="📄 Agent Response",
                        lines=12,
                        max_lines=15,
                        interactive=False
                    )

            # Wire up the interface
            submit_btn.click(
                fn=self.process_query_sync,
                inputs=[user_input],
                outputs=[status_display, messages_log, state_display, final_response]
            )

            user_input.submit(
                fn=self.process_query_sync,
                inputs=[user_input],
                outputs=[status_display, messages_log, state_display, final_response]
            )

            # Clear button functionality - resets conversation and clears UI
            clear_btn.click(
                fn=self.reset_conversation,
                inputs=None,
                outputs=[user_input, status_display, messages_log, state_display, final_response]
            )

            gr.Markdown("---")
            gr.Markdown("""
            **About This Agent:**
            This AI agent helps you access employee and payroll information by:
            - Understanding your questions in natural language
            - Calling the right tools (HRMS or Accounting systems)
            - Providing clear, formatted answers
            """)

        return demo


# Create and export the app
app = GradioAppV2()
demo = app.create_interface()


def launch_app():
    """Launch the Gradio application."""
    demo.launch(share=False, server_port=7861)


if __name__ == "__main__":
    launch_app()
