"""Gradio interface for Workforce Management Agent with live message streaming."""
import gradio as gr
from langchain_core.messages import HumanMessage

from .graph import graph

def format_message_log(event_log):
    """
    Format event log for display in Gradio.

    Args:
        event_log: List of tuples (node_name, message_type, content)

    Returns:
        Formatted string for display
    """
    formatted = []
    for i, (node, msg_type, content) in enumerate(event_log, 1):
        formatted.append(f"[Step {i}] Node: {node}")
        formatted.append(f"  Type: {msg_type}")
        formatted.append(f"  Content: {content}")
        formatted.append("-" * 80)

    return "\n".join(formatted)

async def process_query_async(user_input, history):
    """
    Process user query through LangGraph agent with live streaming (async).

    Args:
        user_input: User's query string
        history: Conversation history (not used in this MVP)

    Yields:
        Formatted message log updates for live display
    """
    if not user_input.strip():
        yield "Please enter a query."
        return

    event_log = []
    event_log.append(("USER INPUT", "HumanMessage", user_input))

    # Stream graph execution with async
    async for event in graph.astream(
        {"messages": [HumanMessage(content=user_input)]},
        stream_mode="updates"
    ):
        for node_name, state_update in event.items():
            # Extract message information
            if "messages" in state_update:
                messages = state_update["messages"]

                # Handle both single message and list of messages
                if not isinstance(messages, list):
                    messages = [messages]

                for msg in messages:
                    msg_type = type(msg).__name__

                    # Extract content based on message type
                    if hasattr(msg, 'tool_calls') and msg.tool_calls:
                        # AI Message with tool calls
                        tool_info = []
                        for tool_call in msg.tool_calls:
                            tool_info.append(
                                f"Tool: {tool_call.get('name', 'unknown')}, "
                                f"Args: {tool_call.get('args', {})}"
                            )
                        content = " | ".join(tool_info)
                    elif hasattr(msg, 'content'):
                        content = msg.content
                    else:
                        content = str(msg)

                    event_log.append((node_name.upper(), msg_type, content))

                    # Yield updated log for live display
                    yield format_message_log(event_log)

    # Final yield with complete log
    yield format_message_log(event_log)

def process_query(user_input, history):
    """
    Synchronous wrapper for async process_query.

    Args:
        user_input: User's query string
        history: Conversation history (not used in this MVP)

    Yields:
        Formatted message log updates for live display
    """
    import asyncio

    # Get or create event loop
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    # Run the async generator
    async_gen = process_query_async(user_input, history)

    while True:
        try:
            result = loop.run_until_complete(async_gen.__anext__())
            yield result
        except StopAsyncIteration:
            break

# Create Gradio interface
with gr.Blocks(title="Workforce Management Agent") as demo:
    gr.Markdown("# Workforce Management Agent")
    gr.Markdown("Powered by LangGraph + MCP (HRMS & Accounting)")

    with gr.Row():
        with gr.Column(scale=1):
            user_input = gr.Textbox(
                label="Your Query",
                placeholder="e.g., List all employees or Get details for employee 1005",
                lines=3
            )
            submit_btn = gr.Button("Submit", variant="primary")

            gr.Markdown("### Example Queries")
            gr.Markdown("""
            - List all employees
            - Get employee details for employee ID 1005
            - Show payslip for employee 1012
            - Get accounting details for employee 1023
            """)

        with gr.Column(scale=2):
            message_log = gr.Textbox(
                label="Live Message Stream",
                lines=25,
                max_lines=30,
                interactive=False
            )

    # Wire up the interface
    submit_btn.click(
        fn=process_query,
        inputs=[user_input, gr.State([])],
        outputs=message_log
    )

    user_input.submit(
        fn=process_query,
        inputs=[user_input, gr.State([])],
        outputs=message_log
    )

def launch_app():
    """Launch the Gradio application."""
    demo.launch(share=False, server_port=7860)

if __name__ == "__main__":
    launch_app()
