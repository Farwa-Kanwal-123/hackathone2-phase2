# Implementation Plan: User Authentication with Better Auth & JWT

**Branch**: `001-authentication` | **Date**: 2026-01-12 | **Spec**: `specs/authentication/spec.md`
**Input**: Feature specification from `/specs/authentication/spec.md`

## Summary

Implement secure user authentication using Better Auth for signup/signin and JWT tokens for API authentication. Users will signup/login through frontend forms, receive JWT tokens from Better Auth, and include those tokens in all API requests. Backend FastAPI middleware will verify JWT signatures, extract user IDs, and enforce data isolation so each user can only access their own tasks.

## Technical Context

**Language/Version**: Python 3.11+ (backend), TypeScript/JavaScript (frontend), PostgreSQL 15+ (database)
**Primary Dependencies**:
- Backend: FastAPI 0.100+, SQLModel 0.0.14+, python-jose[cryptography] (JWT), passlib[bcrypt] (password hashing)
- Frontend: Next.js 16+ (App Router), TypeScript, Tailwind CSS
- Auth: Better Auth library with JWT plugin
**Storage**: Neon Serverless PostgreSQL (users table, task table with foreign key)
**Testing**: pytest (backend), Vitest/Jest (frontend)
**Target Platform**: Web (Linux server for backend, browser for frontend)
**Project Type**: Web application (frontend + backend + database)
**Performance Goals**: JWT verification < 10ms, signup/login < 500ms, token validation < 50ms
**Constraints**: Zero plaintext passwords, all tokens signed with HMAC-SHA256, JWT expiration 7 days, BETTER_AUTH_SECRET via environment variable
**Scale/Scope**: Multi-user support, support 1000+ concurrent authenticated users

## Constitution Check

✅ **Accuracy**: All endpoints specified with exact error codes and response formats
✅ **Security**: JWT verification mandatory on all protected endpoints; user isolation enforced via token payload
✅ **Clarity**: Signup/login flows are straightforward; error messages are specific and actionable
✅ **Reproducibility**: Complete environment variable configuration; deployment instructions included
✅ **Modularity**: Authentication is middleware-based; business logic separated from auth verification

**Status**: PASS - Plan adheres to all constitution principles

## Project Structure

### Documentation (this feature)

```text
specs/authentication/
├── spec.md                    # ✅ Feature requirements (completed)
├── plan.md                    # This file (Implementation plan)
├── data-model.md              # Database schema and relationships
├── quickstart.md              # Setup and local development
├── contracts/                 # API contract definitions
│   ├── signup.json
│   ├── signin.json
│   └── jwt-validation.json
└── tasks.md                   # Phase 2 output - Task breakdown (/sp.tasks)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   ├── user.py           # SQLModel User with password hash
│   │   └── auth.py           # Authentication models (LoginRequest, TokenResponse)
│   ├── middleware/
│   │   └── auth.py           # JWT verification middleware
│   ├── services/
│   │   └── auth_service.py   # Signup, login, password hashing
│   ├── api/
│   │   └── auth.py           # Routes: POST /auth/signup, POST /auth/signin
│   ├── config.py             # Environment variables (BETTER_AUTH_SECRET)
│   └── main.py               # FastAPI app initialization
└── tests/
    ├── unit/
    │   ├── test_password_hashing.py
    │   └── test_jwt_verification.py
    └── integration/
        ├── test_signup_flow.py
        └── test_login_flow.py

frontend/
├── src/
│   ├── app/
│   │   ├── (auth)/
│   │   │   ├── signup/page.tsx      # Signup form
│   │   │   ├── signin/page.tsx      # Login form
│   │   │   └── layout.tsx
│   │   ├── tasks/page.tsx           # Protected tasks page
│   │   └── layout.tsx
│   ├── components/
│   │   ├── AuthForm.tsx             # Reusable form component
│   │   ├── ProtectedRoute.tsx       # JWT-checking wrapper
│   │   └── TokenProvider.tsx        # JWT token context
│   ├── services/
│   │   ├── api-client.ts            # Axios/fetch with JWT header
│   │   ├── auth-service.ts          # Signup/login service
│   │   └── storage.ts               # Secure JWT storage
│   └── types/
│       └── auth.ts                  # TypeScript types for auth
└── tests/
    ├── unit/
    │   └── test_token_storage.test.ts
    └── integration/
        └── test_auth_flow.test.ts

database/
├── migrations/
│   ├──001_create_users_table.sql
│   └── 002_create_tasks_table.sql
└── schema.sql                        # Complete schema definition
```

