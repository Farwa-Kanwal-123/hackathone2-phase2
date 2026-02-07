---
description: "Task breakdown for User Authentication with Better Auth & JWT"
---

# Tasks: User Authentication with Better Auth & JWT

**Input**: Design documents from `specs/authentication/` (spec.md, plan.md)
**Prerequisites**: ✅ plan.md (required), ✅ spec.md (required)

**Organization**: Tasks grouped by user story and implementation phase, enabling independent development and testing of each component.

**Format**: `[ID] [P?] [Story] Description`
- **[P]**: Can run in parallel (different files/modules, no dependencies)
- **[Story]**: User story this task belongs to (US1, US2, US3, US4)

---

## Phase 1: Database Setup (Foundational)

**Purpose**: Create database schema and migrations for user authentication

⚠️ **CRITICAL**: Must be complete before any backend/frontend work begins

- [ ] T001 [DB] Create users table migration in `database/migrations/001_create_users_table.sql`
  - Table: `users` with id (UUID), email (unique), password_hash, created_at, updated_at
  - Index on email for fast lookup
  - Constraint: email not null, unique
  - Uses UTC timestamps

- [ ] T002 [DB] Modify tasks table migration in `database/migrations/002_create_tasks_table.sql`
  - Add `user_id` (UUID, NOT NULL) foreign key to users table
  - Add ON DELETE CASCADE for data consistency
  - Create index on user_id for query performance
  - Constraint: task ownership via user_id

- [ ] T003 [DB] Create/verify database connection in `backend/src/config.py`
  - Load DATABASE_URL from environment variable
  - Validate connection on startup
  - Handle connection pooling for Neon Serverless

**Checkpoint**: Database schema ready - backend can create/query users and tasks with ownership

---

## Phase 2: Backend Infrastructure (Foundational)

**Purpose**: Create core authentication infrastructure for backend

⚠️ **CRITICAL**: Must be complete before US1/US2/US3/US4 work begins

- [ ] T004 [P] [AUTH] Create User model in `backend/src/models/user.py`
  - SQLModel with fields: id, email, password_hash, created_at, updated_at
  - Table name: `users`
  - Constraint: email unique
  - No password field in response models

- [ ] T005 [P] [AUTH] Create Auth request/response models in `backend/src/models/auth.py`
  - SignupRequest: email (str), password (str)
  - SignupResponse: user (User), message (str)
  - SigninRequest: email (str), password (str)
  - SigninResponse: token (str), user (User), expires_at (datetime), message (str)
  - TokenPayload: userId (str), email (str), iat (int), exp (int)

- [ ] T006 [P] [AUTH] Create environment config in `backend/src/config.py`
  - Load BETTER_AUTH_SECRET from environment
  - Load DATABASE_URL from environment
  - Load JWT_EXPIRATION (default 604800 = 7 days)
  - Validate all required variables on startup
  - Raise ValueError with clear message if missing

- [ ] T007 [P] [AUTH] Create JWT utility functions in `backend/src/utils/jwt.py`
  - `create_jwt_token(user_id: str, email: str, secret: str, expiration: int) -> str`
    - Create JWT with HS256 algorithm
    - Include userId, email, iat, exp in payload
    - Sign with BETTER_AUTH_SECRET
  - `verify_jwt_token(token: str, secret: str) -> dict`
    - Verify signature using BETTER_AUTH_SECRET
    - Check expiration (raise ExpiredSignatureError if expired)
    - Return decoded payload (userId, email, iat, exp)
    - Raise InvalidTokenError for invalid tokens

- [ ] T008 [P] [AUTH] Create password utility functions in `backend/src/utils/password.py`
  - `hash_password(password: str) -> str`
    - Use bcrypt with minimum 10 rounds
    - Return hashed password string
  - `verify_password(password: str, password_hash: str) -> bool`
    - Compare plaintext password with bcrypt hash
    - Return True if match, False otherwise

