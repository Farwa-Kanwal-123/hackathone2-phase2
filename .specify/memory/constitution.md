# Todo Full-Stack Web Application Constitution

## Core Principles

### I. Accuracy
All API endpoints MUST behave exactly as specified. Every endpoint response, error code, and validation rule must match the specification precisely. This principle ensures predictable, trustworthy behavior across the entire system.

**Enforcement**: All endpoints require explicit specification (inputs, outputs, error codes). Tests MUST verify exact behavior before implementation is considered complete.

### II. Security
User authentication and data isolation MUST be enforced on every operation. JWT tokens verify user identity; users can only access their own tasks. No exceptions or backdoors allowed.

**Enforcement**: Every endpoint MUST validate JWT token presence and correctness. Backend MUST verify user ID from token matches the resource owner. Task queries MUST filter by authenticated user ID.

### III. Clarity
Frontend UI MUST be intuitive and responsive. Users should understand the interface without documentation. All visual feedback (success/error states, loading indicators) MUST be present.

**Enforcement**: UI components are tested on mobile, tablet, and desktop. Error messages are clear and actionable. Form validation feedback is immediate.

### IV. Reproducibility
Setup and deployment instructions MUST allow exact replication in any environment. All configuration is environment-variable-driven; no hardcoded values. Every step is documented and testable.

**Enforcement**: README includes complete setup steps. `.env.example` documents all required variables. Docker/deployment commands are provided and tested.

### V. Modularity
Components, API routes, and authentication MUST be cleanly separated. Each module has a single responsibility; changes to one module should not require changes to others.

**Enforcement**: Frontend components are isolated and reusable. Backend routes are organized by resource. Authentication is middleware-based, not embedded in route handlers.

## Technical Standards

### REST API Design
- All endpoints follow RESTful conventions: GET (read), POST (create), PUT/PATCH (update), DELETE (remove)
- Responses use consistent JSON structure with metadata (status, error, timestamp)
- HTTP status codes: 200 (success), 201 (created), 400 (validation), 401 (auth), 403 (forbidden), 404 (not found), 500 (server error)
- All endpoints return paginated responses where applicable (default limit: 50, max: 100)

### Authentication & Security
- Better Auth provides signup/signin with JWT plugin enabled
- Shared secret: `BETTER_AUTH_SECRET` configured via environment variable
- JWT tokens MUST be attached to every API request in `Authorization: Bearer <token>` header
- Backend MUST verify JWT signature on all protected endpoints
- Token payload includes: `userId`, `email`, `iat` (issued at), `exp` (expiration)
- User ID from decoded token MUST match resource owner for all operations
- Passwords MUST be hashed with bcrypt (minimum 10 rounds) before storage

### Frontend (Next.js App Router)
- All pages use Next.js App Router (not Pages Router)
- Client components use React hooks for state management (useState, useContext)
- Server components for data fetching and layout
- Responsive design using Tailwind CSS (mobile-first approach)
- API calls include JWT token in Authorization header
- Error states are captured and displayed to user
- Loading states show spinners/skeletons during async operations

### Backend (FastAPI)
- Async route handlers using `async def`
- Pydantic models for request/response validation
- SQLModel for ORM with async operations
- Middleware for JWT verification and user context injection
- Structured logging with timestamps and request IDs
- Global exception handler for consistent error responses
- CORS configured for frontend domain

### Database (Neon PostgreSQL + SQLModel)
- SQLModel combines SQLAlchemy and Pydantic
- User table: `id`, `email`, `password_hash`, `created_at`, `updated_at`
- Task table: `id`, `user_id`, `title`, `description`, `completed`, `created_at`, `updated_at`
- Foreign key constraint: `task.user_id` → `user.id` with CASCADE delete
- Indexes on: `user.email` (unique), `task.user_id`, `task.created_at`
- All timestamps use UTC timezone

### Endpoints (All require valid JWT token except signup/signin)
- `POST /api/auth/signup` - Create new user (input: email, password)
- `POST /api/auth/signin` - Login user, return JWT token (input: email, password)
- `GET /api/tasks` - List all tasks for authenticated user
- `POST /api/tasks` - Create new task (input: title, description optional)
- `GET /api/tasks/{id}` - Get single task (verify ownership)
- `PATCH /api/tasks/{id}` - Update task (input: title, description, completed)
- `DELETE /api/tasks/{id}` - Delete task (verify ownership)

## Constraints

### Mandatory Constraints
1. Frontend MUST attach JWT token to every API request header
2. Backend MUST verify JWT on all protected endpoints (401 if missing/invalid)
3. Each user can ONLY access tasks they created (403 if accessing other user's task)
4. All CRUD operations MUST pass validation before database write
5. Task ownership enforcement is non-negotiable - no data leakage permitted

### Technology Constraints
- Frontend: Next.js 16+, Tailwind CSS, TypeScript recommended
- Backend: Python 3.11+, FastAPI 0.100+, SQLModel 0.0.14+
- Database: PostgreSQL 15+, Neon Serverless
- Authentication: Better Auth with JWT plugin

### Configuration Constraints
- All secrets via environment variables (`.env` file)
- No hardcoded API keys, database URLs, or secrets
- `.env.example` documents all required variables
- Environment variables are validated on startup

## Development Workflow

### Spec-Driven Development (SDD)
1. Every feature starts with a specification (inputs, outputs, success criteria, edge cases)
2. Specification is approved before any implementation
3. Tests are written against the specification
4. Implementation follows tests (Red-Green-Refactor)

### Code Review & Quality Gates
- All code changes require agent review before merge
- Tests MUST pass: unit tests, integration tests, type checking
- API endpoints tested with actual HTTP requests (not mocks where possible)
- Frontend components tested for responsiveness across breakpoints
- Zero hardcoded values or environment-specific code in source

### Testing Strategy
- Unit tests for individual functions/components
- Integration tests for API endpoints with real database
- End-to-end tests for critical user flows (signup → create task → view → delete)
- Frontend: Responsive design verified at 320px, 768px, 1920px viewports
- Backward compatibility: API versioning if breaking changes are needed

## Governance

### Constitution Enforcement
This constitution is the source of truth for all development decisions. Violations must be documented and approved by the team before proceeding. No workarounds or technical debt exceptions without explicit justification.

### Amendment Process
1. Proposed changes must include rationale and impact analysis
2. Changes MUST be version-bumped using semantic versioning
3. MAJOR: Backward-incompatible principle removals/redefinitions
4. MINOR: New principles or materially expanded guidance
5. PATCH: Clarifications, wording, or non-semantic refinements
6. All amendments documented with date and reasoning

### Compliance Review
- Every spec, plan, and task MUST reference relevant constitution principles
- PRs MUST include verification of principle compliance
- Architecture decisions MUST be documented in ADRs and referenced to principles
- Monthly review of constitution adherence and suggested amendments

**Version**: 1.0.0 | **Ratified**: 2026-01-12 | **Last Amended**: 2026-01-12
