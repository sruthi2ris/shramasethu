from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.deps import get_current_user
from epic1_core_data_models.models.user import User

from epic7_grievance.schemas.grievance import (
    GrievanceFileRequest, GrievanceResolveRequest, GrievanceEscalateRequest,
    GrievanceAssignRequest, GrievanceResponse, GrievanceSummaryResponse,
)
from epic7_grievance.services.grievance import GrievanceService

router = APIRouter()


@router.post("", response_model=GrievanceResponse)
def file_grievance(
    body: GrievanceFileRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = GrievanceService(db)
    g = svc.file(
        worker_id=body.worker_id,
        category=body.category,
        description=body.description,
        attachment_urls=body.attachment_urls,
        is_anonymous=body.is_anonymous,
    )
    db.commit()
    return g


@router.get("/{grievance_id}", response_model=GrievanceResponse)
def get_grievance(
    grievance_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = GrievanceService(db)
    return svc.get(grievance_id)


@router.get("/tracking/{tracking_id}", response_model=GrievanceResponse)
def get_by_tracking(
    tracking_id: str,
    db: Session = Depends(get_db),
):
    svc = GrievanceService(db)
    return svc.get_by_tracking(tracking_id)


@router.post("/{grievance_id}/resolve", response_model=GrievanceResponse)
def resolve_grievance(
    grievance_id: str,
    body: GrievanceResolveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = GrievanceService(db)
    g = svc.resolve(grievance_id, body.resolution_notes)
    db.commit()
    return g


@router.post("/{grievance_id}/escalate", response_model=GrievanceResponse)
def escalate_grievance(
    grievance_id: str,
    body: GrievanceEscalateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = GrievanceService(db)
    g = svc.escalate(grievance_id, body.reason)
    db.commit()
    return g


@router.post("/{grievance_id}/assign", response_model=GrievanceResponse)
def assign_grievance(
    grievance_id: str,
    body: GrievanceAssignRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = GrievanceService(db)
    g = svc.assign(grievance_id, body.assigned_to)
    db.commit()
    return g


@router.get("", response_model=list[GrievanceResponse])
def list_grievances(
    worker_id: str | None = Query(None),
    status: str | None = Query(None),
    category: str | None = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = GrievanceService(db)
    return svc.list(worker_id, status, category, skip, limit)


@router.post("/check-overdue")
def check_overdue(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = GrievanceService(db)
    escalated = svc.check_overdue()
    db.commit()
    return {
        "escalated": len(escalated),
        "grievance_ids": [g.id for g in escalated],
    }


@router.get("/summary", response_model=GrievanceSummaryResponse)
def summary(
    worker_id: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = GrievanceService(db)
    return svc.summary(worker_id)
