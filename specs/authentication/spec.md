# Feature Specification: User Authentication with Better Auth & JWT

**Feature Branch**: `001-authentication`
**Created**: 2026-01-12
**Status**: Active
**Input**: User description: "Implementing user signup/signin with Better Auth and integrating JWT authentication for secure API access"

## User Scenarios & Testing

### User Story 1 - New User Registration (Priority: P1)

A new user discovers the application and wants to create an account. They navigate to the signup page, enter their email and password, and receive confirmation that their account was created successfully.

**Why this priority**: User registration is the foundational capability - without this, no other authentication flows work. Every feature depends on a user existing in the system.

**Independent Test**: Can be fully tested by visiting signup page, entering valid email/password, receiving success confirmation, and verifying user can login with those credentials.

**Acceptance Scenarios**:

1. **Given** user is on signup page, **When** user enters valid email and password, **Then** account is created and user is redirected to login page with success message
2. **Given** user is on signup page, **When** user enters email that already exists, **Then** error message displays "Email already registered"
3. **Given** user is on signup page, **When** user enters invalid email format (e.g., "notanemail"), **Then** error message displays "Invalid email format"
4. **Given** user is on signup page, **When** user enters password shorter than 8 characters, **Then** error message displays "Password must be at least 8 characters"
5. **Given** user is on signup page, **When** user submits form without email, **Then** error message displays "Email is required"
6. **Given** user is on signup page, **When** user submits form without password, **Then** error message displays "Password is required"

---

### User Story 2 - User Login and Token Issuance (Priority: P1)

A registered user wants to access their tasks. They navigate to the login page, enter their email and password, and receive a JWT token. This token is stored in the browser and automatically included in subsequent API requests.

**Why this priority**: Login is critical - without issuing valid JWT tokens, users cannot access protected resources. This enables the entire authenticated API layer.

**Independent Test**: Can be fully tested by logging in with valid credentials, verifying JWT token is issued and stored, and confirming token is included in API requests.

**Acceptance Scenarios**:

1. **Given** registered user is on login page, **When** user enters correct email and password, **Then** JWT token is issued and stored, user is redirected to tasks page
2. **Given** user is on login page, **When** user enters incorrect password, **Then** error message displays "Invalid email or password"
3. **Given** user is on login page, **When** user enters unregistered email, **Then** error message displays "Invalid email or password"
4. **Given** user is on login page, **When** user submits form without email, **Then** error message displays "Email is required"
5. **Given** user is on login page, **When** user submits form without password, **Then** error message displays "Password is required"
6. **Given** user successfully logs in, **When** user opens browser developer tools, **Then** JWT token is visible in Authorization header of API requests

---

### User Story 3 - JWT Token Verification on API Requests (Priority: P1)

When an authenticated user makes an API request (e.g., viewing tasks), the backend receives the JWT token in the Authorization header, verifies it's valid, decodes the user ID, and only returns data belonging to that user.

**Why this priority**: This is the security foundation - without proper token verification, data isolation cannot be enforced. All subsequent API operations depend on this.

**Independent Test**: Can be fully tested by making authenticated API requests with valid token, verifying backend returns only user-specific data, then attempting same request with missing/invalid token and verifying 401 response.

**Acceptance Scenarios**:

1. **Given** user has valid JWT token, **When** user makes GET request to `/api/tasks` with token in Authorization header, **Then** backend returns only tasks belonging to that user with 200 status
2. **Given** user has valid JWT token, **When** user makes API request without Authorization header, **Then** backend returns 401 Unauthorized error
3. **Given** user has valid JWT token, **When** user makes API request with malformed Authorization header (e.g., "Bearer invalidtoken"), **Then** backend returns 401 Unauthorized error
4. **Given** user has valid JWT token, **When** user makes API request with expired token, **Then** backend returns 401 Unauthorized error
5. **Given** user has valid JWT token for user A, **When** user attempts to access tasks for user B (e.g., GET `/api/tasks/user-b-task-id`), **Then** backend returns 403 Forbidden error

---

### User Story 4 - Automatic Token Inclusion in Frontend (Priority: P2)

Frontend automatically attaches the JWT token to all API requests without requiring manual header management. When user logs out or token expires, frontend handles cleanup.