- [ ] T009 [AUTH] Create JWT middleware in `backend/src/middleware/auth.py`
  - `verify_jwt_token(credentials: HTTPAuthCredentials = Depends(HTTPBearer())) -> dict`
    - Extract token from Authorization: Bearer header
    - Call JWT utility verify_jwt_token()
    - Raise HTTPException(401) if invalid/expired
    - Return {user_id, email} dict (depends on T007)
  - `get_current_user(token_data: dict = Depends(verify_jwt_token)) -> dict`
    - Return token_data with user_id and email
    - Used as dependency in protected routes

- [ ] T010 [AUTH] Create auth service in `backend/src/services/auth_service.py`
  - `create_user(email: str, password: str, session: Session) -> User`
    - Validate email format (RFC 5322)
    - Validate password length (8+ characters)
    - Check if email already exists (raise ValueError if duplicate)
    - Hash password using password utility
    - Create and save User to database
    - Return created User
  - `authenticate_user(email: str, password: str, session: Session) -> User`
    - Query user by email (case-insensitive)
    - Return None if not found
    - Verify password hash
    - Return user if match, None otherwise
  - (depends on T004, T005, T006, T008)

**Checkpoint**: Backend infrastructure ready - database, models, utilities, middleware, service ready for implementation

---

## Phase 3: Backend Auth Endpoints (User Story 1 & 2)

**Purpose**: Implement signup and login endpoints

### Tests for User Stories 1 & 2

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T011 [P] [US1] Contract test for signup in `backend/tests/contract/test_signup.py`
  - Test valid signup: email, password → 200, user object
  - Test duplicate email: same email twice → 409 error
  - Test invalid email format: "notanemail" → 400 error
  - Test weak password: < 8 chars → 400 error
  - Verify response format matches SignupResponse model

- [ ] T012 [P] [US1] Contract test for signin in `backend/tests/contract/test_signin.py`
  - Test valid login: correct email/password → 200, JWT token
  - Test invalid email: unregistered email → 401 error
  - Test wrong password: correct email, wrong password → 401 error
  - Test missing credentials: no email → 400 error
  - Verify token is valid JWT and can be decoded
  - Verify response format matches SigninResponse model

- [ ] T013 [P] [US1] Integration test for signup flow in `backend/tests/integration/test_signup_flow.py`
  - Test complete signup: register user → verify in database → verify password hashed
  - Test email uniqueness: create user → try duplicate → verify error
  - Test case sensitivity: create "User@Example.com" → cannot create "user@example.com"
  - (depends on T001, T002, T003)

- [ ] T014 [P] [US1] Integration test for signin flow in `backend/tests/integration/test_signin_flow.py`
  - Test complete login: register user → login → verify JWT issued
  - Test token contains correct user_id and email
  - Test token expiration is set correctly (7 days)
  - (depends on T001, T002, T003)

### Implementation for User Stories 1 & 2

- [ ] T015 [US1] Implement signup endpoint in `backend/src/api/auth.py`
  - Route: POST /api/auth/signup
  - Input: SignupRequest (email, password)
  - Call auth_service.create_user()
  - Return 200 with SignupResponse: {message, user}
  - Return 400 with error for validation failures
  - Return 409 with error for duplicate email
  - Error response: {error: "message", field: "email" or "password"}
  - (depends on T005, T010, T011, T013)

- [ ] T016 [US2] Implement signin endpoint in `backend/src/api/auth.py`
  - Route: POST /api/auth/signin
  - Input: SigninRequest (email, password)
  - Call auth_service.authenticate_user()
  - If user found: create JWT token using JWT utility
  - Return 200 with SigninResponse: {message, token, user, expires_at}
  - Return 401 with error "Invalid email or password" for auth failure (no email enumeration)
  - Error response: {error: "Invalid email or password"}
  - (depends on T005, T007, T010, T012, T014)

