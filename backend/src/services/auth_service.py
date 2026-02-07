"""
Authentication service for user registration and login.

This module provides core authentication business logic:
- User registration with email validation and password hashing
- User authentication with email and password verification
- Email uniqueness checks
- Password strength validation

All database operations use async/await patterns for non-blocking I/O.
"""

import logging
import re
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select, func
from sqlmodel import Session

from backend.src.models.user import User
from backend.src.utils.password import hash_password, verify_password

logger = logging.getLogger(__name__)

# RFC 5322 email regex pattern (simplified but practical)
EMAIL_PATTERN = re.compile(
    r"^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$"
)

MIN_PASSWORD_LENGTH = 8
MAX_EMAIL_LENGTH = 254  # RFC 5321


async def create_user(
    email: str, password: str, session: AsyncSession
) -> User:
    """
    Create a new user with email and password.

    Validates:
    - Email format (RFC 5322 simplified pattern)
    - Email uniqueness (case-insensitive)
    - Password length (minimum 8 characters)

    Args:
        email: User email address
        password: User password (plaintext, will be hashed)
        session: AsyncSession for database operations

    Returns:
        User: Created user object with hashed password

    Raises:
        ValueError: If email format invalid, password too short, or validation fails
        IntegrityError: If email already exists (database constraint violation)
    """
    try:
        # Normalize email (lowercase for case-insensitive comparisons)
        email = email.lower().strip()

        # Validate email format
        if not email or len(email) > MAX_EMAIL_LENGTH:
            raise ValueError(
                f"Email must be between 1 and {MAX_EMAIL_LENGTH} characters"
            )

        if not EMAIL_PATTERN.match(email):
            raise ValueError(
                "Email format invalid. Must be a valid RFC 5322 email address"
            )

        # Validate password strength
        if not password or len(password) < MIN_PASSWORD_LENGTH:
            raise ValueError(
                f"Password must be at least {MIN_PASSWORD_LENGTH} characters long"
            )

        # Check if user already exists (case-insensitive)
        existing_user = await session.execute(
            select(User).where(func.lower(User.email) == email)
        )
        if existing_user.scalars().first():
            raise ValueError(f"User with email '{email}' already exists")

        # Hash password
        password_hash = hash_password(password)

        # Create user
        user = User(email=email, password_hash=password_hash)
        session.add(user)

        # Attempt to commit (may raise IntegrityError for unique constraint)
        await session.commit()
        await session.refresh(user)

        logger.info(f"User created successfully: {email}")
        return user

    except ValueError as e:
        logger.warning(f"User creation validation failed: {e}")
        await session.rollback()
        raise
    except IntegrityError as e:
        logger.warning(f"User creation integrity error (likely duplicate email): {e}")
        await session.rollback()
        raise ValueError(
            f"User with email '{email}' already exists (database constraint)"
        )
    except Exception as e:
        logger.error(f"Unexpected error creating user: {e}")
        await session.rollback()
        raise ValueError(f"Failed to create user: {str(e)}")


async def authenticate_user(
    email: str, password: str, session: AsyncSession
) -> Optional[User]:
    """
    Authenticate a user with email and password.

    Performs:
    - Email lookup (case-insensitive)
    - Password hash verification
    - Returns user if credentials valid, None otherwise

    Args:
        email: User email address
        password: User password (plaintext, will be verified against hash)
        session: AsyncSession for database operations

    Returns:
        User: User object if credentials valid, None otherwise

    Raises:
        ValueError: If email or password is invalid
    """
    try:
        # Validate inputs
        if not email or not isinstance(email, str):
            raise ValueError("Email must be a non-empty string")

        if not password or not isinstance(password, str):
            raise ValueError("Password must be a non-empty string")

        # Normalize email
        email = email.lower().strip()

        # Query user by email (case-insensitive)
        result = await session.execute(
            select(User).where(func.lower(User.email) == email)
        )
        user = result.scalars().first()

        # Return None if user not found
        if not user:
            logger.debug(f"User not found: {email}")
            return None

        # Verify password hash
        if not verify_password(password, user.password_hash):
            logger.debug(f"Password verification failed for user: {email}")
            return None

        logger.info(f"User authenticated successfully: {email}")
        return user

    except ValueError as e:
        logger.warning(f"Authentication validation failed: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error authenticating user: {e}")
        raise ValueError(f"Authentication failed: {str(e)}")