**Why this priority**: This improves developer experience and reduces bugs from missing tokens. Enables cleaner API client implementation. Not strictly required for MVP but prevents common security oversights.

**Independent Test**: Can be fully tested by inspecting network requests and verifying Authorization header is present on all API calls made after login.

**Acceptance Scenarios**:

1. **Given** user is logged in, **When** user creates a task via form, **Then** POST request to `/api/tasks` includes Authorization header with JWT token
2. **Given** user is logged in, **When** user updates a task, **Then** PATCH request includes Authorization header with JWT token
3. **Given** user is logged in, **When** user deletes a task, **Then** DELETE request includes Authorization header with JWT token
4. **Given** user logs out, **When** user attempts to make API request, **Then** no Authorization header is sent and backend returns 401

---

### Edge Cases

- What happens when JWT token expires mid-session? (Backend should return 401; frontend should prompt user to login again)
- How does system handle token reuse attacks? (Each token includes iat/exp; expired tokens are rejected)
- What happens if user modifies token in browser? (Signature verification fails; backend returns 401)
- How does system handle concurrent requests from same user? (All tokens with same userId are valid; no special concurrency handling needed)
- What happens if BETTER_AUTH_SECRET environment variable is not set? (Application should fail to start with clear error message)
- How does system handle very long passwords (e.g., 10000+ characters)? (Accept up to 1000 characters; truncate or reject gracefully)
- What happens if user attempts signup with uppercase/lowercase email variations (e.g., "User@Example.com" vs "user@example.com")? (Email should be normalized to lowercase for lookup; display to user as entered)

## Requirements

### Functional Requirements

- **FR-001**: System MUST allow users to signup with email and password via Better Auth
- **FR-002**: System MUST validate email format during signup (RFC 5322 compliance)
- **FR-003**: System MUST require password to be at least 8 characters during signup
- **FR-004**: System MUST reject signup if email already exists in database
- **FR-005**: System MUST hash passwords using bcrypt with minimum 10 rounds before storage
- **FR-006**: System MUST allow registered users to login with correct email and password
- **FR-007**: System MUST reject login with error "Invalid email or password" for incorrect credentials (no email enumeration)
- **FR-008**: System MUST issue JWT token on successful login that includes user ID and email
- **FR-009**: System MUST set JWT token expiration to 7 days (604800 seconds)
- **FR-010**: System MUST include JWT token payload with: userId, email, iat (issued at), exp (expiration)
- **FR-011**: System MUST verify JWT signature on all protected API endpoints using BETTER_AUTH_SECRET
- **FR-012**: System MUST reject requests with missing Authorization header with 401 Unauthorized
- **FR-013**: System MUST reject requests with invalid JWT token with 401 Unauthorized
- **FR-014**: System MUST reject requests with expired JWT token with 401 Unauthorized
- **FR-015**: System MUST extract user ID from JWT payload and verify it matches the resource owner
- **FR-016**: System MUST return 403 Forbidden when user attempts to access another user's resources
- **FR-017**: Frontend MUST automatically attach JWT token to Authorization header in all API requests after login
- **FR-018**: Frontend MUST store JWT token securely (httpOnly cookie or secure storage)
- **FR-019**: Frontend MUST clear JWT token on logout and redirect to login page
- **FR-020**: System MUST use BETTER_AUTH_SECRET environment variable for JWT signing and verification

### Non-Functional Requirements

- **NFR-001**: JWT token verification must complete in under 10ms
- **NFR-002**: Signup/login operations must complete in under 500ms (excluding network latency)
- **NFR-003**: System must support 1000 concurrent authenticated users without token verification degradation
- **NFR-004**: All passwords in storage must be hashed (zero plaintext passwords in database)
- **NFR-005**: BETTER_AUTH_SECRET must never appear in logs, error messages, or configuration files

### Key Entities

- **User**: Represents a registered user with email, password hash, user ID, and account metadata
  - Attributes: id (UUID), email (unique, lowercase), password_hash (bcrypt), created_at, updated_at
  - Constraint: email must be unique across all users

- **JWT Token**: Self-contained credential issued on login
  - Payload: userId, email, iat (issued at), exp (expiration)
  - Signature: HMAC-SHA256 using BETTER_AUTH_SECRET
  - Expiration: 7 days from issuance