- [ ] T017 [US1] Add validation to signup in `backend/src/api/auth.py`
  - Validate email format using regex or email-validator library
  - Validate password length (8+ characters)
  - Return 400 with specific error message for each validation failure
  - (depends on T015)

- [ ] T018 [US2] Add validation to signin in `backend/src/api/auth.py`
  - Validate email and password not empty
  - Return 400 with specific error message if missing
  - (depends on T016)

- [ ] T019 [US1,US2] Add error handling to auth endpoints in `backend/src/api/auth.py`
  - Catch database exceptions and return 500 with generic error
  - Catch validation exceptions and return 400
  - Log all errors with context (email, operation)
  - (depends on T015, T016)

- [ ] T020 [US1,US2] Add logging to auth service in `backend/src/services/auth_service.py`
  - Log user creation attempts (success and failures)
  - Log login attempts (success and failures)
  - Log validation errors (invalid email, duplicate email, weak password)
  - Do NOT log passwords or tokens
  - (depends on T010)

- [ ] T021 [US1,US2] Initialize FastAPI app with auth routes in `backend/src/main.py`
  - Create FastAPI app
  - Configure CORS for frontend domain
  - Include auth router
  - (depends on T015, T016)

**Checkpoint**: Signup and login endpoints working - users can register and login, receive JWT tokens

---

## Phase 4: Frontend Auth Infrastructure (Foundational)

**Purpose**: Create frontend infrastructure for authentication

⚠️ **CRITICAL**: Must be complete before US1/US2/US3/US4 frontend work begins

- [ ] T022 [P] [AUTH] Create TypeScript types in `frontend/src/types/auth.ts`
  - SignupRequest: email (string), password (string)
  - SigninRequest: email (string), password (string)
  - SignupResponse: user (User), message (string)
  - SigninResponse: token (string), user (User), expires_at (string)
  - User: id (string), email (string), created_at (string)
  - AuthContext: user (User | null), token (string | null), isLoading (boolean), error (string | null)

- [ ] T023 [P] [AUTH] Create API client with JWT interceptor in `frontend/src/services/api-client.ts`
  - Create axios/fetch instance
  - Add request interceptor to attach JWT token to Authorization header
    - Get token from storage
    - Add `Authorization: Bearer <token>` header to all requests
  - Add response interceptor to handle 401 responses
    - Clear token and redirect to /signin on 401
  - Handle missing/invalid tokens gracefully

- [ ] T024 [P] [AUTH] Create JWT storage service in `frontend/src/services/storage.ts`
  - `saveToken(token: string) -> void`
    - Save to httpOnly cookie or localStorage
    - Note: Next.js middleware recommends httpOnly cookie via server-side auth
  - `getToken() -> string | null`
    - Retrieve token from storage
  - `clearToken() -> void`
    - Remove token from storage on logout
  - Test for localStorage availability (fallback if needed)

- [ ] T025 [P] [AUTH] Create auth service in `frontend/src/services/auth-service.ts`
  - `signup(email: string, password: string) -> Promise<SignupResponse>`
    - POST /api/auth/signup with email, password
    - Handle validation errors (400)
    - Return user data or throw error
  - `signin(email: string, password: string) -> Promise<SigninResponse>`
    - POST /api/auth/signin with email, password
    - Handle auth errors (401)
    - Save returned token using storage service
    - Return user data or throw error
  - `logout() -> void`
    - Clear token using storage service
    - (depends on T023, T024)

- [ ] T026 [P] [AUTH] Create authentication context in `frontend/src/context/AuthContext.tsx`
  - Provide user (User | null), token (string | null), isLoading, error
  - Functions: signup, signin, logout
  - Load token from storage on app initialization
  - Check token validity on mount
  - (depends on T022, T024, T025)

- [ ] T027 [AUTH] Create token provider wrapper in `frontend/src/components/TokenProvider.tsx`
  - Wrap app with AuthContext.Provider
  - Initialize auth state from storage on mount
  - Used in root layout
  - (depends on T026)

