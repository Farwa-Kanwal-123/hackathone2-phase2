# Feature Specification: Task CRUD API

**Feature Branch**: `001-task-crud-api`
**Created**: 2026-01-13
**Status**: Draft
**Input**: User description provided in terminal

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Create a Personal Task (Priority: P1)

As a registered user, I want to create a new task with a title and optional description so that I can track items I need to complete.

**Why this priority**: Creating tasks is the fundamental entry point for the application. Without tasks, there is no value.

**Independent Test**: Can be tested by sending a POST request with authentication token and verifying the response contains the created task data.

**Acceptance Scenarios**:

1. **Given** an authenticated user, **When** they send a POST request with a valid title, **Then** the system creates the task and returns 201 Created with the task details.
2. **Given** an authenticated user, **When** they send a POST request without a title, **Then** the system rejects it with 422 Unprocessable Entity.
3. **Given** an unauthenticated user, **When** they attempt to create a task, **Then** the system rejects it with 401 Unauthorized.

---

### User Story 2 - View My Tasks (Priority: P1)

As a registered user, I want to see a list of only my own tasks so that I can review my workload without seeing other users' private data.

**Why this priority**: Users need to see what they have created. Privacy is critical for a multi-user system.

**Independent Test**: Create tasks for User A and User B. Authenticate as User A and request the list. Verify only User A's tasks are returned.

**Acceptance Scenarios**:

1. **Given** a user with 5 tasks, **When** they request their task list, **Then** the system returns all 5 tasks.
2. **Given** User A and User B both have tasks, **When** User A requests their list, **Then** they see ONLY their tasks and none from User B.
3. **Given** a new user with no tasks, **When** they request their list, **Then** the system returns an empty list (200 OK).

---

### User Story 3 - Update Task Details (Priority: P2)

As a registered user, I want to update the title or description of a task so that I can correct mistakes or add details.

**Why this priority**: Tasks evolve, and users need to modify them.

**Independent Test**: Create a task, then send a PUT request to update it. Verify the changes are persisted.

**Acceptance Scenarios**:

1. **Given** an existing task, **When** the owner sends update data, **Then** the system updates the task and returns the new state.
2. **Given** a task belonging to User A, **When** User B attempts to update it, **Then** the system returns 404 Not Found (hiding the existence of the task).

---

### User Story 4 - Complete a Task (Priority: P2)

As a registered user, I want to mark a task as completed so I can track my progress.

**Why this priority**: Task completion is the primary workflow for a todo app.

**Independent Test**: Create an incomplete task, send a PATCH request to toggle completion, verify status changes.

**Acceptance Scenarios**:

1. **Given** an incomplete task, **When** the owner marks it complete, **Then** the status updates to true.
2. **Given** a completed task, **When** the owner marks it incomplete, **Then** the status updates to false.

---

### User Story 5 - Delete a Task (Priority: P3)

As a registered user, I want to delete a task I no longer need so I can keep my list organized.

**Why this priority**: Cleanup is important but less critical than creation and completion.

**Independent Test**: Create a task, delete it, then try to fetch it again to confirm it's gone.

**Acceptance Scenarios**:

1. **Given** an existing task, **When** the owner deletes it, **Then** the system removes it and returns 204 No Content.
2. **Given** a deleted task, **When** the user tries to fetch it, **Then** the system returns 404 Not Found.

### Edge Cases

- **Invalid Token**: expired or malformed JWTs must be rejected (401).
- **ID Injection**: Attempts to access valid UUIDs belonging to other users must fail (404).
- **Missing Data**: Required fields (title) must be validated (422).
- **Database Failure**: System should handle DB connection issues gracefully (500).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide RESTful endpoints for Create, Read, Update, and Delete operations on tasks.
- **FR-002**: System MUST validate JWT tokens on every protected endpoint request.
- **FR-003**: System MUST extract the user ID from the JWT to scope all database queries.
- **FR-004**: System MUST prevent users from accessing, modifying, or deleting tasks belonging to other users.
- **FR-005**: System MUST return 404 Not Found for any resource ID that does not belong to the requesting user (even if it exists).
- **FR-006**: System MUST validate that task titles are present and not empty.
- **FR-007**: System MUST support partial updates for task completion status.

### Key Entities

- **Task**: The primary unit of work
  - **id**: Unique identifier (UUID)
  - **user_id**: Reference to the owner (from Auth system)
  - **title**: Short description (text, required)
  - **description**: Detailed notes (text, optional)
  - **completed**: Status flag (boolean, default false)
  - **created_at**: Timestamp
  - **updated_at**: Timestamp

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: **100%** of defined API endpoints (POST, GET list, GET single, PUT, PATCH, DELETE) are implemented and functional.
- **SC-002**: **100%** of requests to other users' resources result in 404 Not Found (Security/Privacy compliance).
- **SC-003**: **100%** of endpoints require valid authentication.
- **SC-004**: All endpoints return appropriate HTTP status codes (201 for create, 200 for success, 204 for delete, 4xx for user errors).
