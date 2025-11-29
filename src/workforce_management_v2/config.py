"""Configuration class for Workforce Management Agent V2."""
import os
from typing import Dict, Any
from dotenv import load_dotenv


class AgentConfiguration:
    """
    Configuration class for the Workforce Management Agent.

    This class encapsulates all configuration settings including:
    - OpenAI API credentials
    - Model selection
    - MCP server configurations
    - System prompt/instructions

    Attributes:
        openai_api_key (str): OpenAI API key from environment
        model_name (str): LLM model to use
        mcp_servers (Dict[str, Any]): MCP server connection configurations
        system_prompt (str): Instructions for the agent
    """

    def __init__(self):
        """Initialize configuration by loading from environment variables."""
        load_dotenv()

        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.model_name = "gpt-5-nano-2025-08-07" # "gpt-4o-mini"
        self.mcp_servers = self._get_mcp_servers_config()
        self.system_prompt = self._get_system_prompt()

    def _get_mcp_servers_config(self) -> Dict[str, Any]:
        """
        Get MCP server configurations.

        Returns:
            Dictionary containing HRMS and Accounting MCP server configs
        """
        return {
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

    def _get_system_prompt(self) -> str:
        """
        Get the system prompt that defines agent behavior and instructions.

        Returns:
            System prompt string
        """
        return """You are a Workforce Management Assistant with access to HRMS and Accounting systems.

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
