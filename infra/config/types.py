"""Enumerations for security-related configuration and algorithms."""

from enum import Enum


class PasswordAlgorithm(str, Enum):
    """Supported password hashing algorithms."""

    SHA256 = "sha256"
    BCRYPT = "bcrypt"


class JwtAlgorithm(str, Enum):
    """Supported JWT signing algorithms."""

    HS256 = "HS256"
    HS384 = "HS384"
    HS512 = "HS512"
