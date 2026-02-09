"""
MCP Server Configuration
"""

import os
from typing import Optional
from pydantic_settings import SettingsConfigDict, BaseSettings


class MCPConfig(BaseSettings):
    """Configuration settings for the MCP server."""

    # Database settings
    database_url: str = os.getenv("DATABASE_URL", "")

    # Environment settings
    environment: str = os.getenv("ENVIRONMENT", "development")
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"

    # MCP Server settings
    mcp_path: str = "/mcp"
    mcp_title: str = "Todo AI Chatbot MCP Tools Server"
    mcp_description: str = "MCP tools for task management in Todo AI Chatbot"

    # Request settings
    max_request_size: int = 10 * 1024 * 1024  # 10MB

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra='ignore'  # Ignore extra environment variables not defined in the model
    )


# Global config instance
mcp_config = MCPConfig()