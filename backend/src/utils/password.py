"""
Password hashing and verification utilities.

This module provides functions for:
- Hashing passwords securely using bcrypt
- Verifying plaintext passwords against bcrypt hashes
"""

import logging
import bcrypt

logger = logging.getLogger(__name__)


def hash_password(password: str) -> str:
    """
    Hash a plaintext password using bcrypt.

    Args:
        password: Plaintext password string

    Returns:
        str: Bcrypt hash of the password

    Raises:
        ValueError: If password is invalid or hashing fails
    """
    try:
        if not password or not isinstance(password, str):
            raise ValueError("Password must be a non-empty string")

        # Encode password to bytes and hash
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt(rounds=10)
        hashed = bcrypt.hashpw(password_bytes, salt)

        logger.debug("Password hashed successfully")

        return hashed.decode('utf-8')

    except Exception as e:
        logger.error(f"Error hashing password: {e}")
        raise ValueError(f"Failed to hash password: {str(e)}")


def verify_password(password: str, password_hash: str) -> bool:
    """
    Verify a plaintext password against a bcrypt hash.

    Args:
        password: Plaintext password string to verify
        password_hash: Bcrypt hash from database

    Returns:
        bool: True if password matches hash, False otherwise
    """
    try:
        if not password or not isinstance(password, str):
            return False

        if not password_hash or not isinstance(password_hash, str):
            return False

        # Encode both to bytes and verify
        password_bytes = password.encode('utf-8')
        hash_bytes = password_hash.encode('utf-8')

        is_valid = bcrypt.checkpw(password_bytes, hash_bytes)

        if is_valid:
            logger.debug("Password verified successfully")
        else:
            logger.debug("Password verification failed")

        return is_valid

    except Exception as e:
        logger.error(f"Error verifying password: {e}")
        return False