**Structure Decision**: Web application with separate backend (Python/FastAPI) and frontend (Next.js/TypeScript). Allows independent deployment, scaling, and testing. Database shared between backend and frontend via REST API.

## Architecture Overview

### 1. Better Auth Configuration (Frontend)

Better Auth is configured on the frontend to handle signup/signin. It manages the user registration flow, password validation, and JWT token generation.

**Setup**:
```typescript
// frontend/src/services/auth-service.ts
import { betterAuth } from "@better-auth/core"

export const auth = betterAuth({
  database: "postgresql",  // Uses Neon database
  secret: process.env.BETTER_AUTH_SECRET,
  plugins: [
    jwt({
      expiresIn: 604800,  // 7 days in seconds
    })
  ]
})
```

**Behavior**:
- Signup: POST `/api/auth/signup` → Better Auth validates → Creates user with bcrypt-hashed password → Returns success/error
- Login: POST `/api/auth/signin` → Better Auth verifies credentials → Generates JWT token → Returns token with user data
- Token includes: `userId`, `email`, `iat` (issued at), `exp` (expiration)

### 2. Frontend Implementation

**Signup Page** (`frontend/src/app/(auth)/signup/page.tsx`):
- Form captures: email, password, password confirmation
- Validates: email format, password length (8+ chars), passwords match
- On submit: calls Better Auth signup endpoint
- On success: redirects to signin page with success message
- On error: displays validation error message

**Login Page** (`frontend/src/app/(auth)/signin/page.tsx`):
- Form captures: email, password
- On submit: calls Better Auth signin endpoint
- On success: receives JWT token, stores in secure storage (httpOnly cookie or localStorage), redirects to tasks page
- On error: displays "Invalid email or password"

**Token Storage** (`frontend/src/services/storage.ts`):
- Store JWT token in httpOnly cookie (preferred) or localStorage
- Automatically attach token to all API requests
- Clear token on logout

**API Client** (`frontend/src/services/api-client.ts`):
- Create axios/fetch interceptor to attach JWT to all requests
- Add Authorization header: `Authorization: Bearer <token>`
- Handle 401 responses by redirecting to login

**Protected Routes**:
- Wrap protected pages with ProtectedRoute component
- Check for token presence; redirect to login if missing
- Pass user context to child components

### 3. Backend FastAPI Middleware & Verification

**JWT Middleware** (`backend/src/middleware/auth.py`):
```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthCredentials
import jwt
from datetime import datetime

def verify_jwt_token(credentials: HTTPAuthCredentials = Depends(HTTPBearer())) -> dict:
    """
    Verify JWT token from Authorization header.
    Extract user_id and email from payload.
    Raise 401 if token invalid or expired.
    """
    token = credentials.credentials
    try:
        payload = jwt.decode(
            token,
            key=os.getenv("BETTER_AUTH_SECRET"),
            algorithms=["HS256"]
        )
        user_id = payload.get("userId")
        email = payload.get("email")
        if not user_id or not email:
            raise HTTPException(status_code=401, detail="Invalid token")
        return {"user_id": user_id, "email": email}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

**Configuration** (`backend/src/config.py`):
```python
import os
from pydantic import BaseSettings

class Settings(BaseSettings):
    BETTER_AUTH_SECRET: str = os.getenv("BETTER_AUTH_SECRET")

    if not BETTER_AUTH_SECRET:
        raise ValueError("BETTER_AUTH_SECRET environment variable not set")
```

### 4. API Routes & Protection

**Signup Endpoint** (`POST /api/auth/signup`):
- Accept: email, password
- Validate: email format, password length
- Verify: email not already registered
- Hash: password with bcrypt (10+ rounds)
- Store: user in database
- Return: 200 with user ID, email, created_at OR 400/409 with error

**Login Endpoint** (`POST /api/auth/signin`):
- Accept: email, password
- Query: user by email (case-insensitive)
- Verify: password matches hash
- Generate: JWT token using Better Auth
- Return: 200 with token, user data, expiration OR 401 with error

**Protected Task Routes** (all require valid JWT token):
- `GET /api/tasks`: List tasks for authenticated user
  - Extract user_id from token
  - Query: tasks WHERE user_id = authenticated_user_id
  - Return: 200 with user-specific tasks
  - Error: 401 if no token, 401 if invalid token

- `POST /api/tasks`: Create task for authenticated user
  - Extract user_id from token
  - Validate: title (required), description (optional)
  - Store: task with user_id = authenticated_user_id
  - Return: 201 with created task
  - Error: 401 if no token

- `GET /api/tasks/{id}`: Get single task
  - Extract user_id from token
  - Query: task WHERE id = id AND user_id = authenticated_user_id
  - Return: 200 with task OR 404 if not found OR 403 if user_id mismatch
  - Error: 401 if no token

- `PATCH /api/tasks/{id}`: Update task
  - Extract user_id from token
  - Verify: task user_id matches authenticated user_id (403 if not)
  - Update: task with new values
  - Return: 200 with updated task
  - Error: 401 if no token, 403 if ownership mismatch

- `DELETE /api/tasks/{id}`: Delete task
  - Extract user_id from token
  - Verify: task user_id matches authenticated user_id (403 if not)
  - Delete: task from database
  - Return: 204 No Content
  - Error: 401 if no token, 403 if ownership mismatch

### 5. Database Schema

**Users Table**:
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
```

**Tasks Table** (already exists, updated with foreign key):
```sql
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_created_at ON tasks(created_at);
```

## Implementation Phases

### Phase 1: Backend Setup (auth-specialist, backend-specialist, neon-db-specialist)

1. **Database**: Create users table, migrate tasks table to add user_id foreign key
2. **Auth Service**: Implement password hashing with bcrypt, user creation/lookup
3. **JWT Middleware**: Implement token verification and user context injection
4. **Auth Routes**: Implement POST /api/auth/signup and POST /api/auth/signin
5. **Tests**: Unit tests for password hashing, JWT verification; integration tests for auth endpoints

### Phase 2: Frontend Setup (frontend-specialist)

1. **Pages**: Create signup page, signin page
2. **Forms**: Build reusable auth form component with validation
3. **Storage**: Implement secure JWT token storage
4. **API Client**: Create axios interceptor to attach JWT to all requests
5. **Protected Routes**: Implement route protection and redirection
6. **Tests**: Test auth flows, token storage, API client

### Phase 3: Task Route Protection (backend-specialist)

1. **Middleware Application**: Apply JWT verification to all task routes
2. **Query Filtering**: Filter all queries by authenticated user_id
3. **Ownership Enforcement**: Verify user_id on create/update/delete operations
4. **Error Handling**: Return 401 for auth errors, 403 for ownership violations
5. **Tests**: Integration tests for protected routes, cross-user access prevention

### Phase 4: End-to-End Testing (all agents)

1. **Signup Flow**: Test complete signup → email validation → password requirements
2. **Login Flow**: Test complete login → token issuance → token storage
3. **API Integration**: Test authenticated API requests → token in header → user-specific data
4. **Data Isolation**: Test user A cannot access user B's tasks
5. **Token Expiry**: Test expired tokens return 401
6. **Error Scenarios**: Test all error paths (invalid email, duplicate email, wrong password, missing token, expired token)

## Key Design Decisions

### JWT vs. Session-Based Authentication
- **Decision**: JWT (stateless)
- **Rationale**: Simpler scaling, no session storage needed, enables multi-device support
- **Trade-off**: Cannot revoke tokens mid-expiry (acceptable for this project; use token expiry as revocation strategy)

### Token Expiration (7 days)
- **Decision**: 7-day expiration
- **Rationale**: Balance between security (shorter = more secure) and user experience (longer = fewer re-logins)
- **Trade-off**: Could add refresh tokens for longer sessions; deferred to Phase 3