- [ ] T028 [P] [AUTH] Create protected route wrapper in `frontend/src/components/ProtectedRoute.tsx`
  - Check if user is authenticated (token present)
  - Redirect to /signin if not authenticated
  - Render children if authenticated
  - Show loading spinner while checking auth status
  - (depends on T026)

**Checkpoint**: Frontend infrastructure ready - API client, storage, auth service, context, components ready

---

## Phase 5: Frontend Auth Pages (User Story 1 & 2)

**Purpose**: Implement signup and login UI pages

### Tests for User Stories 1 & 2

> **NOTE: Write these tests FIRST (RTL), ensure they FAIL before implementation**

- [ ] T029 [P] [US1] Component test for signup form in `frontend/tests/components/SignupForm.test.tsx`
  - Test form renders with email and password fields
  - Test email validation error display
  - Test password validation error display
  - Test successful form submission calls signup service
  - Test error message display on signup failure

- [ ] T030 [P] [US1] Component test for signin form in `frontend/tests/components/SigninForm.test.tsx`
  - Test form renders with email and password fields
  - Test successful form submission calls signin service
  - Test error message display on login failure
  - Test generic error message (no email enumeration)

- [ ] T031 [P] [US1] Integration test for signup flow in `frontend/tests/integration/test_auth_signup.test.tsx`
  - Test complete signup: fill form → submit → success redirect to signin
  - Test duplicate email error
  - Test validation errors (invalid email, weak password)
  - Test token stored after signup

- [ ] T032 [P] [US1] Integration test for signin flow in `frontend/tests/integration/test_auth_signin.test.tsx`
  - Test complete login: fill form → submit → token saved → redirect to tasks
  - Test invalid credentials error
  - Test JWT token saved in storage
  - Test Authorization header includes token on next API call

### Implementation for User Stories 1 & 2

- [ ] T033 [US1] Create signup form component in `frontend/src/components/AuthForm.tsx`
  - Reusable form for signup and signin
  - Input fields: email (type="email"), password (type="password")
  - Submit button with loading state
  - Display field-level errors below inputs
  - Client-side validation: email format, password length
  - Uses Tailwind CSS for styling
  - (depends on T022, T029)

- [ ] T034 [US1] Create signup page in `frontend/src/app/(auth)/signup/page.tsx`
  - Route: /signup
  - Display signup form using AuthForm component
  - On form submit: call signup service
  - On success: redirect to /signin with success message
  - On error: display error message
  - Link to signin page ("Already have an account?")
  - (depends on T025, T033, T031)

- [ ] T035 [US2] Create signin page in `frontend/src/app/(auth)/signin/page.tsx`
  - Route: /signin
  - Display signin form using AuthForm component
  - On form submit: call signin service
  - On success: redirect to /tasks page
  - On error: display generic error message
  - Link to signup page ("Don't have an account?")
  - (depends on T025, T033, T032)

- [ ] T036 [US1] Add email validation to signup form in `frontend/src/components/AuthForm.tsx`
  - Validate email format (RFC 5322)
  - Display error: "Invalid email format"
  - Display error: "Email is required"
  - Real-time validation on blur/change
  - (depends on T033)

- [ ] T037 [US1] Add password validation to signup form in `frontend/src/components/AuthForm.tsx`
  - Validate password length (8+ characters)
  - Display error: "Password must be at least 8 characters"
  - Display error: "Password is required"
  - Show password strength indicator (optional enhancement)
  - (depends on T033)

- [ ] T038 [US1] Add error handling to signup in `frontend/src/app/(auth)/signup/page.tsx`
  - Handle duplicate email error (409) → display "Email already registered"
  - Handle validation errors (400) → display specific field error
  - Handle network errors → display "Unable to connect"
  - (depends on T034)

- [ ] T039 [US2] Add error handling to signin in `frontend/src/app/(auth)/signin/page.tsx`
  - Handle auth errors (401) → display "Invalid email or password"
  - Handle validation errors (400) → display specific field error
  - Handle network errors → display "Unable to connect"
  - (depends on T035)

