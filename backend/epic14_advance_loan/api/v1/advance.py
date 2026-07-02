from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.deps import get_current_user
from epic1_core_data_models.models.user import User

from epic14_advance_loan.schemas.advance import (
    AdvanceRequestCreate,
    AdvanceApproveRequest,
    AdvanceDisburseRequest,
    AdvanceRequestResponse,
    WorkerAdvanceEligibilityResponse,
)
from epic14_advance_loan.services.advance import AdvanceService

router = APIRouter()


@router.get("/eligibility", response_model=WorkerAdvanceEligibilityResponse)
def check_advance_eligibility(
    worker_id: str = Query(...),
    contractor_id: str = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AdvanceService(db)
    return svc.check_eligibility(worker_id, contractor_id)


@router.post("", response_model=AdvanceRequestResponse)
def request_advance(
    body: AdvanceRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AdvanceService(db)
    advance = svc.request(
        worker_id=body.worker_id,
        contractor_id=body.contractor_id,
        amount_requested=body.amount_requested,
    )
    db.commit()
    return advance


@router.get("", response_model=list[AdvanceRequestResponse])
def list_advances(
    contractor_id: str | None = Query(None),
    status: str | None = Query(None),
    skip: int = Query(0),
    limit: int = Query(100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AdvanceService(db)
    return svc.list(
        contractor_id=contractor_id,
        status=status,
        skip=skip,
        limit=limit,
    )


@router.get("/{advance_id}", response_model=AdvanceRequestResponse)
def get_advance(
    advance_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AdvanceService(db)
    return svc.get(advance_id)


@router.post("/{advance_id}/approve", response_model=AdvanceRequestResponse)
def approve_advance(
    advance_id: str,
    body: AdvanceApproveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AdvanceService(db)
    advance = svc.approve(
        advance_id=advance_id,
        amount_approved=body.amount_approved,
        approved=body.approved,
        rejection_reason=body.rejection_reason,
        approved_by=current_user.id,
    )
    db.commit()
    return advance


@router.post("/{advance_id}/disburse", response_model=AdvanceRequestResponse)
def disburse_advance(
    advance_id: str,
    body: AdvanceDisburseRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AdvanceService(db)
    advance = svc.disburse(
        advance_id=advance_id,
        disbursement_method=body.disbursement_method,
    )
    db.commit()
    return advance


@router.get("/workers/{worker_id}/advances", response_model=list[AdvanceRequestResponse])
def list_worker_advances(
    worker_id: str,
    status: str | None = Query(None),
    skip: int = Query(0),
    limit: int = Query(100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AdvanceService(db)
    return svc.list_by_worker(
        worker_id=worker_id,
        status=status,
        skip=skip,
        limit=limit,
    )
