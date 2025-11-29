# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Workforce Management Agent POC that demonstrates LangGraph integration with Model Context Protocol (MCP) servers. The system connects to two external MCP servers (HRMS and Accounting) to provide employee information and payroll data through an AI agent interface.

## Development Commands

### Setup
```bash
# Install dependencies
uv sync

# Configure environment
# Copy .env.example to .env and add your OpenAI API key
```

### Running the Application

```bash
# Run with LangGraph Studio (primary development interface)
langgraph dev

# Run Gradio web interface
uv run python -m workforce_management.gradio_app
```

### Important Flags
When using `langgraph dev`, you may need `--allow-blocking` flag due to the synchronous wrapper in `tools.py:get_tools()` which uses `asyncio.run()`.

## Architecture

### Core Components Flow

The application uses a cyclic LangGraph workflow:

1. **graph.py** - Entry point that defines the LangGraph workflow:
   - Builds a `StateGraph` with `MessagesState`
   - Creates two nodes: `agent` and `tools`
   - Flow: `START -> agent -> [conditional] -> tools -> agent -> [conditional] -> END`
   - The conditional edge uses `tools_condition` to decide whether to call tools or end

2. **agent.py** - Agent node implementation:
   - `agent_node()`: Async function that processes messages
   - Adds system prompt, binds MCP tools to LLM, and invokes the model
   - Returns AI response (may include tool calls)

3. **tools.py** - MCP tools initialization:
   - `initialize_mcp_tools()`: Async function that connects to MCP servers
   - `get_tools()`: Synchronous wrapper using `asyncio.run()` (requires blocking)
   - Uses `MultiServerMCPClient` to connect to both HRMS and Accounting servers
   - Tools are cached globally to avoid reconnection

4. **config.py** - Configuration and prompts:
   - OpenAI model configuration (gpt-4o-mini)
   - MCP server configurations (paths to HRMS and Accounting servers)
   - System prompt defining agent behavior and available tools

5. **gradio_app.py** - Web interface:
   - Provides live streaming of LangGraph execution
   - Uses `graph.astream()` with `stream_mode="updates"` to show each node's output
   - Formats and displays agent reasoning, tool calls, and responses

### Critical Architecture Details

**LangGraph Workflow Pattern:**
- Uses `MessagesState` which maintains conversation history in `state["messages"]`
- The `tools_condition` automatically routes based on whether the AI response contains tool calls
- After tools execute, control returns to `agent` node for synthesis
- The cycle continues until the agent returns a response without tool calls

**MCP Server Integration:**
- External MCP servers run as separate processes (HRMS at `D:\MCP-Workspace\hrms`, Accounting at `D:\MCP-Workspace\accounting`)
- Communication uses stdio transport via `uv run` commands
- Tools from both servers are merged and presented to the LLM
- Tool invocation is handled by LangGraph's `ToolNode` which supports async execution

**Async Handling:**
- The graph execution is fully async (`graph.astream()`)
- Agent node uses `llm.ainvoke()` for async LLM calls
- `ToolNode` handles async tool invocation automatically
- Synchronous entry points (like `get_tools()`) use `asyncio.run()` which requires event loop handling

### Dependencies on External Systems

This project requires two external MCP servers to be present:
- **HRMS MCP Server**: `D:\MCP-Workspace\hrms` - Provides employee data
  - Tools: `hrms_get_employees`, `hrms_get_employee_details`
- **Accounting MCP Server**: `D:\MCP-Workspace\accounting` - Provides payroll data
  - Tools: `accounting_get_details` (payslip for last 2 months)

Both servers must be runnable via `uv run` commands as specified in `config.py:MCP_SERVERS`.

## Key Design Patterns

**Tool Binding Pattern:**
All tools are bound to the LLM in `agent.py` using `llm.bind_tools(tools)`. This allows the LLM to decide which tools to call based on user queries.

**Conditional Routing:**
The `tools_condition` in `graph.py:18` inspects the AI message for tool calls and routes accordingly:
- If tool calls present: route to `tools` node
- If no tool calls: route to `END`

**State Management:**
Messages accumulate in `MessagesState`. Each node appends to `state["messages"]` rather than replacing it, maintaining full conversation context.

## Configuration Notes

- Model is set to `gpt-4o-mini` in `config.py:10`
- MCP server paths are hardcoded in `config.py:13-34` - update these if MCP servers are relocated
- Optional LangSmith tracing can be configured via environment variables (see `.env.example`)

## V2 Architecture (Class-Based for C++/Java Developers)

The `workforce_management_v2` module provides a refactored, class-based architecture designed for developers familiar with C++/Java. This version clarifies the distinction between "agent" (the intelligent system) and "graph nodes" (workflow steps).