### Password Hashing (bcrypt with 10+ rounds)
- **Decision**: bcrypt with 10 rounds minimum
- **Rationale**: Industry standard, resistant to GPU attacks, naturally slow
- **Trade-off**: Slower than alternatives; acceptable for authentication (non-critical path)

### User Data Isolation via Token
- **Decision**: Extract user_id from token, verify on every query
- **Rationale**: Ensures no accidental cross-user data exposure; enforceable at middleware level
- **Trade-off**: Slight performance overhead (JWT decode); minimal (< 1ms)

### Frontend Token Storage
- **Decision**: httpOnly cookie (preferred) OR localStorage
- **Rationale**: httpOnly prevents JavaScript access (XSS protection); localStorage for simplicity
- **Trade-off**: httpOnly more secure but requires server-side cookie handling; localStorage simpler but vulnerable to XSS

## Testing Strategy

### Unit Tests
- Password hashing: verify bcrypt hash creation and verification
- JWT verification: verify payload extraction, expiration checking, signature validation
- Email validation: verify email format checking

### Integration Tests
- Signup flow: invalid email, duplicate email, weak password, valid signup
- Login flow: invalid email, wrong password, valid login with token
- Protected routes: valid token → user data, no token → 401, expired token → 401, cross-user access → 403

### End-to-End Tests
- Complete signup → login → create task → get task → delete task → logout
- Multi-user scenario: user A creates task, user B cannot access it
- Token expiry: wait for expiration, verify 401 on next request

## Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|-----------|
| BETTER_AUTH_SECRET not set | Application fails to start | Validate on startup; clear error message |
| JWT token exposed in logs | Security breach | Never log tokens; sanitize error messages |
| User can modify token in browser | Data breach | Signature verification on backend (cannot modify without secret) |
| Token expiry too short | Poor UX | 7 days balances security/UX; can be adjusted |
| Password hashing too slow | Signup/login slowness | bcrypt 10 rounds acceptable (< 500ms); monitor if needed |

## Success Metrics

- ✅ Users can signup with valid email/password
- ✅ Users can login and receive JWT token
- ✅ JWT token is verified on all protected endpoints
- ✅ User can only access their own tasks (403 on cross-user access)
- ✅ All 20+ acceptance scenarios from spec pass
- ✅ Zero authentication-related security vulnerabilities
- ✅ JWT verification completes in < 10ms
- ✅ Signup/login completes in < 500ms

## Next Steps

1. **Task Phase** (`/sp.tasks`): Break plan into implementable tasks for each agent
2. **Implementation**: Execute tasks using auth-specialist, backend-specialist, frontend-specialist, neon-db-specialist agents
3. **Testing**: Run full test suite and validate all acceptance scenarios
4. **ADR**: Document key architectural decisions (JWT vs sessions, 7-day expiry, etc.)

## Files to Create/Modify

**New Files**:
- `backend/src/models/user.py`
- `backend/src/models/auth.py`
- `backend/src/middleware/auth.py`
- `backend/src/services/auth_service.py`
- `backend/src/api/auth.py`
- `backend/src/config.py`
- `frontend/src/app/(auth)/signup/page.tsx`
- `frontend/src/app/(auth)/signin/page.tsx`
- `frontend/src/components/AuthForm.tsx`
- `frontend/src/components/ProtectedRoute.tsx`
- `frontend/src/services/api-client.ts`
- `frontend/src/services/auth-service.ts`
- `frontend/src/services/storage.ts`
- `database/migrations/001_create_users_table.sql`

**Modified Files**:
- `database/migrations/002_create_tasks_table.sql` (add user_id foreign key)
- `backend/src/main.py` (add JWT middleware)
- `frontend/src/app/layout.tsx` (add TokenProvider)

## Constitution Alignment

✅ **Accuracy**: All components (middleware, routes, token format) follow specification exactly
✅ **Security**: JWT verification on every protected request; user isolation enforced
✅ **Clarity**: Clear separation of concerns; signup/login flows are intuitive
✅ **Reproducibility**: Environment variable configuration; complete setup instructions
✅ **Modularity**: Authentication middleware is reusable; clean separation from business logic

---

This plan is ready for task phase breakdown. Proceed with `/sp.tasks` to create specific, testable implementation tasks for each agent.
