"""Script to create database tables."""
import asyncio
import os
import ssl
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import SQLModel

# Import models to register them with SQLModel
from backend.src.models.user import User
from backend.src.models.task import Task

async def create_tables():
    """Create all tables in the database."""
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL not set")

    # Remove sslmode from URL and use ssl context instead
    if "sslmode=" in database_url:
        database_url = database_url.split("?")[0]

    print(f"Connecting to database...")

    # Create SSL context for Neon
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE

    engine = create_async_engine(
        database_url,
        echo=True,
        connect_args={
            "ssl": ssl_context
        }
    )

    async with engine.begin() as conn:
        print("Creating tables...")
        await conn.run_sync(SQLModel.metadata.create_all)
        print("Tables created successfully!")

    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(create_tables())
