"""Schemas for user-related operations in the Project Management Platform API."""

from typing import Annotated

from pydantic import BaseModel, EmailStr, Field


# -------- Input Schemas --------
class UserCreate(BaseModel):
    """Schema for creating a new user."""

    name: Annotated[str, Field(..., min_length=1, max_length=50)]
    email: Annotated[EmailStr, Field(...)]
    password: Annotated[str, Field(..., min_length=6)]


class LoginRequest(BaseModel):
    """Schema for user login request."""

    email: Annotated[str, Field(...)]
    password: Annotated[str, Field(...)]


class LogoutRequest(BaseModel):
    """Schema for user logout request."""

    token: str


# -------- Output Schemas --------
class UserResponse(BaseModel):
    """Schema for reading user information."""

    user_id: int
    name: str
    email: EmailStr

    model_config = {
        "from_attributes": True,
    }


class TokenResponse(BaseModel):
    """Schema for authentication token response."""

    access_token: str
    token_type: str = "bearer"


class LogOutResponse(BaseModel):
    """Schema for log out response."""

    detail: str
