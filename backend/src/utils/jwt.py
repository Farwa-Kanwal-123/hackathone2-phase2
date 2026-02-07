"""
JWT token creation and verification utilities.

This module provides functions for:
- Creating JWT tokens with user claims
- Verifying JWT signatures and expiration
- Extracting and validating token payloads
"""

import logging
from datetime import datetime, timedelta
from typing import Dict

from jose import JWTError, jwt
from jose.exceptions import ExpiredSignatureError, JWTClaimsError

logger = logging.getLogger(__name__)


def create_jwt_token(
    user_id: str, email: str, secret: str, expiration: int
) -> str:
    """
    Create a JWT token with user claims.

    The token is signed with HS256 algorithm and includes:
    - userId: User's unique identifier
    - email: User's email address
    - iat: Issued At timestamp (unix seconds)
    - exp: Expiration timestamp (unix seconds)

    Args:
        user_id: User's UUID as string
        email: User's email address
        secret: Secret key for signing (BETTER_AUTH_SECRET)
        expiration: Token expiration in seconds

    Returns:
        str: Encoded JWT token (base64-encoded)

    Raises:
        ValueError: If inputs are invalid or token creation fails
        JWTError: If token encoding fails
    """
    try:
        if not secret or not user_id or not email:
            raise ValueError(
                "user_id, email, and secret must be non-empty strings"
            )

        now = datetime.utcnow()
        iat = int(now.timestamp())
        exp = int((now + timedelta(seconds=expiration)).timestamp())

        payload = {
            "userId": user_id,
            "email": email,
            "iat": iat,
            "exp": exp,
        }

        token = jwt.encode(payload, secret, algorithm="HS256")

        logger.debug(
            f"JWT token created for user {email} (expires in {expiration}s)"
        )

        return token

    except JWTError as e:
        logger.error(f"JWT encoding error: {e}")
        raise ValueError(f"Failed to create JWT token: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error creating JWT token: {e}")
        raise


def verify_jwt_token(token: str, secret: str) -> Dict[str, any]:
    """
    Verify JWT signature and expiration, return decoded payload.

    Validates:
    - JWT signature using the provided secret
    - Token expiration (raises ExpiredSignatureError if expired)
    - Required claims (userId, email, iat, exp)

    Args:
        token: JWT token string (from Authorization header)
        secret: Secret key for verification (BETTER_AUTH_SECRET)

    Returns:
        Dict containing decoded payload:
        - userId: User's UUID as string
        - email: User's email address
        - iat: Issued At timestamp (unix seconds)
        - exp: Expiration timestamp (unix seconds)

    Raises:
        ExpiredSignatureError: If token has expired
        JWTError: If token signature is invalid
        ValueError: If token is malformed or claims missing
    """
    try:
        if not token or not secret:
            raise ValueError("token and secret must be non-empty strings")

        # Decode and verify signature
        payload = jwt.decode(token, secret, algorithms=["HS256"])

        # Verify required claims
        required_claims = {"userId", "email", "iat", "exp"}
        if not required_claims.issubset(payload.keys()):
            missing = required_claims - payload.keys()
            raise ValueError(
                f"Token missing required claims: {', '.join(missing)}"
            )

        logger.debug(f"JWT token verified for user {payload['email']}")

        return payload

    except ExpiredSignatureError as e:
        logger.warning(f"JWT token expired: {e}")
        raise
    except JWTClaimsError as e:
        logger.warning(f"JWT claims validation failed: {e}")
        raise ValueError(f"Invalid token claims: {str(e)}")
    except JWTError as e:
        logger.warning(f"JWT verification failed: {e}")
        raise ValueError(f"Invalid token signature: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error verifying JWT token: {e}")
        raise
