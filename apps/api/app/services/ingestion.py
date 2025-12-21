from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models.enums import GradeEligibility
from app.models.scholarship import Scholarship
from app.services.dedup import fingerprint, is_fuzzy_duplicate, merge_scholarship_fields


@dataclass(frozen=True)
class ScholarshipIngest:
    name: str
    sponsor: str | None
    deadline: date | None
    award_amount: int | None
    grade_eligibility: GradeEligibility
    states_allowed: list[str]
    majors_allowed: list[str]
    merit_based: bool | None
    need_based: bool | None
    test_optional: bool | None
    test_required: bool | None
    source_url: str
    last_verified: date | None


def ingest_many(db: Session, items: list[ScholarshipIngest]) -> dict:
    created = 0
    updated = 0
    merged_fuzzy = 0

    for it in items:
        fp = fingerprint(name=it.name, sponsor=it.sponsor, deadline=it.deadline, award_amount=it.award_amount)

        existing = db.execute(select(Scholarship).where(Scholarship.hash_fingerprint == fp)).scalar_one_or_none()
        if existing:
            _apply_merge(existing, it)
            updated += 1
            continue

        # Fuzzy match against a small window of recent rows (cheap starter approach).
        recent = db.execute(select(Scholarship).order_by(desc(Scholarship.created_at)).limit(500)).scalars().all()
        fuzzy_match = next(
            (
                s
                for s in recent
                if is_fuzzy_duplicate(
                    a_name=it.name,
                    a_sponsor=it.sponsor,
                    a_deadline=it.deadline,
                    a_url=it.source_url,
                    b_name=s.name,
                    b_sponsor=s.sponsor,
                    b_deadline=s.deadline,
                    b_url=s.source_url,
                )
            ),
            None,
        )
        if fuzzy_match:
            _apply_merge(fuzzy_match, it)
            merged_fuzzy += 1
            continue

        s = Scholarship(
            name=it.name,
            sponsor=it.sponsor,
            deadline=it.deadline,
            award_amount=it.award_amount,
            grade_eligibility=it.grade_eligibility,
            grade_eligibility_missing=(it.grade_eligibility == GradeEligibility.unknown),
            states_allowed=it.states_allowed,
            majors_allowed=it.majors_allowed,
            merit_based=it.merit_based,
            need_based=it.need_based,
            test_optional=it.test_optional,
            test_required=it.test_required,
            source_url=it.source_url,
            last_verified=it.last_verified,
            hash_fingerprint=fp,
        )
        db.add(s)
        created += 1

    db.commit()
    return {"created": created, "updated": updated, "merged_fuzzy": merged_fuzzy}


def _apply_merge(existing: Scholarship, it: ScholarshipIngest) -> None:
    existing.name = it.name or existing.name
    existing.sponsor = it.sponsor or existing.sponsor
    existing.award_amount = it.award_amount or existing.award_amount
    existing.source_url = it.source_url or existing.source_url
    existing.last_verified = it.last_verified or existing.last_verified

    merged = merge_scholarship_fields(
        existing_deadline=existing.deadline,
        new_deadline=it.deadline,
        existing_states=existing.states_allowed,
        new_states=it.states_allowed,
        existing_majors=existing.majors_allowed,
        new_majors=it.majors_allowed,
        existing_grade=existing.grade_eligibility,
        new_grade=it.grade_eligibility,
        existing_merit=existing.merit_based,
        new_merit=it.merit_based,
        existing_need=existing.need_based,
        new_need=it.need_based,
        existing_test_optional=existing.test_optional,
        new_test_optional=it.test_optional,
        existing_test_required=existing.test_required,
        new_test_required=it.test_required,
    )

    existing.deadline = merged.deadline
    existing.states_allowed = merged.states_allowed
    existing.majors_allowed = merged.majors_allowed
    existing.grade_eligibility = merged.grade_eligibility
    existing.grade_eligibility_missing = merged.grade_eligibility_missing
    existing.merit_based = merged.merit_based
    existing.need_based = merged.need_based
    existing.test_optional = merged.test_optional
    existing.test_required = merged.test_required
