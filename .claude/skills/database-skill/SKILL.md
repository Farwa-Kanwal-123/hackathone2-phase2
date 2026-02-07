---
name: database-skill
description: Master database table creation, migrations, and schema design for scalable applications.
---

# Database Skill

## Instructions

1. **Table Creation**
   - Define clear table names using singular nouns.
   - Create primary keys (UUID or auto-increment).
   - Add foreign keys to define relationships.
   - Use proper data types (INT, VARCHAR, TEXT, JSON, BOOLEAN, TIMESTAMP).

2. **Migrations**
   - Use a migration tool (Prisma, Drizzle, Knex, TypeORM).
   - Create migration files for every schema change.
   - Never edit tables directly in the database.
   - Keep migrations versioned and reversible.

3. **Schema Design**
   - Normalize tables (1NF → 3NF).
   - Clearly define relations:
     - One-to-One
     - One-to-Many
     - Many-to-Many
   - Add indexes for frequently queried fields.
   - Avoid duplicate or redundant fields.
   - Use constraints:
     - UNIQUE
     - NOT NULL
     - CHECK
     - DEFAULT

4. **Relationships**
   - Use foreign keys to maintain integrity.
   - Use cascading rules when needed:
     - `ON DELETE CASCADE`
     - `ON UPDATE CASCADE`
   - Build junction tables for many-to-many relationships.

---

## Best Practices
- Keep table names consistent (snake_case or camelCase—choose one).
- Always create migrations for changes.
- Index important columns (email, username).
- Use ENUMs carefully — prefer lookup tables for scalability.
- Avoid large VARCHAR types (over 255) unless necessary.
- Validate data at both API and DB levels.
- Document schema decisions.
- Use timestamps (`created_at`, `updated_at`).

---

## Example Structure (User / Posts Schema)
```sql
-- Users Table
CREATE TABLE users (
  id UUID PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(200) UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Posts Table
CREATE TABLE posts (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  title VARCHAR(150) NOT NULL,
  content TEXT,
  created_at TIMESTAMP DEFAULT NOW()
);
