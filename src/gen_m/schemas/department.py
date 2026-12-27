from __future__ import annotations

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints, field_validator

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Description = Annotated[str, StringConstraints(strip_whitespace=True, max_length=255)]


class DepartmentCreate(BaseModel):
    name: Name
    description: Description | None = None


class DepartmentUpdate(BaseModel):
    name: Name | None = None
    description: Description | None = None

    # The name may be left out of a PATCH, but not set to null.
    @field_validator("name", mode="before")
    @classmethod
    def not_null(cls, value: object) -> object:
        if value is None:
            raise ValueError("Field cannot be null")
        return value


class DepartmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime
