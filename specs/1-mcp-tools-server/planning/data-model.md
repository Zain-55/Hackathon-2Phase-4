# MCP Tools Server Data Model

## Task Entity

### Fields
- **id**: Integer (Primary Key, Auto-increment)
- **title**: String (Required, max_length=255)
- **description**: String (Optional, max_length=1000)
- **status**: String (Default: "pending", Enum: ["pending", "completed"])
- **user_id**: String (Required, Foreign Key reference to user)
- **created_at**: DateTime (Auto-set on creation)
- **updated_at**: DateTime (Auto-update on modification)

### Relationships
- Task belongs to a User (via user_id foreign key)
- Each task is owned by exactly one user
- Users can have many tasks

### Validation Rules
- Title must be between 1 and 255 characters
- Description, if provided, must be between 1 and 1000 characters
- Status must be either "pending" or "completed"
- user_id must correspond to an existing user
- Task must be created with status "pending" by default

### State Transitions
- Initial state: status = "pending"
- Transition to "completed": when complete_task tool is called
- No reverse transition (completed tasks remain completed)

## Response Models

### Add Task Response
```json
{
  "task_id": integer,
  "status": "success",
  "title": string,
  "description": string,
  "created_at": datetime_string
}
```

### List Tasks Response
```json
[
  {
    "task_id": integer,
    "title": string,
    "description": string,
    "status": "pending" | "completed",
    "created_at": datetime_string
  }
]
```

### Complete/Delete Task Response
```json
{
  "task_id": integer,
  "status": "completed" | "deleted",
  "message": string
}
```

### Update Task Response
```json
{
  "task_id": integer,
  "status": "success",
  "title": string,
  "description": string,
  "updated_status": "pending" | "completed"
}
```

### Error Response
```json
{
  "error": "string",
  "status_code": integer
}
```