- [ ] T040 [US1,US2] Make auth forms responsive in `frontend/src/components/AuthForm.tsx`
  - Mobile: full width, padding
  - Tablet: centered, max-width 500px
  - Desktop: centered, max-width 500px
  - Test on 320px, 768px, 1920px viewports
  - (depends on T033)

- [ ] T041 [US1,US2] Add loading state to auth forms in `frontend/src/components/AuthForm.tsx`
  - Show spinner during form submission
  - Disable submit button while loading
  - Display "Submitting..." or similar text
  - (depends on T033)

**Checkpoint**: Signup and login pages working - users can register and login from frontend, tokens stored and used

---

## Phase 6: Backend Protected Routes (User Story 3)

**Purpose**: Implement JWT verification middleware and protect task endpoints

### Tests for User Story 3

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T042 [P] [US3] Contract test for protected GET /api/tasks in `backend/tests/contract/test_tasks_list.py`
  - Test with valid token → 200, list of user's tasks
  - Test without token → 401 error
  - Test with invalid token → 401 error
  - Test with expired token → 401 error

- [ ] T043 [P] [US3] Contract test for protected POST /api/tasks in `backend/tests/contract/test_tasks_create.py`
  - Test with valid token → 201, created task with user_id
  - Test without token → 401 error
  - Test with invalid token → 401 error

- [ ] T044 [P] [US3] Contract test for protected GET /api/tasks/{id} in `backend/tests/contract/test_tasks_get.py`
  - Test with valid token, own task → 200, task
  - Test with valid token, other user's task → 403 error
  - Test without token → 401 error

- [ ] T045 [P] [US3] Contract test for protected PATCH /api/tasks/{id} in `backend/tests/contract/test_tasks_update.py`
  - Test with valid token, own task → 200, updated task
  - Test with valid token, other user's task → 403 error
  - Test without token → 401 error

- [ ] T046 [P] [US3] Contract test for protected DELETE /api/tasks/{id} in `backend/tests/contract/test_tasks_delete.py`
  - Test with valid token, own task → 204 (no content)
  - Test with valid token, other user's task → 403 error
  - Test without token → 401 error

- [ ] T047 [P] [US3] Integration test for JWT verification in `backend/tests/integration/test_jwt_verification.py`
  - Test token verification middleware on protected endpoints
  - Test invalid token rejection
  - Test expired token rejection
  - Test signature verification with different secret
  - (depends on T001, T002, T003)

- [ ] T048 [P] [US3] Integration test for user data isolation in `backend/tests/integration/test_data_isolation.py`
  - Test user A creates task → user B cannot access (403)
  - Test user A cannot see user B's tasks in list
  - Test user A cannot update user B's task
  - Test user A cannot delete user B's task
  - (depends on T001, T002, T003)

### Implementation for User Story 3

- [ ] T049 [US3] Apply JWT middleware to task routes in `backend/src/api/tasks.py`
  - GET /api/tasks: add verify_jwt_token dependency
    - Query tasks WHERE user_id = current_user_id
    - Return 200 with user-specific tasks
  - POST /api/tasks: add verify_jwt_token dependency
    - Create task with user_id = current_user_id
    - Return 201 with created task
  - GET /api/tasks/{id}: add verify_jwt_token dependency
    - Query task WHERE id = id AND user_id = current_user_id
    - Return 200 if found, 404 if not found or owned by different user
    - Return 403 if task exists but owned by different user
  - PATCH /api/tasks/{id}: add verify_jwt_token dependency
    - Verify task.user_id == current_user_id (return 403 if not)
    - Update task, return 200 with updated task
  - DELETE /api/tasks/{id}: add verify_jwt_token dependency
    - Verify task.user_id == current_user_id (return 403 if not)
    - Delete task, return 204
  - (depends on T009, T042, T043, T044, T045, T046, T047, T048)

