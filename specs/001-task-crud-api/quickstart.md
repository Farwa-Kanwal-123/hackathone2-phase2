# Quickstart: Task CRUD API

## Prerequisites

- Backend environment set up (Python 3.11+, Dependencies installed)
- Database running and migrated
- Valid JWT token from Auth service (or generated for testing)

## Testing with curl

### 1. Create a Task

```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Authorization: Bearer <YOUR_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Complete project documentation", "description": "Write spec and plan"}'
```

### 2. List My Tasks

```bash
curl http://localhost:8000/api/tasks \
  -H "Authorization: Bearer <YOUR_TOKEN>"
```

### 3. Update a Task

```bash
# Replace <TASK_ID> with actual UUID
curl -X PUT http://localhost:8000/api/tasks/<TASK_ID> \
  -H "Authorization: Bearer <YOUR_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title", "description": "Updated description", "completed": false}'
```

### 4. Toggle Completion

```bash
curl -X PATCH http://localhost:8000/api/tasks/<TASK_ID> \
  -H "Authorization: Bearer <YOUR_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'
```

### 5. Delete a Task

```bash
curl -X DELETE http://localhost:8000/api/tasks/<TASK_ID> \
  -H "Authorization: Bearer <YOUR_TOKEN>"
```
