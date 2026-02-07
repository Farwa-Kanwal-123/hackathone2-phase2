# Research: Task CRUD API

**Feature**: 001-task-crud-api
**Date**: 2026-01-13

## 1. Authentication & User Identification

**Decision**: Use `Authorization: Bearer <token>` header with custom middleware to extract `user_id`.
**Rationale**:
- Standard practice for JWT authentication.
- Allows centralized validation logic in middleware or dependency injection.
- Consistent with "Better Auth" integration pattern.

## 2. Partial Updates (PATCH)

**Decision**: Implement `PATCH /tasks/{id}` accepting a subset of fields (primarily `completed`).
**Rationale**:
- `PUT` requires sending the entire resource, which is inefficient for simple status toggles.
- `PATCH` is semantically correct for partial modifications.
- SQLModel/Pydantic supports `exclude_unset=True` to easily handle partial updates.

## 3. Data Isolation Strategy

**Decision**: Enforce `user_id` filter on EVERY database query in the service layer.
**Rationale**:
- Prevents accidental data leakage at the code level.
- Even if an ID is guessed, the query `WHERE id = :id AND user_id = :current_user` will return nothing (effectively 404).

## 4. API Response Structure

**Decision**: Return Pydantic models (DTOs) tailored for responses, excluding internal metadata if necessary.
**Rationale**:
- Ensures consistent JSON output.
- Auto-generates OpenAPI documentation (Swagger UI).
- Validates data leaving the API boundary.

## 5. Alternatives Considered

- **Embedding Auth in Routes**: Rejected. Violates modularity principle. Middleware/Dependencies are cleaner.
- **Separate "Complete" Endpoint**: `POST /tasks/{id}/complete` considered but rejected in favor of RESTful `PATCH /tasks/{id}` with body `{"completed": true}` due to simplicity and standard compliance.
