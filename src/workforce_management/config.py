"""Configuration module for Workforce Management Agent."""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
MODEL_NAME = "gpt-4o-mini"

# MCP Server Configurations
MCP_SERVERS = {
    "hrms": {
        "command": "uv",
        "args": [
            "run",
            "--directory",
            "D:\\MCP-Workspace\\hrms",
            "hrms-mcp"
        ],
        "transport": "stdio"
    },
    "accounting": {
        "command": "uv",
        "args": [
            "run",
            "--directory",
            "D:\\MCP-Workspace\\accounting",
            "accounting-mcp"
        ],
        "transport": "stdio"
    }
}

# System Prompt for Workforce Management Agent
SYSTEM_PROMPT = """You are a Workforce Management Assistant with access to HRMS and Accounting systems.

Your role is to help users with:
1. Employee information retrieval
2. Payroll and payslip inquiries
3. Employee listing and management

Available Tools:

**HRMS Tools:**
- hrms_get_employees: Retrieve list of all employees with basic information (employee_id, first_name, last_name)
- hrms_get_employee_details: Get complete details of a single employee by employee_id

**Accounting Tools:**
- accounting_get_details: Retrieve complete payslip details for a specific employee for the last 2 months (requires employee_id)

**Guidelines:**
- Always use the appropriate tool based on the user's query
- For employee-specific queries, first get the employee list if you don't have the employee_id
- Provide clear, concise responses
- If a tool call fails, explain the issue to the user
- When showing payslip information, format it clearly

Be helpful, accurate, and efficient in your responses."""
