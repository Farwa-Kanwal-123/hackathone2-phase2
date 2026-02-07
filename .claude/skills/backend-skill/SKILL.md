---
name: backend-skill
description: Build backend APIs, generate routes, handle requests/responses, and connect to databases.
---

# Backend Development Skill

## Instructions

1. **Route Generation**
   - Define clear and RESTful routes.
   - Use verbs correctly (GET, POST, PUT, DELETE).
   - Group related routes (e.g., `/users`, `/products`).
   - Keep controllers separate for clean structure.

2. **Handling Requests & Responses**
   - Parse JSON bodies.
   - Validate incoming data.
   - Use proper HTTP status codes (200, 201, 400, 404, 500).
   - Always return structured JSON responses.
   - Implement error handling using middleware.

3. **Database Connection**
   - Use an ORM/Query builder (Prisma, Drizzle, Mongoose).
   - Load DB connection inside a single file.
   - Use environment variables for DB credentials.
   - Handle failed connections with graceful error messages.
   - Keep models/schema organized by module.

4. **Controllers**
   - Controller = business logic layer.
   - Should not contain DB connection logic.
   - Should only handle:
     - input validation  
     - call DB service  
     - return JSON response

5. **Middlewares**
   - Logging requests
   - Validating tokens
   - Handling errors
   - Rate limiting

---

## Best Practices
- Use proper folder structure (`routes`, `controllers`, `services`, `middleware`).
- Always validate request body.
- Keep code modular and reusable.
- Avoid logic inside route files—use controllers.
- Use async/await everywhere.
- Handle errors gracefully with try/catch.
- Use environment variables with `.env`.
- Apply versioning: `/api/v1/route`.

---

## Example Route (Express + TypeScript)
```ts
import { Router } from "express";
import { getUsers, createUser } from "../controllers/user.controller";

const router = Router();

router.get("/users", getUsers);
router.post("/users", createUser);

export default router;