- [ ] T050 [US3] Add user_id to Task model in `backend/src/models/task.py`
  - Add user_id: UUID field
  - Add relationship to User model
  - Update response model to include user_id
  - (depends on T004)

- [ ] T051 [US3] Verify ownership before update/delete in `backend/src/services/task_service.py`
  - Add `verify_task_ownership(task_id: str, user_id: str, session: Session) -> Task`
    - Query task by id
    - Return None if not found
    - Raise HTTPException(403) if user_id mismatch
    - Return task if owned by user
  - (depends on T049)

- [ ] T052 [US3] Add 401/403 error handling to task routes in `backend/src/api/tasks.py`
  - Handle 401 Unauthorized (from middleware)
  - Handle 403 Forbidden (from ownership verification)
  - Return consistent error response format
  - Log all security violations
  - (depends on T049, T051)

**Checkpoint**: Task routes protected - JWT required, user data isolated, ownership enforced

---

## Phase 7: Frontend API Integration (User Story 4)

**Purpose**: Integrate frontend with JWT-protected backend, automatic token inclusion

### Tests for User Story 4

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T053 [P] [US4] Integration test for JWT token in API requests in `frontend/tests/integration/test_api_jwt_inclusion.test.tsx`
  - Test GET /api/tasks includes Authorization header
  - Test POST /api/tasks includes Authorization header
  - Test PATCH /api/tasks/{id} includes Authorization header
  - Test DELETE /api/tasks/{id} includes Authorization header
  - Verify token format: "Bearer <token>"

- [ ] T054 [P] [US4] Integration test for API error handling in `frontend/tests/integration/test_api_errors.test.tsx`
  - Test 401 error redirects to /signin
  - Test 403 error shows error message
  - Test 404 error shows error message
  - Test 500 error shows error message

- [ ] T055 [P] [US4] End-to-end test for authenticated API flow in `frontend/tests/e2e/test_auth_api_flow.test.tsx`
  - Test complete flow: signup → login → create task → fetch task → delete task
  - Test token persists across page refresh
  - Test logout clears token and redirects

### Implementation for User Story 4

- [ ] T056 [US4] Implement task creation in frontend in `frontend/src/services/task-service.ts`
  - `createTask(title: string, description?: string) -> Promise<Task>`
    - POST /api/tasks with title, description
    - JWT automatically included via interceptor
    - Return created task or throw error
  - `listTasks() -> Promise<Task[]>`
    - GET /api/tasks
    - JWT automatically included via interceptor
    - Return user-specific tasks
  - `updateTask(id: string, updates: Partial<Task>) -> Promise<Task>`
    - PATCH /api/tasks/{id}
    - JWT automatically included via interceptor
    - Return updated task
  - `deleteTask(id: string) -> Promise<void>`
    - DELETE /api/tasks/{id}
    - JWT automatically included via interceptor
  - (depends on T023, T053)

- [ ] T057 [US4] Create tasks page component in `frontend/src/app/tasks/page.tsx`
  - Route: /tasks (protected - redirect to /signin if no token)
  - Display list of user's tasks
  - Load tasks on page load using task-service
  - Show loading spinner while fetching
  - Handle errors gracefully
  - (depends on T028, T056, T053, T054)

- [ ] T058 [US4] Add logout functionality in `frontend/src/components/Navbar.tsx`
  - Display current user email
  - Show logout button
  - On logout: call logout service, clear token, redirect to /signin
  - (depends on T024, T025)

- [ ] T059 [US4] Add error handling to task operations in `frontend/src/services/task-service.ts`
  - Handle 401 (redirect to /signin)
  - Handle 403 (show "Permission denied" error)
  - Handle 404 (show "Task not found" error)
  - Handle network errors (show "Unable to connect" error)
  - (depends on T056)

