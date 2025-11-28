# Workforce Management Agent POC

A proof-of-concept demonstrating LangGraph integration with MCP servers for workforce management.

## Features
- Integration with HRMS MCP server
- Integration with Accounting MCP server
- LangGraph-based agent workflow
- Live message streaming in Gradio interface
- LangGraph Studio support

## Quick Start

### 1. Install Dependencies
```bash
cd D:\MCP-Workspace\workforce-management
uv sync
```

### 2. Configure Environment
Copy `.env.example` to `.env` and add your OpenAI API key.

### 3. Run with LangGraph Studio
```bash
langgraph dev
```

### 4. Run Gradio Interface
```bash
uv run python -m workforce_management.gradio_app
```

## Demo Test Scenarios
- "List all employees"
- "Get employee details for employee ID 1005"
- "Show payslip for employee 1012 for the last 2 months"

## Project Structure
```
src/workforce_management/
├── config.py       # Configuration and system prompt
├── tools.py        # MCP tools initialization
├── agent.py        # Agent node and routing logic
├── graph.py        # LangGraph workflow definition
└── gradio_app.py   # Gradio interface
```

## Requirements
- Python 3.11+
- Running HRMS MCP server at D:\MCP-Workspace\hrms
- Running Accounting MCP server at D:\MCP-Workspace\accounting
