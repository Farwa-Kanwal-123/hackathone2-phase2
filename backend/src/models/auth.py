"""
Authentication request/response models.

This module defines Pydantic models for all authentication flows:
- SignupRequest/SignupResponse for user registration
- SigninRequest/SigninResponse for user login
- TokenPayload for JWT token claims
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from backend.src.models.user import UserRead


class SignupRequest(BaseModel):
    """
    User registration request schema.

    Attributes:
        email: User email address (must be valid email format)
        password: User password (validated for length on backend)
    """

    email: EmailStr = Field(..., description="Valid email address")
    password: str = Field(
        ..., min_length=8, description="Password must be at least 8 characters"
    )


class SignupResponse(BaseModel):
    """
    User registration response schema.

    Attributes:
        user: Registered user object (without password_hash)
        message: Success message
    """

    user: UserRead
    message: str = Field(default="User created successfully")


class SigninRequest(BaseModel):
    """
    User login request schema.

    Attributes:
        email: User email address
        password: User password (not hashed - will be compared with stored hash)
    """

    email: EmailStr = Field(..., description="Valid email address")
    password: str = Field(..., description="User password")


class SigninResponse(BaseModel):
    """
    User login response schema.

    Attributes:
        token: JWT token for subsequent authenticated requests
        user: Authenticated user object (without password_hash)
        expires_at: Timestamp when JWT token expires
        message: Success message
    """

    token: str = Field(..., description="JWT access token")
    user: UserRead
    expires_at: datetime = Field(..., description="Token expiration time (UTC)")
    message: str = Field(default="Login successful")


class TokenPayload(BaseModel):
    """
    JWT token payload schema.

    Contains user identification and token metadata.
    Used to validate JWT claims during request authentication.

    Attributes:
        userId: UUID of the authenticated user
        email: Email of the authenticated user
        iat: Issued At timestamp (seconds since epoch)
        exp: Expiration timestamp (seconds since epoch)
    """

    userId: str = Field(..., description="UUID of the user")
    email: str = Field(..., description="Email of the user")
    iat: int = Field(..., description="Issued At timestamp (unix)")
    exp: int = Field(..., description="Expiration timestamp (unix)")
