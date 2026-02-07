---
name: auth-skill
description: TypeScript-based secure signup/signin with password hashing, JWT tokens, and best-practice authentication structure.
---

# Authentication Skill (TypeScript Version)

## Instructions

1. **Signup Flow**
   - Define strong TS types for `UserInput`.
   - Validate email/password using Zod or custom functions.
   - Hash password using bcryptjs.
   - Store user using typed models (Prisma / Mongoose / DB of your choice).

2. **Signin Flow**
   - Check if email exists in DB.
   - Compare password with hashed password.
   - If match → generate **typed JWT**.
   - Return token + user data safely.

3. **Password Hashing (TS)**
   - Use `bcryptjs` with promise-based API.
   - Use cost factor `10–12`.
   - Hash before saving user.
   - Never store password in interfaces or responses.

4. **JWT Tokens (TS)**
   - Create signed JWT with:
     - userId
     - email
     - roles (optional)
     - expiry
   - Use `jsonwebtoken`.
   - Always define a TS interface for `JwtPayload`.

5. **Better Auth Integration**
   - Add an auth middleware with proper `Request` augmentation.
   - Use `role-based` checks.
   - Add secure cookie support if needed.
   - Rate limit login (Brute Force Protection).
   - Add refresh token rotation.

---

## Best Practices
- Strict TypeScript mode ON (`"strict": true`).
- Keep secrets in `.env` with type safety.
- Add DTOs (Data Transfer Objects) or Zod schemas.
- Never return password field in responses.
- Use `try/catch` in handlers with proper error types.
- Add CORS + HTTPS in production.

---

## Example: Signup (TypeScript / Node.js / Express)

```ts
import { Request, Response } from "express";
import bcrypt from "bcryptjs";
import jwt from "jsonwebtoken";

interface SignupBody {
  email: string;
  password: string;
}

export const signup = async (req: Request<{}, {}, SignupBody>, res: Response) => {
  const { email, password } = req.body;

  const hashedPassword = await bcrypt.hash(password, 10);

  const user = await User.create({
    email,
    password: hashedPassword,
  });

  res.json({
    message: "User created",
    user: { id: user.id, email: user.email },
  });
};
