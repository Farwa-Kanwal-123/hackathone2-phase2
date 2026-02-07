# Data Model: Task CRUD API

## Entity: Task

Represents a single item of work to be tracked by a user.

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `id` | UUID | Yes | (Generated) | Unique identifier for the task |
| `user_id` | UUID | Yes | - | Foreign key to User who owns the task |
| `title` | String | Yes | - | Short description of the task (max 255 chars) |
| `description` | Text | No | `None` | Detailed notes about the task |
| `completed` | Boolean | Yes | `False` | Current status of the task |
| `created_at` | DateTime | Yes | `Now()` | UTC timestamp of creation |
| `updated_at` | DateTime | Yes | `Now()` | UTC timestamp of last update |

### Relationships

- **Many-to-One**: Task `user_id` -> User `id`
  - Constraint: `ON DELETE CASCADE` (Deleting a user deletes their tasks)
  - Index: `idx_tasks_user_id` (for fast filtering by user)

### Validation Rules

1. `title` must not be empty or whitespace only.
2. `title` max length 255 characters.
3. `user_id` must be a valid UUID.

## State Transitions

- **Creation**: `None` -> `Task(completed=False)`
- **Completion**: `Task(completed=False)` -> `Task(completed=True)`
- **Uncompletion**: `Task(completed=True)` -> `Task(completed=False)`
- **Deletion**: `Task` -> `None`
