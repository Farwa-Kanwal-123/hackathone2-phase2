"""
Authentication API endpoints for user signup and signin.

This module provides:
- POST /auth/signup - Register a new user
- POST /auth/signin - Authenticate and get JWT token
"""

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.config import get_session, BETTER_AUTH_SECRET, JWT_EXPIRATION
from backend.src.services.auth_service import create_user, authenticate_user
from backend.src.utils.jwt import create_jwt_token

router = APIRouter()


class SignupRequest(BaseModel):
    """Request body for user registration."""
    email: EmailStr
    password: str


class SigninRequest(BaseModel):
    """Request body for user authentication."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response without password."""
    id: str
    email: str
    created_at: datetime
    updated_at: datetime


class SignupResponse(BaseModel):
    """Response for successful registration."""
    user: UserResponse
    message: str


class SigninResponse(BaseModel):
    """Response for successful authentication."""
    token: str
    user: UserResponse
    expires_at: datetime
    message: str


@router.post("/signup", response_model=SignupResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    request: SignupRequest,
    session: AsyncSession = Depends(get_session)
):
    """
    Register a new user.

    Args:
        request: SignupRequest with email and password
        session: Database session (injected)

    Returns:
        SignupResponse with created user info

    Raises:
        HTTPException: 400 if email already exists or validation fails
    """
    try:
        user = await create_user(
            email=request.email,
            password=request.password,
            session=session
        )

        return SignupResponse(
            user=UserResponse(
                id=str(user.id),
                email=user.email,
                created_at=user.created_at,
                updated_at=user.updated_at
            ),
            message="User created successfully"
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/signin", response_model=SigninResponse)
async def signin(
    request: SigninRequest,
    session: AsyncSession = Depends(get_session)
):
    """
    Authenticate user and return JWT token.

    Args:
        request: SigninRequest with email and password
        session: Database session (injected)

    Returns:
        SigninResponse with JWT token and user info

    Raises:
        HTTPException: 401 if credentials are invalid
    """
    try:
        user = await authenticate_user(
            email=request.email,
            password=request.password,
            session=session
        )

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # Create JWT token
        token = create_jwt_token(
            user_id=str(user.id),
            email=user.email,
            secret=BETTER_AUTH_SECRET,
            expiration=JWT_EXPIRATION
        )

        expires_at = datetime.utcnow() + timedelta(seconds=JWT_EXPIRATION)

        return SigninResponse(
            token=token,
            user=UserResponse(
                id=str(user.id),
                email=user.email,
                created_at=user.created_at,
                updated_at=user.updated_at
            ),
            expires_at=expires_at,
            message="Login successful"
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
