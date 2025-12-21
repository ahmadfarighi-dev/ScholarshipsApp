import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.scholarship import Scholarship
from app.models.user import User
from app.schemas.scholarship import ScholarshipListResponse, ScholarshipResponse


router = APIRouter(prefix="/scholarships", tags=["scholarships"])


@router.get("", response_model=ScholarshipListResponse)
def list_scholarships(
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = Query(default=50, ge=1, le=500),
) -> ScholarshipListResponse:
    items = db.execute(select(Scholarship).order_by(desc(Scholarship.created_at)).limit(limit)).scalars().all()
    return ScholarshipListResponse(items=[ScholarshipResponse.model_validate(s) for s in items])


@router.get("/{scholarship_id}", response_model=ScholarshipResponse)
def get_scholarship(
    scholarship_id: uuid.UUID,
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ScholarshipResponse:
    scholarship = db.get(Scholarship, scholarship_id)
    if not scholarship:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scholarship not found")
    return ScholarshipResponse.model_validate(scholarship)
