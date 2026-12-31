from __future__ import annotations

from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, StringConstraints, field_validator

from gen_m.models.user import UserRole


def _check_password_bytes(password: str) -> str:
    # bcrypt only reads the first 72 bytes, so anything longer is refused.
    if len(password.encode("utf-8")) > 72:
        raise ValueError("Password must be at most 72 bytes")
    return password


# A simple shape check (something@domain.tld) that needs no extra dependency.
Email = Annotated[
    str,
    StringConstraints(strip_whitespace=True, max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"),
]
FullName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]
Password = Annotated[str, StringConstraints(min_length=8), AfterValidator(_check_password_bytes)]


class UserCreate(BaseModel):
    email: Email
    full_name: FullName
    password: Password
    role: UserRole = UserRole.EMPLOYEE
    department_id: int | None = None


class UserUpdate(BaseModel):
    email: Email | None = None
    full_name: FullName | None = None
    role: UserRole | None = None
    department_id: int | None = None
    is_active: bool | None = None
    password: Password | None = None

    # These fields may be left out of a PATCH, but not set to null.
    @field_validator("email", "full_name", "role", "is_active", mode="before")
    @classmethod
    def not_null(cls, value: object) -> object:
        if value is None:
            raise ValueError("Field cannot be null")
        return value


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    department_id: int | None
    created_at: datetime
    updated_at: datetime


class PasswordChange(BaseModel):
    current_password: str
    new_password: Password
