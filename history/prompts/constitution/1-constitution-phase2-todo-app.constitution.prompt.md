---
id: 1
title: Constitution Phase II Todo App
stage: constitution
date: 2026-01-12
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: master
user: user
command: /sp.constitution
labels: ["authentication", "api-design", "security", "frontend", "backend", "database"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - null
---

## Prompt

/sp.constitution
Project: Todo Full-Stack Web Application with JWT Authentication

Core principles:
- Accuracy: All API endpoints must behave exactly as specified
- Security: User authentication & data isolation must be enforced
- Clarity: Frontend UI must be intuitive and responsive
- Reproducibility: Setup and deployment instructions should allow exact replication
- Modularity: Components, API routes, and auth must be cleanly separated

Key standards:
- RESTful API design for all endpoints
- JWT-based authentication for all user operations
- Frontend built using Next.js App Router with responsive design
- Backend built using FastAPI with SQLModel ORM
- Database: Neon Serverless PostgreSQL for persistent storage
- Authentication: Better Auth for signup/signin with JWT plugin enabled
- Each user can only access their own tasks

Constraints:
- Frontend must attach JWT token to every API request
- Backend must verify JWT on all endpoints
- Shared secret configured via environment variable BETTER_AUTH_SECRET
- Endpoints required: GET, POST, PUT, DELETE, PATCH for tasks
- All CRUD operations must pass validation & error handling
- Task ownership must be enforced on every operation

Success criteria:
- Users can signup/login successfully
- JWT tokens are correctly issued and verified
- API endpoints functional, secure, and user-specific
- Frontend fully integrated with backend via JWT-authenticated API
- Responsive and functional UI across devices
- Full project can be deployed and tested without manual coding

## Response snapshot

Created comprehensive constitution for Todo Full-Stack Web Application with 5 core principles (Accuracy, Security, Clarity, Reproducibility, Modularity), detailed technical standards for REST API design, authentication/security, frontend (Next.js), backend (FastAPI), and database (Neon PostgreSQL). Included complete endpoint specifications, security constraints, development workflow, and governance procedures. Constitution version 1.0.0 ratified 2026-01-12.

## Outcome

- ✅ Impact: Establishes single source of truth for all development decisions across frontend, backend, and database layers
- 🧪 Tests: Constitution principles are testable - each endpoint behavior, security rule, and UI responsiveness can be verified
- 📁 Files: .specify/memory/constitution.md
- 🔁 Next prompts: /sp.specify (create feature specifications), /sp.plan (architecture planning), /sp.tasks (task breakdown)
- 🧠 Reflection: Constitution provides clear guardrails for agent-driven development; all principles are enforceable and measurable

## Evaluation notes (flywheel)

- Failure modes observed: None - constitution created from scratch
- Graders run and results (PASS/FAIL): PASS - all placeholders filled, no ambiguity, principles are declarative and testable
- Prompt variant (if applicable): null
- Next experiment: Use constitution as reference during /sp.specify to ensure specifications align with core principles
