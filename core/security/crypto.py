"""Cryptographic utilities for password hashing and verification."""

import hashlib


def hash_password(raw: str) -> str:
    """Hash a raw password using SHA-256.

    Args:
        raw (str): Plaintext password.

    Returns:
        str: Hashed password with prefix.

    """
    return "hashed:" + hashlib.sha256(raw.encode()).hexdigest()


def verify_password(raw: str, hashed: str) -> bool:
    """Verify a raw password against a stored hash.

    Args:
        raw (str): Plaintext password.
        hashed (str): Stored hash.

    Returns:
        bool: True if match, False otherwise.

    """
    return hash_password(raw) == hashed
