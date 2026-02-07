# Tasks: Next.js Frontend Implementation

**Feature**: 002-nextjs-ui
**Status**: Pending

## Phase 1: Setup (Project Initialization)

- [ ] T001 Initialize Next.js 15+ App Router project in `frontend/` directory with TypeScript and Tailwind CSS
- [ ] T002 Configure base API client (Next.js server actions or Axios) with environment variables in `frontend/src/lib/api.ts`
- [ ] T003 Set up global layout and font configuration in `frontend/src/app/layout.tsx`
- [ ] T004 Install UI component libraries (Lucide React for icons) and utility libraries (clsx, tailwind-merge)

## Phase 2: Foundational (Blocking Prerequisites)

- [ ] T005 [P] Create reusable UI components (Button, Input, Card, Label) in `frontend/src/components/ui/`
- [ ] T006 Implement AuthProvider context for managing user session state in `frontend/src/context/auth-context.tsx`
- [ ] T007 Create ProtectedRoute wrapper or middleware to secure dashboard routes in `frontend/src/middleware.ts`

## Phase 3: User Story 1 - Authentication (Priority: P0)

**Goal**: Users can sign up and sign in to access their task dashboard.

- [ ] T008 [US1] Create Sign Up form component with validation in `frontend/src/components/auth/signup-form.tsx`
- [ ] T009 [US1] Create Sign In form component with validation in `frontend/src/components/auth/signin-form.tsx`
- [ ] T010 [US1] Create Auth page layouts and routes in `frontend/src/app/(auth)/login/page.tsx` and `frontend/src/app/(auth)/register/page.tsx`
- [ ] T011 [US1] Integrate Auth API endpoints (login/register) and handle JWT token storage

## Phase 4: User Story 2 & 3 - View and Create Tasks (Priority: P1)

**Goal**: Users can see their personal tasks and add new ones.

- [ ] T012 [US2] Create TaskList component to render grid/list of tasks in `frontend/src/components/tasks/task-list.tsx`
- [ ] T013 [US2] Create Dashboard page utilizing TaskList in `frontend/src/app/dashboard/page.tsx`
- [ ] T014 [P] [US3] Create CreateTaskDialog/Form component in `frontend/src/components/tasks/create-task-form.tsx`
- [ ] T015 [US2] Integrate GET /tasks API to fetch user tasks in `frontend/src/lib/features/tasks.ts`
- [ ] T016 [US3] Integrate POST /tasks API to submit new tasks and refresh list

## Phase 5: User Story 4 & 5 - Update and Delete Tasks (Priority: P2)

**Goal**: Users can manage the lifecycle of their tasks (edit, complete, delete).

- [ ] T017 [P] [US4] Add "Edit" and "Toggle Complete" actions to TaskItem component in `frontend/src/components/tasks/task-item.tsx`
- [ ] T018 [US4] Integrate PATCH/PUT /tasks API for updates and completion status
- [ ] T019 [US5] Add Delete confirmation dialog and action in `frontend/src/components/tasks/delete-task-dialog.tsx`
- [ ] T020 [US5] Integrate DELETE /tasks API and implement optimistic UI updates

## Phase 6: Polish & Cross-Cutting Concerns

- [ ] T021 Implement loading skeletons for dashboard and task list in `frontend/src/components/ui/skeletons.tsx`
- [ ] T022 Add toast notifications for success/error feedback
- [ ] T023 Ensure responsive design for mobile devices
- [ ] T024 Verify accessibility (ARIA labels, keyboard navigation)

## Dependencies

1.  **Setup** -> **Foundational**
2.  **Foundational** -> **US1 (Auth)**
3.  **US1 (Auth)** -> **US2 & US3 (View/Create)**
4.  **US2 & US3** -> **US4 & US5 (Manage)**

## Parallel Execution Examples

- **Phase 2**: UI Components (T005) can be built in parallel with AuthProvider (T006).
- **Phase 4**: CreateTaskForm (T014) can be built while TaskList (T012) is being implemented.
- **Phase 5**: Update logic (T018) and Delete logic (T020) are independent API integrations.
