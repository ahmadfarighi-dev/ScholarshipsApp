from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.student import Student
from app.models.user import User
from app.schemas.student import StudentResponse, StudentUpdateRequest


router = APIRouter(prefix="/students", tags=["students"])


@router.get("/me", response_model=StudentResponse)
def get_my_student_profile(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> StudentResponse:
    student = db.execute(select(Student).where(Student.user_id == current_user.id)).scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student profile not found")
    return StudentResponse.model_validate(student)


@router.patch("/me", response_model=StudentResponse)
def update_my_student_profile(
    payload: StudentUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StudentResponse:
    student = db.execute(select(Student).where(Student.user_id == current_user.id)).scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student profile not found")

    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(student, k, v)
    db.add(student)
    db.commit()
    db.refresh(student)
    return StudentResponse.model_validate(student)
