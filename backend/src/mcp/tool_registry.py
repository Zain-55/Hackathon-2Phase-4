"""
Tool registry for MCP server
Handles registration of tools with the MCP server
"""

from mcp.server import Server
from src.mcp.tools import (
    add_task_impl,
    list_tasks_impl,
    complete_task_impl,
    delete_task_impl,
    update_task_impl
)
from typing import Dict, Any, Callable
import json


class ToolRegistry:
    """
    Registry for managing MCP tools
    """

    def __init__(self, server: Server):
        self.server = server
        self.tools: Dict[str, Callable] = {}

    def register_tool(self, name: str, description: str, handler: Callable, parameters_schema: Dict[str, Any]):
        """
        Register a tool with the server
        Note: This is a simplified approach - actual MCP implementation may differ
        """
        self.tools[name] = {
            'handler': handler,
            'description': description,
            'parameters_schema': parameters_schema
        }

        # Store the handler in the server context if possible
        setattr(self.server, f"_{name}_handler", handler)

    async def call_tool(self, name: str, params: Dict[str, Any]) -> Any:
        """
        Call a registered tool
        """
        if name not in self.tools:
            return {"error": f"Tool '{name}' not found", "status_code": 404}

        handler = self.tools[name]['handler']
        try:
            return await handler(**params)
        except Exception as e:
            return {"error": f"Error calling tool {name}: {str(e)}", "status_code": 500}


# Tool parameter schemas
ADD_TASK_SCHEMA = {
    "type": "object",
    "properties": {
        "user_id": {"type": "string", "description": "Authenticated user ID"},
        "title": {"type": "string", "description": "Title of the task"},
        "description": {"type": "string", "description": "Optional description of the task"}
    },
    "required": ["user_id", "title"],
    "additionalProperties": False
}


LIST_TASKS_SCHEMA = {
    "type": "object",
    "properties": {
        "user_id": {"type": "string", "description": "Authenticated user ID"}
    },
    "required": ["user_id"],
    "additionalProperties": False
}


COMPLETE_TASK_SCHEMA = {
    "type": "object",
    "properties": {
        "user_id": {"type": "string", "description": "Authenticated user ID"},
        "task_id": {"type": "integer", "description": "ID of the task to complete"}
    },
    "required": ["user_id", "task_id"],
    "additionalProperties": False
}


DELETE_TASK_SCHEMA = {
    "type": "object",
    "properties": {
        "user_id": {"type": "string", "description": "Authenticated user ID"},
        "task_id": {"type": "integer", "description": "ID of the task to delete"}
    },
    "required": ["user_id", "task_id"],
    "additionalProperties": False
}


UPDATE_TASK_SCHEMA = {
    "type": "object",
    "properties": {
        "user_id": {"type": "string", "description": "Authenticated user ID"},
        "task_id": {"type": "integer", "description": "ID of the task to update"},
        "title": {"type": "string", "description": "New title for the task"},
        "description": {"type": "string", "description": "New description for the task"},
        "status": {"type": "string", "enum": ["pending", "completed"], "description": "New status for the task"}
    },
    "required": ["user_id", "task_id"],
    "additionalProperties": False
}


def register_all_tools(server: Server) -> ToolRegistry:
    """
    Register all tools with the server
    """
    registry = ToolRegistry(server)

    # Register add_task
    registry.register_tool(
        name="add_task",
        description="Create a new task for a user. Use when user wants to add/create a new task.",
        handler=lambda user_id, title, description=None: add_task_impl(user_id, title, description),
        parameters_schema=ADD_TASK_SCHEMA
    )

    # Register list_tasks
    registry.register_tool(
        name="list_tasks",
        description="List all tasks for a user. Use when user wants to see their tasks.",
        handler=lambda user_id: list_tasks_impl(user_id),
        parameters_schema=LIST_TASKS_SCHEMA
    )

    # Register complete_task
    registry.register_tool(
        name="complete_task",
        description="Mark a task as completed for a user. Use when user wants to mark a task as done.",
        handler=lambda user_id, task_id: complete_task_impl(user_id, task_id),
        parameters_schema=COMPLETE_TASK_SCHEMA
    )

    # Register delete_task
    registry.register_tool(
        name="delete_task",
        description="Delete a task for a user. Use when user wants to remove a task.",
        handler=lambda user_id, task_id: delete_task_impl(user_id, task_id),
        parameters_schema=DELETE_TASK_SCHEMA
    )

    # Register update_task
    registry.register_tool(
        name="update_task",
        description="Update an existing task for a user. Use when user wants to modify task details.",
        handler=lambda user_id, task_id, title=None, description=None, status=None:
            update_task_impl(user_id, task_id, title, description, status),
        parameters_schema=UPDATE_TASK_SCHEMA
    )

    return registry