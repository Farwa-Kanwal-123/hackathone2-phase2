# Neon Database Setup - Quick Reference

## Where to Put Your Neon API Key / Database URL

Your Neon database credentials go in the `.env` file, not as an "API key" per se, but as a connection string.

### Quick Steps:

#### 1. Get Your Neon Connection String

1. Go to **https://console.neon.tech**
2. Sign in (or create free account)
3. Click on your **Project**
4. Click **Connection** button (top-right)
5. Select **Psycopg** (Python)
6. Copy the entire connection string

Format will look like:
```
postgresql://user:password@ep-xyz.us-east-1.neon.tech/todo_db?sslmode=require
```

#### 2. Create .env File

```bash
# From project root (/mnt/d/Quarter_4/hackathone-2/phase-2)
cp .env.example .env
```

#### 3. Add Your Neon Connection String

Edit `.env` and replace this line:

```env
# BEFORE:
DATABASE_URL=postgresql://username:password@host:5432/database_name

# AFTER (your actual Neon URL):
DATABASE_URL=postgresql://neon_user:your-password@ep-abc123.us-east-1.neon.tech/todo_db?sslmode=require
```

#### 4. Generate BETTER_AUTH_SECRET

Replace this line in `.env`:

```env
# BEFORE:
BETTER_AUTH_SECRET=your-secret-key-here-minimum-32-characters-long

# AFTER (run one of these commands):
# Linux/Mac:
openssl rand -base64 32

# Windows PowerShell:
[System.Convert]::ToBase64String([System.Security.Cryptography.RandomNumberGenerator]::GetBytes(32))

# Python (any platform):
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Copy the output and paste into .env
```

#### 5. Your .env Should Look Like:

```env
DATABASE_URL=postgresql://neon_user:your_password@ep-xyz.us-east-1.neon.tech/todo_db?sslmode=require
BETTER_AUTH_SECRET=YourRandomSecretHere1234567890AB==
JWT_EXPIRATION=604800
FRONTEND_URL=http://localhost:3000
NEXT_PUBLIC_API_URL=http://localhost:8000/api
BACKEND_URL=http://localhost:8000
NODE_ENV=development
ENVIRONMENT=development
LOG_LEVEL=DEBUG
```

#### 6. Keep .env Secure

**Important**: `.env` should NEVER be committed to Git!

Verify it's in `.gitignore`:

```bash
# Check:
cat .gitignore | grep ".env"

# If not present, add it:
echo ".env" >> .gitignore
git add .gitignore
git commit -m "Add .env to gitignore"
```

---

## Understanding the Connection String

Your Neon connection string has this format:

```
postgresql://username:password@host:port/database?sslmode=require
```

Breaking it down:

| Component | Example | What It Is |
|-----------|---------|-----------|
| `username` | `neon_user` | Your database user (usually created by Neon) |
| `password` | `your-password` | Your database password (unique and strong) |
| `host` | `ep-xyz.us-east-1.neon.tech` | Neon server address (region-specific) |
| `port` | `5432` | PostgreSQL port (default 5432, usually omitted) |
| `database` | `todo_db` | Database name (e.g., todo_db) |
| `sslmode=require` | `require` | Enforce SSL connection for security |

---

## No Separate API Key Needed

Neon doesn't use traditional "API keys" for database connections. Your connection string IS your authentication:

- **Username** = identifies you to the database
- **Password** = authenticates you to the database
- **Host** = points to your Neon instance
- **Database name** = selects which database to use

This is standard PostgreSQL authentication - Neon doesn't require a separate API key for application connections.

---

## Testing Your Connection

### Test with Python:

```bash
cd backend

# Activate virtual environment
source venv/bin/activate

# Test connection
python -c "
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()
db_url = os.getenv('DATABASE_URL')
conn = psycopg2.connect(db_url)
print('✅ Connection successful!')
print(f'Database: {conn.get_dsn_parameters()[\"dbname\"]}')
conn.close()
"
```

### Test with psql (if installed):

```bash
# From terminal (replace with your actual URL):
psql "postgresql://neon_user:your-password@ep-xyz.us-east-1.neon.tech/todo_db?sslmode=require"

# Should show:
# psql (14.0, server 15.0)
# Type "help" for help.
# todo_db=>
```

### Test via Backend Server:

```bash
cd backend
source venv/bin/activate

# Start server - it will validate DATABASE_URL on startup
python -m uvicorn src.main:app --reload

# If you see no errors, database connection is working!
```

---

## Troubleshooting

### "Connection refused" or "No such host"

- ❌ DATABASE_URL typo or incorrect host
- ✅ Copy connection string again from Neon Console
- ✅ Verify `sslmode=require` at the end

### "FATAL: password authentication failed"

- ❌ Password in connection string is wrong
- ✅ Go to Neon Console → Settings → Reset password
- ✅ Copy new connection string
- ✅ Update .env with new password

### "database 'todo_db' does not exist"

- ❌ Database not created yet in Neon
- ✅ Go to Neon Console
- ✅ Click "Databases"
- ✅ Click "New database"
- ✅ Name it `todo_db`
- ✅ Copy new connection string (now includes new database)

### "BETTER_AUTH_SECRET not set"

- ❌ BETTER_AUTH_SECRET missing from .env
- ✅ Generate secret: `openssl rand -base64 32`
- ✅ Add to .env: `BETTER_AUTH_SECRET=<generated-secret>`
- ✅ Restart backend server

### Can't find .env file

- ❌ .env might be hidden or in wrong directory
- ✅ Verify location: `/mnt/d/Quarter_4/hackathone-2/phase-2/.env`
- ✅ Create from template: `cp .env.example .env`
- ✅ Check it's in project root, not in backend/ or frontend/ subdirectory

---

## Security Best Practices

1. **Never share your .env file** - treat like password
2. **Rotate password periodically** - especially before deployment
3. **Use different credentials per environment**:
   - Development: Your local .env
   - Staging: Separate Neon project/database
   - Production: Separate Neon project/database with strong password
4. **Enable SSL** - always use `sslmode=require` for Neon
5. **Limit database user permissions** - use minimal required permissions
6. **Monitor Neon logs** - check Console → Monitoring for suspicious activity

---

## Getting Help

- **Neon Documentation**: https://neon.tech/docs
- **Neon Support**: https://console.neon.tech → Help
- **Connection String Help**: https://neon.tech/docs/connect/connection-details
- **PostgreSQL Docs**: https://www.postgresql.org/docs/

---

**Last Updated**: 2026-01-12
