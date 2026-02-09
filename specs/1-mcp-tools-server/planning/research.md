# MCP Tools Server Research

## ADR-001: MCP SDK Usage & Installation

**Decision**: Use the official MCP Python SDK via git install from the modelcontextprotocol/python-sdk repository.

**Rationale**: The hackathon explicitly requires "Official MCP SDK". Git installation ensures we get the correct version and allows for any specific branch/tag that might be required. The MCP protocol is still emerging, so getting the latest version is important for compatibility.

**Installation**:
```bash
pip install git+https://github.com/modelcontextprotocol/python-sdk.git@main
```

## ADR-002: FastAPI MCP Integration Pattern

**Decision**: Use the MCP SDK's recommended pattern for FastAPI integration, which typically involves creating an MCP server instance and mounting it as a sub-application.

**Rationale**: Following the SDK's recommended integration pattern ensures compatibility and reduces the risk of breaking changes. The official SDK documentation should provide the best practices for mounting the MCP server in a FastAPI application.

**Implementation Pattern**:
- Initialize MCP server with the required tools
- Mount the MCP server at the `/mcp` path in the FastAPI application
- Ensure the MCP server follows the same security and validation patterns as the rest of the application

## ADR-003: User ID Injection Mechanism

**Decision**: Use FastAPI dependencies to inject the authenticated user_id into each MCP tool function.

**Rationale**: This follows FastAPI best practices for handling authentication and ensures that the user_id is validated before reaching the tool functions. We can create a dependency that extracts and validates the user_id from headers or context that's established by Better Auth.

**Implementation**:
- Create a FastAPI dependency that validates user authentication
- Inject the user_id into each tool function via parameters
- Ensure all tools have access to the validated user_id

## ADR-004: Response Format Consistency

**Decision**: Create a standardized response format module that all tools use to ensure consistency with hackathon requirements.

**Rationale**: Having a centralized response formatting system ensures that all tools return data in the exact format required by the hackathon specifications and maintains consistency across different tool implementations.

**Implementation**:
- Define standard response structures for success cases
- Define standard error response structures
- Create helper functions for formatting responses consistently

## ADR-005: Error Handling Strategy

**Decision**: Implement a layered error handling approach that provides user-friendly messages while maintaining security.

**Rationale**: Proper error handling is critical for both user experience and security. We need to provide enough information for users to understand what went wrong without exposing system details that could be exploited.

**Implementation**:
- Catch specific database exceptions (e.g., task not found, unauthorized access)
- Map exceptions to user-friendly error messages
- Log detailed error information for debugging while returning sanitized messages to users