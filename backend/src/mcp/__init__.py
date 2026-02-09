"""
MCP Tools Server Package for Todo AI Chatbot

This package contains the Model Context Protocol (MCP) server implementation
for task management tools in the Todo AI Chatbot. The MCP server exposes
five tools for task operations that can be used by the OpenAI Agents SDK.
"""

from .config import mcp_config
from .database_access import *
from .tools import (
    add_task_impl,
    list_tasks_impl,
    complete_task_impl,
    delete_task_impl,
    update_task_impl,
    format_add_task_response,
    format_list_tasks_response,
    format_task_update_response,
    format_error_response
)

# Delay import of server to avoid circular dependencies
def get_mcp_server():
    from .server import mcp_server
    return mcp_server

__all__ = [
    "mcp_config",
    "get_mcp_server",
    "add_task_impl",
    "list_tasks_impl",
    "complete_task_impl",
    "delete_task_impl",
    "update_task_impl",
    "TaskDatabaseAccess",
    "require_user_owns_task",
    "validate_user_owns_task",
    "format_add_task_response",
    "format_list_tasks_response",
    "format_task_update_response",
    "format_error_response"
]