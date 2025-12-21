from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.enums import GradeEligibility
from app.schemas.ingest import DiscoveredScholarshipIn, IngestResult
from app.services.ingestion import ScholarshipIngest, ingest_many


router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/discovered", response_model=IngestResult)
def ingest_discovered(
    payload: list[DiscoveredScholarshipIn],
    _current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IngestResult:
    today = date.today()
    items: list[ScholarshipIngest] = [
        ScholarshipIngest(
            name=p.name,
            sponsor=None,
            deadline=None,
            award_amount=None,
            grade_eligibility=GradeEligibility.unknown,
            states_allowed=[],
            majors_allowed=[],
            merit_based=None,
            need_based=None,
            test_optional=None,
            test_required=None,
            source_url=p.source_url,
            last_verified=today,
        )
        for p in payload
    ]
    result = ingest_many(db, items)
    return IngestResult(**result, last_verified=today)