- [ ] T060 [US4] Verify automatic JWT inclusion in API requests in `frontend/src/services/api-client.ts`
  - Log requests with Authorization header (without logging token value)
  - Verify header format: "Bearer <token>"
  - Test on actual API calls
  - (depends on T023)

**Checkpoint**: Frontend fully integrated with backend - JWT automatically included, user data displayed correctly

---

## Phase 8: End-to-End Testing (All User Stories)

**Purpose**: Comprehensive testing of complete authentication flow

- [ ] T061 [E2E] Complete signup-to-task flow in `backend/tests/e2e/test_complete_flow.py`
  - Signup new user
  - Verify user in database with hashed password
  - Login with credentials
  - Verify JWT token issued and valid
  - Create task with JWT token
  - Verify task owned by user
  - List tasks with JWT token
  - Verify only user's tasks returned
  - Update task
  - Verify task updated
  - Delete task
  - Verify task deleted
  - (depends on T015, T016, T049)

- [ ] T062 [E2E] Cross-user data isolation in `backend/tests/e2e/test_isolation.py`
  - Create user A
  - Create user B
  - User A creates task
  - User B attempts to access user A's task → 403
  - User B attempts to update user A's task → 403
  - User B attempts to delete user A's task → 403
  - (depends on T049)

- [ ] T063 [E2E] Token expiry enforcement in `backend/tests/e2e/test_token_expiry.py`
  - Create and login user
  - Create task (works with fresh token)
  - Simulate token expiration (modify token or set exp in past)
  - Attempt to use expired token → 401
  - (depends on T049, T007)

- [ ] T064 [E2E] Invalid token handling in `backend/tests/e2e/test_invalid_tokens.py`
  - Test with malformed token → 401
  - Test with modified token → 401
  - Test with token from different secret → 401
  - Test with completely random string in header → 401
  - (depends on T009, T049)

- [ ] T065 [E2E] Frontend-backend integration test in `frontend/tests/e2e/test_complete_user_flow.test.tsx`
  - Signup via UI
  - Login via UI
  - Verify redirected to tasks page
  - Verify token saved and included in API requests
  - Create task via UI
  - Verify task displayed
  - Logout
  - Verify redirected to signin and token cleared
  - (depends on T034, T035, T056, T057, T058)

---

## Phase 9: Security Review & Documentation

**Purpose**: Verify security, document implementation, prepare for deployment

- [ ] T066 [SECURITY] Security review of password handling
  - Verify all passwords are bcrypt hashed (no plaintext in logs/database)
  - Verify bcrypt rounds >= 10
  - Verify passwords never logged
  - Verify password fields excluded from API responses
  - (depends on T008, T010)

- [ ] T067 [SECURITY] Security review of JWT handling
  - Verify BETTER_AUTH_SECRET is never logged or exposed
  - Verify JWT token never logged (sanitize error messages)
  - Verify token only in Authorization header, not in URL/query params
  - Verify token signature uses HMAC-SHA256
  - Verify expiration enforced on all protected routes
  - (depends on T007, T009, T049)

- [ ] T068 [SECURITY] Security review of error messages
  - Verify no email enumeration (login returns generic "Invalid email or password")
  - Verify no system details in error messages
  - Verify no token/secret leakage in error responses
  - (depends on T016, T019)

- [ ] T069 [DOCS] Create setup documentation in `SETUP.md`
  - Backend setup: Python 3.11+, FastAPI, SQLModel, dependencies
  - Frontend setup: Node.js 18+, Next.js, TypeScript, dependencies
  - Database setup: Neon Serverless PostgreSQL connection
  - Environment variables: BETTER_AUTH_SECRET, DATABASE_URL, etc.
  - Running locally: backend server, frontend dev server, database
  - Running tests: backend tests, frontend tests
  - Deployment: Docker, environment variables, database migrations

