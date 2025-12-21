import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.enums import GradeLevel


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    email: EmailStr
    grade_level: GradeLevel
    gpa_weighted: float | None
    sat_score: int | None
    intended_majors: list[str]
    state: str | None
    income_optional: int | None
    created_at: datetime


class StudentUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    grade_level: GradeLevel | None = None
    gpa_weighted: float | None = None
    sat_score: int | None = None
    intended_majors: list[str] | None = None
    state: str | None = Field(default=None, min_length=2, max_length=2)
    income_optional: int | None = None
