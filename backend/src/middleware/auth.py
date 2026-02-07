"""
JWT authentication middleware for FastAPI.

This module provides dependency functions for:
- Extracting and validating JWT tokens from Authorization headers
- Providing authenticated user context to protected routes
"""

import logging
from typing import Dict

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthCredentials
from jose.exceptions import ExpiredSignatureError

from backend.src.config import BETTER_AUTH_SECRET
from backend.src.utils.jwt import verify_jwt_token

logger = logging.getLogger(__name__)

# HTTP Bearer token scheme for extracting token from Authorization header
security = HTTPBearer()


async def get_verified_token(
    credentials: HTTPAuthCredentials = Depends(security),
) -> Dict[str, any]:
    """
    Verify JWT token from Authorization header.

    Extracts the Bearer token from the Authorization header and verifies:
    - Signature is valid (signed with BETTER_AUTH_SECRET)
    - Token is not expired
    - Required claims are present (userId, email, iat, exp)

    Args:
        credentials: HTTP Bearer credentials from Authorization header

    Returns:
        Dict with decoded token payload:
        - userId: User's UUID
        - email: User's email
        - iat: Issued At timestamp
        - exp: Expiration timestamp

    Raises:
        HTTPException(401): If token is invalid, expired, or verification fails
    """
    try:
        token = credentials.credentials

        # Verify token and extract payload
        payload = verify_jwt_token(token, BETTER_AUTH_SECRET)

        logger.debug(f"Token verified for user {payload['email']}")

        return payload

    except ExpiredSignatureError:
        logger.warning("Request with expired JWT token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except ValueError as e:
        logger.warning(f"Invalid JWT token: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        logger.error(f"Unexpected error during token verification: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user(
    token_data: Dict[str, any] = Depends(get_verified_token),
) -> Dict[str, str]:
    """
    Get the current authenticated user from token data.

    This dependency function should be used to protect routes:
    - Ensures user is authenticated
    - Provides user_id and email to route handlers
    - Fails with 401 if token is missing or invalid

    Args:
        token_data: Decoded JWT token payload from get_verified_token

    Returns:
        Dict with authenticated user info:
        - user_id: User's UUID as string
        - email: User's email address

    Example:
        @router.get("/me")
        async def get_profile(
            current_user: Dict = Depends(get_current_user)
        ):
            return current_user
    """
    return {
        "user_id": token_data["userId"],
        "email": token_data["email"],
    }