- [ ] T070 [DOCS] Create `.env.example` file with all required variables
  - BETTER_AUTH_SECRET (description: JWT signing secret)
  - DATABASE_URL (description: Neon PostgreSQL connection string)
  - JWT_EXPIRATION (description: Token expiration in seconds, default 604800)
  - FRONTEND_URL (description: Frontend origin for CORS)
  - BACKEND_URL (description: Backend origin for frontend API calls)

- [ ] T071 [DOCS] Create API documentation in `API.md`
  - Authentication endpoints: /api/auth/signup, /api/auth/signin
  - Protected endpoints: /api/tasks GET/POST/PATCH/DELETE/{id}
  - Request/response examples
  - Error responses with status codes
  - Authorization header format
  - Token format and payload

---

## Phase 10: Performance & Optimization

**Purpose**: Verify performance goals and optimize if needed

- [ ] T072 [PERF] Benchmark JWT verification performance in `backend/tests/performance/test_jwt_perf.py`
  - Measure average JWT verification time
  - Target: < 10ms per verification
  - Run on 1000+ tokens
  - Document results
  - (depends on T007)

- [ ] T073 [PERF] Benchmark password hashing performance in `backend/tests/performance/test_password_perf.py`
  - Measure average bcrypt hash time
  - Measure average bcrypt verify time
  - Target: < 500ms for signup/login endpoints
  - Run on 100+ password hashes
  - Document results
  - (depends on T008)

- [ ] T074 [PERF] Optimize database queries for task routes in `backend/src/services/task_service.py`
  - Verify indexes on user_id exist
  - Add indexes if missing
  - Test query performance: < 100ms per query
  - (depends on T001, T002)

- [ ] T075 [PERF] Optimize frontend API client performance in `frontend/src/services/api-client.ts`
  - Implement request caching for GET /api/tasks
  - Implement request deduplication
  - Measure API response times
  - Document optimization strategies
  - (depends on T023)

---

## Summary

**Total Tasks**: 75+ tasks across 10 phases

**Critical Path** (must complete before testing):
1. Phase 1: Database setup (T001-T003)
2. Phase 2: Backend infrastructure (T004-T021)
3. Phase 4: Frontend infrastructure (T022-T028)
4. Phase 3: Backend auth endpoints (T015-T021)
5. Phase 5: Frontend auth pages (T034-T041)
6. Phase 6: Protected routes (T049-T052)
7. Phase 7: Frontend integration (T056-T060)

**Parallel Opportunities**:
- Phase 1 can start immediately
- Phases 2 & 4 can run in parallel (separate codebases)
- Phases 3 & 5 can run in parallel (separate codebases)
- Phase 6 & 7 depend on earlier phases
- Phase 8+ can run once core implementation complete

**Estimated Task Distribution**:
- 🗄️ Database: 3 tasks (T001-T003)
- 🔧 Backend: ~25 tasks (T004-T052)
- 🎨 Frontend: ~20 tasks (T022-T060)
- 🧪 Testing: ~10 tasks (T061-T065)
- 🔐 Security: ~3 tasks (T066-T068)
- 📖 Documentation: ~3 tasks (T069-T071)
- ⚡ Performance: ~4 tasks (T072-T075)

---

## Success Criteria (from specification)

✅ SC-001: Users can complete signup in under 2 minutes
✅ SC-002: Users can complete login in under 30 seconds
✅ SC-003: JWT token valid for 7 days
✅ SC-004: All API endpoints reject unauthorized requests with 401
✅ SC-005: No cross-user data access; 403 on violations
✅ SC-006: JWT verification completes in under 10ms
✅ SC-007: Zero authentication security vulnerabilities
✅ SC-008: Frontend includes JWT in 100% of authenticated requests
✅ SC-009: Zero plaintext passwords in production
✅ SC-010: Login returns 200 for correct creds, 401 for incorrect

---

**Next Steps**:
1. Select agent for Phase 1-2 (database + backend infrastructure)
2. Execute tasks in priority order
3. Run tests after each phase checkpoint
4. Proceed to next phase once checkpoint passes
