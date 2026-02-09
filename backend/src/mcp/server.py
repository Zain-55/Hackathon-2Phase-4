"""
MCP Server for Task Management Tools
"""

from mcp.server import Server
from src.mcp.tool_registry import register_all_tools
import asyncio
from typing import Dict, Any


# Create the MCP server instance
mcp_server = Server(
    name="todo-ai-chatbot-mcp",
    version="1.0.0",
    instructions="MCP tools for task management in Todo AI Chatbot"
)

# Register all tools with the server
tool_registry = register_all_tools(mcp_server)

# Export the server instance and registry
__all__ = ["mcp_server", "tool_registry"]