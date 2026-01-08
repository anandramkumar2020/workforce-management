# Workforce Management Agent

An AI-powered agent that helps you access employee and payroll information through natural language queries. Built with LangGraph and connected to HRMS and Accounting systems via MCP servers.

## Features
- **Natural Language Interface** - Ask questions in plain English
- **HRMS Integration** - Access employee data and details
- **Accounting Integration** - Retrieve payslip information
- **Live Tracking** - See real-time message flow and agent decisions
- **Multiple Interfaces** - LangGraph Studio or Web UI

## Quick Start

### 1. Install Dependencies
```bash
cd D:\MCP-Workspace\workforce-management
uv sync
```

### 2. Configure Environment
Copy `.env.example` to `.env` and add your OpenAI API key:
```env
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Run the Agent

**Option A: Web Interface (Recommended)**
```bash
uv run python -m workforce_management_v2.gradio_app
```
Open http://localhost:7861 in your browser

**Option B: LangGraph Studio**
```bash
langgraph dev --allow-blocking
```
Select `workforce_agent_v2` from the dropdown.

## Example Queries

### For Gradio Web Interface

Simply type these questions in plain text:
- "List all employees"
- "Get employee details for employee ID 1005"
- "Show payslip for employee 1012"
- "Get accounting details for employee 1023"

### For LangGraph Studio

Use JSON format with the `messages` field:

**Example 1: List all employees**
```json
{
  "messages": [
    {
      "role": "user",
      "content": "List all employees"
    }
  ]
}
```

**Example 2: Get employee details**
```json
{
  "messages": [
    {
      "role": "user",
      "content": "Get employee details for employee ID 1005"
    }
  ]
}
```

**Example 3: Show payslip**
```json
{
  "messages": [
    {
      "role": "user",
      "content": "Show payslip for employee 1012"
    }
  ]
}
```

**Example 4: Get accounting details**
```json
{
  "messages": [
    {
      "role": "user",
      "content": "Get accounting details for employee 1023"
    }
  ]
}
```

**Example 5: Complex query (multiple tools)**
```json
{
  "messages": [
    {
      "role": "user",
      "content": "I need both employee details and payslip information for employee 1023"
    }
  ]
}
```

**Note:** The JSON format uses the `MessagesState` schema where all conversation messages are stored in the `messages` array. See `docs/STATE_SCHEMA.md` for more details.

## How It Works

The agent follows this flow:
1. **You ask** a question in natural language
2. **Agent analyzes** and decides which tools to use
3. **Tools execute** to fetch data from HRMS or Accounting
4. **Agent formats** and presents the answer

## Project Structure

```
src/workforce_management_v2/
├── config.py           # Configuration (model, API keys, prompts)
├── tools_manager.py    # MCP tools connection manager
├── agent.py            # WorkforceAgent (Brain + Tools + Instructions)
├── graph_builder.py    # LangGraph workflow builder
├── graph.py            # Main graph instance
└── gradio_app.py       # Web interface with live tracking
```

## Key Components

**WorkforceAgent** - The intelligent agent combining:
- 🧠 **Brain**: GPT-4o-mini language model
- 🔧 **Tools**: HRMS and Accounting system access
- 📋 **Instructions**: System prompt guiding behavior

**Configuration** (`config.py`):
- Model selection (line 28): `model_name = "gpt-4o-mini"`
- MCP server paths
- System prompt

## Requirements
- Python 3.11+
- OpenAI API key
- Running HRMS MCP server at `D:\MCP-Workspace\hrms`
- Running Accounting MCP server at `D:\MCP-Workspace\accounting`

## Web Interface Features

The Gradio interface shows:
- **Live Status** - Current agent activity
- **Conversation Flow** - Messages between you, the agent, and tools
- **Message Details** - Expand to see full message content
- **Clear Button** - Reset and start fresh
