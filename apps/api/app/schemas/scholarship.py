import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import GradeEligibility


class ScholarshipResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    sponsor: str | None
    deadline: date | None
    award_amount: int | None
    grade_eligibility: GradeEligibility
    grade_eligibility_missing: bool
    states_allowed: list[str]
    majors_allowed: list[str]
    merit_based: bool | None
    need_based: bool | None
    test_optional: bool | None
    test_required: bool | None
    source_url: str
    last_verified: date | None
    created_at: datetime


class ScholarshipListResponse(BaseModel):
    items: list[ScholarshipResponse]
