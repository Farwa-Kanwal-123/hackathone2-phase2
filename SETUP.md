# Setup Guide: Todo Full-Stack Web Application

Complete setup instructions for developing and deploying the Phase II Todo application with JWT authentication and Neon PostgreSQL.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Database Setup (Neon Serverless PostgreSQL)](#database-setup)
3. [Environment Configuration](#environment-configuration)
4. [Backend Setup](#backend-setup)
5. [Frontend Setup](#frontend-setup)
6. [Running Locally](#running-locally)
7. [Testing](#testing)
8. [Deployment](#deployment)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### System Requirements
- **OS**: macOS, Linux, or Windows (WSL2)
- **Node.js**: 18+ (for frontend)
- **Python**: 3.11+ (for backend)
- **Git**: Latest version
- **curl** or **Postman**: For API testing

### Accounts Required
- **Neon Account**: https://console.neon.tech (free tier available)
- **GitHub**: For version control (optional but recommended)

---

## Database Setup

### Step 1: Create Neon Database

1. **Sign up or log in to Neon Console**
   - Visit: https://console.neon.tech
   - Create free account or sign in with GitHub

2. **Create a New Project**
   - Click "New Project"
   - Enter project name: `todo-app-phase2`
   - Region: Select closest to you (e.g., US East)
   - Click "Create Project"

3. **Create a Database**
   - Once project loads, click "Databases" in sidebar
   - Default database `neondb` is created automatically
   - Create a new database for tasks:
     - Click "New database"
     - Name: `todo_db`
     - Click "Create"

4. **Get Connection String**
   - Click "Connection" button (top right)
   - Select: **Connection string** tab
   - Choose: **Psycopg** (for Python)
   - Copy the full connection string
   - Format: `postgresql://user:password@host/database?sslmode=require`

### Step 2: Verify Connection (Optional)

Test connection with psql (if installed):

```bash
psql "postgresql://user:password@host/todo_db?sslmode=require"
```

Or using Python:

```bash
python -c "
import psycopg2
conn = psycopg2.connect('postgresql://user:password@host/todo_db?sslmode=require')
print('Connection successful!')
conn.close()
"
```

---

## Environment Configuration

### Step 1: Create .env File

```bash
cd /path/to/phase-2
cp .env.example .env
```

### Step 2: Fill in Required Variables

Edit `.env` with your configuration:

```bash
# Database URL from Neon (copy from Step 1 above)
DATABASE_URL=postgresql://user:password@ep-xyz.us-east-1.neon.tech/todo_db?sslmode=require

# Generate strong secret (run these commands)
# On Linux/Mac:
# openssl rand -base64 32
# On Windows:
# python -c "import secrets; print(secrets.token_urlsafe(32))"
BETTER_AUTH_SECRET=your-32-character-random-secret-here

# JWT expiration (7 days in seconds)
JWT_EXPIRATION=604800

# Frontend and Backend URLs
FRONTEND_URL=http://localhost:3000
NEXT_PUBLIC_API_URL=http://localhost:8000/api
BACKEND_URL=http://localhost:8000

# Environment modes
NODE_ENV=development
ENVIRONMENT=development
LOG_LEVEL=DEBUG
```

### Step 3: Verify .env is in .gitignore

```bash
# Check if .env is already ignored
grep -q "^\.env$" .gitignore && echo ".env is ignored" || echo ".env NOT ignored - add it!"

# Add to .gitignore if needed
echo ".env" >> .gitignore
```

---

## Backend Setup

### Step 1: Create Backend Directory Structure

```bash
mkdir -p backend/src/{models,services,api,middleware,utils}
mkdir -p backend/tests/{unit,integration}
mkdir -p database/migrations
```

### Step 2: Install Python Dependencies

```bash
cd backend

# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install fastapi==0.104.1
pip install uvicorn==0.24.0
pip install sqlmodel==0.0.14
pip install sqlalchemy==2.0.23
pip install pydantic==2.5.0
pip install pydantic-settings==2.1.0
pip install python-jose[cryptography]==3.3.0
pip install passlib[bcrypt]==1.7.4
pip install email-validator==2.1.0
pip install python-dotenv==1.0.0
pip install psycopg2-binary==2.9.9
pip install pytest==7.4.3
pip install pytest-asyncio==0.21.1
pip install httpx==0.25.2

# Save dependencies
pip freeze > requirements.txt
```

### Step 3: Create Database Migrations

Create migration files:

**`database/migrations/001_create_users_table.sql`**:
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

**`database/migrations/002_create_tasks_table.sql`**:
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

### Step 4: Run Migrations on Neon

```bash
# Using psql (if installed)
psql $DATABASE_URL -f database/migrations/001_create_users_table.sql
psql $DATABASE_URL -f database/migrations/002_create_tasks_table.sql

# Or manually in Neon Console:
# 1. Go to Neon Console
# 2. Click "SQL Editor"
# 3. Paste SQL from migration files
# 4. Click "Execute"
```

### Step 5: Verify Backend Structure

Ensure backend is ready:

```bash
backend/
├── src/
│   ├── models/
│   │   ├── user.py
│   │   └── auth.py
│   ├── services/
│   │   └── auth_service.py
│   ├── api/
│   │   └── auth.py
│   ├── middleware/
│   │   └── auth.py
│   ├── utils/
│   │   ├── jwt.py
│   │   └── password.py
│   ├── config.py
│   └── main.py
├── tests/
│   ├── unit/
│   └── integration/
├── requirements.txt
└── venv/
```

---

## Frontend Setup

### Step 1: Create Frontend Directory

```bash
cd frontend

# Create Next.js app (if not already created)
npx create-next-app@latest . --typescript --app
```

### Step 2: Install Frontend Dependencies

```bash
cd frontend

# Core dependencies
npm install next@latest react@latest react-dom@latest

# UI and Styling
npm install tailwindcss postcss autoprefixer
npx tailwindcss init -p

# HTTP client
npm install axios

# State management (optional - can use Context)
npm install zustand

# Development dependencies
npm install --save-dev typescript @types/react @types/node

# Testing (optional)
npm install --save-dev vitest @testing-library/react @testing-library/jest-dom
```

### Step 3: Create Frontend Directory Structure

```bash
mkdir -p src/app/{auth,tasks}
mkdir -p src/components
mkdir -p src/services
mkdir -p src/types
mkdir -p src/context
mkdir -p src/hooks
mkdir -p tests
```

### Step 4: Update .env for Frontend

Create `frontend/.env.local`:

```
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

---

## Running Locally

### Terminal 1: Start Database

Database is already running on Neon Cloud - no action needed. Skip this step.

### Terminal 2: Start Backend

```bash
cd backend

# Activate virtual environment (if not already active)
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# Run backend server
python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`
API docs at: `http://localhost:8000/docs`

### Terminal 3: Start Frontend

```bash
cd frontend

# Run development server
npm run dev
```

Frontend will be available at: `http://localhost:3000`

### Verify Everything is Working

1. **Backend Health Check**
   ```bash
   curl http://localhost:8000/docs
   ```

2. **Frontend Page Load**
   ```bash
   curl http://localhost:3000
   ```

3. **Try Signup**
   - Go to http://localhost:3000/signup
   - Fill in email and password
   - Click signup

4. **Try Login**
   - Go to http://localhost:3000/signin
   - Use same credentials
   - Click login
   - Should see tasks page

---

## Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/unit/test_password_hashing.py

# Run with coverage
pytest --cov=src
```

### Frontend Tests

```bash
cd frontend

# Run tests
npm run test

# Run with coverage
npm run test:coverage

# Watch mode
npm run test:watch
```

---

## Deployment

### Vercel (Recommended for Frontend)

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
cd frontend
vercel

# Follow prompts to connect Git repository
```

### Railway or Render (for Backend)

1. Push code to GitHub
2. Connect repository to Railway or Render
3. Set environment variables in deployment platform
4. Deploy

Example environment variables for deployment:
```
DATABASE_URL=postgresql://...
BETTER_AUTH_SECRET=...
JWT_EXPIRATION=604800
ENVIRONMENT=production
LOG_LEVEL=INFO
```

---

## Troubleshooting

### Connection Issues

**Error**: `could not connect to server`
- **Cause**: DATABASE_URL incorrect or Neon is down
- **Solution**:
  - Verify DATABASE_URL in .env
  - Check Neon Console status at https://status.neon.tech
  - Try connecting with psql directly

**Error**: `BETTER_AUTH_SECRET not set`
- **Cause**: Environment variable missing
- **Solution**:
  - Ensure BETTER_AUTH_SECRET is in .env
  - Restart backend server
  - Check .env file formatting

### Port Already in Use

**Error**: `Address already in use`
- **Cause**: Another process using port 8000 or 3000
- **Solution**:
  ```bash
  # Kill process on port 8000 (Linux/Mac)
  lsof -ti:8000 | xargs kill -9

  # Kill process on port 3000 (Linux/Mac)
  lsof -ti:3000 | xargs kill -9

  # Windows:
  netstat -ano | findstr :8000
  taskkill /PID <PID> /F
  ```

### Module Not Found

**Error**: `ModuleNotFoundError: No module named 'fastapi'`
- **Cause**: Virtual environment not activated or dependencies not installed
- **Solution**:
  ```bash
  cd backend
  source venv/bin/activate
  pip install -r requirements.txt
  ```

### CORS Issues

**Error**: `Access to XMLHttpRequest blocked by CORS`
- **Cause**: CORS not configured for frontend URL
- **Solution**:
  - Backend should accept FRONTEND_URL
  - Check CORS middleware in main.py
  - Verify FRONTEND_URL in .env matches http://localhost:3000

---

## Next Steps

1. **Read API Documentation**: http://localhost:8000/docs
2. **Create your first task**: Via UI at http://localhost:3000/tasks
3. **Inspect JWT token**: Check browser DevTools → Application → Cookies/Storage
4. **Run tests**: `pytest` and `npm run test`
5. **Review authentication flows**: Check signup and signin pages

---

## Support

For issues or questions:
1. Check error messages in terminal
2. Review logs in `.env` with `LOG_LEVEL=DEBUG`
3. Consult Neon docs: https://neon.tech/docs
4. Check FastAPI docs: https://fastapi.tiangolo.com
5. Check Next.js docs: https://nextjs.org/docs

---

**Last Updated**: 2026-01-12
