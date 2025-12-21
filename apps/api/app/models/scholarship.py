import uuid
from datetime import date, datetime
from urllib.parse import urlparse

from sqlalchemy import Boolean, Date, DateTime, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, validates
from sqlalchemy import JSON

from app.db.base import Base
from app.models.enums import GradeEligibility


class Scholarship(Base):
    __tablename__ = "scholarships"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    name: Mapped[str] = mapped_column(String(500), nullable=False, index=True)
    sponsor: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)

    deadline: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    award_amount: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)

    grade_eligibility: Mapped[GradeEligibility] = mapped_column(nullable=False, default=GradeEligibility.unknown)
    grade_eligibility_missing: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    states_allowed: Mapped[list[str]] = mapped_column(
        JSON().with_variant(JSONB, "postgresql"), default=list, nullable=False
    )
    majors_allowed: Mapped[list[str]] = mapped_column(
        JSON().with_variant(JSONB, "postgresql"), default=list, nullable=False
    )

    merit_based: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    need_based: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    test_optional: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    test_required: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    source_url: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    source_domain: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)

    last_verified: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    hash_fingerprint: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    @validates("source_url")
    def _set_domain(self, _key: str, value: str) -> str:
        try:
            self.source_domain = urlparse(value).netloc.lower() or None
        except Exception:
            self.source_domain = None
        return value