- **Authentication Session**: Represents active login
  - Attributes: user_id, token, issued_at, expires_at
  - Constraint: one active session per user (or allow multiple sessions for multi-device support)

## Success Criteria

### Measurable Outcomes

- **SC-001**: Users can complete signup in under 2 minutes with valid email and password
- **SC-002**: Users can complete login in under 30 seconds with correct credentials
- **SC-003**: JWT token is successfully issued on login and valid for 7 days
- **SC-004**: All API endpoints reject unauthorized requests with 401 status code
- **SC-005**: No user can access another user's tasks; 403 Forbidden enforced on cross-user access
- **SC-006**: JWT token verification completes in under 10ms on average
- **SC-007**: Zero authentication-related security vulnerabilities as verified by code review
- **SC-008**: Frontend automatically includes JWT token in 100% of authenticated API requests
- **SC-009**: Password storage is verified bcrypt-hashed; zero plaintext passwords in production
- **SC-010**: Login endpoint responds with 200 and valid token for correct credentials; 401 for incorrect credentials

## API Contracts

### Signup Endpoint

**Request**:
```
POST /api/auth/signup
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePassword123"
}
```

**Response (200 - Success)**:
```json
{
  "message": "Account created successfully",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "created_at": "2026-01-12T10:30:00Z"
  }
}
```

**Response (400 - Validation Error)**:
```json
{
  "error": "Invalid email format",
  "field": "email"
}
```

**Response (409 - Email Already Exists)**:
```json
{
  "error": "Email already registered",
  "field": "email"
}
```

---

### Login Endpoint

**Request**:
```
POST /api/auth/signin
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePassword123"
}
```

**Response (200 - Success)**:
```json
{
  "message": "Login successful",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com"
  },
  "expires_at": "2026-01-19T10:30:00Z"
}
```

**Response (401 - Invalid Credentials)**:
```json
{
  "error": "Invalid email or password"
}
```

---

### Protected API Request Example

**Request**:
```
GET /api/tasks
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 - Success)**:
```json
{
  "message": "Tasks retrieved successfully",
  "data": [
    {
      "id": "task-1",
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "title": "Buy groceries",
      "completed": false
    }
  ]
}
```

**Response (401 - Missing/Invalid Token)**:
```json
{
  "error": "Unauthorized",
  "detail": "Invalid or missing authentication token"
}
```

**Response (403 - Access Denied)**:
```json
{
  "error": "Forbidden",
  "detail": "You do not have permission to access this resource"
}
```

## Constraints & Non-Goals

### Constraints
- JWT token MUST be included in `Authorization: Bearer <token>` header for all authenticated requests
- BETTER_AUTH_SECRET MUST be configured via environment variable (no hardcoding)
- Backend MUST verify JWT on every protected request
- All passwords MUST be hashed with bcrypt (minimum 10 rounds)
- Frontend MUST securely store JWT (httpOnly cookie recommended)

### Not Building
- OAuth or third-party authentication (Google, Facebook, etc.)
- Social login integrations
- Password recovery/reset flows
- Multi-factor authentication (2FA, TOTP)
- Role-based access control (RBAC) beyond single-user data isolation
- Session management (sessions derived from JWT tokens)
- Account suspension or privilege levels
- Email verification on signup

## Constitution Alignment

This specification adheres to the project constitution:

✅ **Accuracy**: All endpoint behaviors, error codes, and token handling are explicitly specified
✅ **Security**: JWT verification and user data isolation are enforced on every operation
✅ **Clarity**: Signup/login flows are intuitive; error messages are clear and actionable
✅ **Reproducibility**: Complete API contracts and environment variable configuration documented
✅ **Modularity**: Authentication is middleware-based, cleanly separated from business logic

## Next Steps

1. **Plan Phase** (`/sp.plan`): Design architecture for Better Auth integration, JWT middleware, and database schema
2. **Tasks Phase** (`/sp.tasks`): Break specification into implementable tasks for each agent (auth-specialist, backend-specialist, frontend-specialist, neon-db-specialist)
3. **Implementation**: Execute tasks using appropriate agents
4. **Validation**: Test all scenarios and verify success criteria
