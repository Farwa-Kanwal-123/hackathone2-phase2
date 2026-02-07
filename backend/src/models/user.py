"""
User model for authentication and task ownership.

This module defines:
- User: SQLModel for storing user credentials and metadata
- UserRead: Response schema without password_hash
- UserCreate: Request schema for user creation
"""

from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import SQLModel, Field


class User(SQLModel, table=True):
    """
    User model representing an authenticated user in the system.

    Attributes:
        id: Unique identifier (UUID), auto-generated
        email: User email address (unique, required)
        password_hash: Bcrypt hash of user password (never returned in responses)
        created_at: Timestamp when user was created (UTC)
        updated_at: Timestamp when user was last updated (UTC)
    """

    __tablename__ = "users"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, nullable=False, index=True)
    password_hash: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)


class UserRead(SQLModel):
    """
    User response schema - excludes password_hash.

    Used in all API responses to ensure passwords are never leaked.
    """

    id: UUID
    email: str
    created_at: datetime
    updated_at: datetime


class UserCreate(SQLModel):
    """
    User creation request schema.

    Used for validation of user creation requests before hashing password.
    """

    email: str
    password: str
