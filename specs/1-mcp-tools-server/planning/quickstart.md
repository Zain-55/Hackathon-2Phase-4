# MCP Tools Server Quickstart Guide

## Prerequisites
- Python 3.10+
- FastAPI
- SQLModel
- Neon Serverless PostgreSQL database
- Better Auth (for user authentication - external dependency)

## Installation

1. **Install MCP Python SDK**:
```bash
pip install git+https://github.com/modelcontextprotocol/python-sdk.git@main
```

2. **Install project dependencies**:
```bash
pip install fastapi sqlmodel httpx
```

3. **Set up environment variables**:
```bash
export DATABASE_URL="postgresql://..."
export SECRET_KEY="your-secret-key"
```

## Running the Server

1. **Start the development server**:
```bash
uvicorn src.main:app --reload
```

2. **The MCP tools will be available at**:
- Main API: `http://localhost:8000/api/{user_id}/chat`
- MCP endpoint: `http://localhost:8000/mcp`

## Key Files and Structure

```
backend/
├── src/
│   ├── main.py              # Main FastAPI application
│   ├── mcp_server.py        # MCP tools implementation
│   ├── models/
│   │   └── task.py          # Task model definition
│   ├── database.py          # Database session management
│   └── tools/
│       ├── __init__.py
│       ├── add_task.py      # Add task tool
│       ├── list_tasks.py    # List tasks tool
│       ├── complete_task.py # Complete task tool
│       ├── delete_task.py   # Delete task tool
│       └── update_task.py   # Update task tool
└── tests/
    └── test_mcp_tools.py    # Tests for MCP tools
```

## Testing the Tools

Each tool can be tested individually with proper user authentication:

```python
# Example test for add_task
response = await async_client.post("/mcp", json={
    "tool": "add_task",
    "params": {
        "user_id": "test_user_123",
        "title": "Test task",
        "description": "Test description"
    }
})
```

## Development Workflow

1. Implement the tool functions in the `tools/` directory
2. Register all tools with the MCP server in `mcp_server.py`
3. Mount the MCP server at `/mcp` in the main FastAPI application
4. Ensure each tool validates user_id ownership before database operations
5. Test with various user scenarios to ensure proper isolation