from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db

from .schemas import ReleaseCandidateStatus
from .service import ReleaseCandidateService


router = APIRouter(
    prefix="/release-candidate",
    tags=["Release Candidate"],
)


@router.get("/status", response_model=ReleaseCandidateStatus)
def release_candidate_status(db: Session = Depends(get_db)):
    return ReleaseCandidateService(db).status()