### Available Graphs in LangGraph Studio

- **workforce_agent** (V1): Original functional implementation
- **workforce_agent_v2** (V2): Class-based OOP implementation

### V2 Core Classes

#### 1. WorkforceAgent (agent.py)
**This is the ACTUAL AGENT** - not a graph node!

An agent consists of three components:
- **Brain**: The LLM (ChatOpenAI) that provides reasoning
- **Capabilities**: The tools/functions it can use
- **Instructions**: The system prompt that guides behavior

```python
class WorkforceAgent:
    def __init__(brain: ChatOpenAI, capabilities: List[Tool], instructions: str)
    async def process(state: MessagesState) -> Dict[str, Any]
```

#### 2. WorkflowGraph (graph_builder.py)
Builds the LangGraph workflow with clear naming:
- **reasoning_node**: Invokes the WorkforceAgent (renamed from "agent" to avoid confusion)
- **tools**: Executes tool calls

```python
class WorkflowGraph:
    def __init__(agent: WorkforceAgent, tools: List[Tool])
    def build_graph() -> CompiledGraph
```

#### 3. AgentConfiguration (config.py)
Encapsulates all configuration:
- OpenAI API settings
- MCP server configurations
- System prompts

#### 4. MCPToolsManager (tools_manager.py)
Manages tool initialization and caching:
```python
class MCPToolsManager:
    async def initialize_tools() -> List[Tool]
    def get_tools() -> List[Tool]
```

### V2 File Structure

```
src/workforce_management_v2/
├── __init__.py         # Package exports
├── config.py           # AgentConfiguration class
├── tools_manager.py    # MCPToolsManager class
├── agent.py            # WorkforceAgent class (THE AGENT)
├── graph_builder.py    # WorkflowGraph class
└── graph.py            # Main entry point (creates instances)
```

### Key Differences from V1

| Aspect | V1 (Functional) | V2 (OOP) |
|--------|----------------|----------|
| Node name | "agent" | "reasoning_node" |
| Agent definition | Implicit (spread across files) | Explicit (WorkforceAgent class) |
| Configuration | Module-level variables | AgentConfiguration class |
| Tools management | Functions | MCPToolsManager class |
| Graph building | Module-level code | WorkflowGraph class |
| Style | Functional Python | Class-based OOP |

### Understanding the V2 Naming

**Why "reasoning_node" instead of "agent"?**

In V1, the node was called "agent", which confused people. They thought the node WAS the agent. But the agent is actually the combination of:
- Brain (LLM)
- Capabilities (tools)
- Instructions (system prompt)

In V2:
- **WorkforceAgent class** = The actual intelligent agent
- **reasoning_node** = A workflow step that invokes the agent
- This makes it clear that "agent" is not just a node, it's the entire intelligent system

### Running V2

**LangGraph Studio:**
```bash
# Run LangGraph Studio with --allow-blocking flag (required for MCP tools initialization)
langgraph dev --allow-blocking

# Or specify the graph directly
langgraph dev --allow-blocking --graph workforce_agent_v2
```

**Gradio Interface (Enhanced with Live Tracking):**
```bash
# Run V2 Gradio interface on port 7861
uv run python -m workforce_management_v2.gradio_app
```

**Note**: The `--allow-blocking` flag is required because MCP tools initialization uses `asyncio.run()` for compatibility. Both V1 and V2 require this flag.

Both V1 and V2 provide identical functionality - V2 just uses a clearer, more object-oriented structure.

### V2 Gradio Interface Features

The V2 Gradio interface provides enhanced visualization for teaching and demos:

**Core Features:**
1. **Two-Column Layout:**
   - Left: Query input panel with examples
   - Right: Live execution status + results

2. **Real-Time Execution Tracking:**
   - Shows current node being executed (reasoning_node vs tools)
   - Displays agent status ("Analyzing query...", "Executing tools...", etc.)
   - Lists tool calls with status indicators (⏳ running, ✓ completed)

3. **Architecture Information Panel:**
   - Collapsible panel showing agent components
   - Brain (LLM), Capabilities (tools), Instructions (system prompt)
   - Workflow graph visualization

4. **Execution Log:**
   - Step-by-step log of graph execution
   - Node transitions and tool calls
   - Educational for understanding the flow

**UI Elements:**
```
Left Column:
- Query input box
- Submit button
- Example queries
- Architecture info (collapsible)

Right Column:
- Live execution status
- Execution log
- Final agent response
```

**Running:**
```bash
# Default port 7861
uv run python -m workforce_management_v2.gradio_app

# Access at: http://localhost:7861
```

**Perfect for:**
- Teaching developers how agents work
- Live demos and presentations
- Understanding the execution flow
- Debugging and development
