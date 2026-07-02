from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.deps import get_current_user
from epic1_core_data_models.models.user import User

from epic15_union_cba.schemas.union import (
    UnionCreateRequest,
    UnionMembershipCreateRequest,
    CBACreateRequest,
    SubscriptionDeductionRequest,
    UnionResponse,
    UnionMembershipResponse,
    CBAResponse,
    SubscriptionDeductionResponse,
    CBAEnforcementResponse,
)
from epic15_union_cba.services.union import UnionService

router = APIRouter()


@router.post("", response_model=UnionResponse)
def create_union(
    body: UnionCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = UnionService(db)
    union = svc.create_union(
        name=body.name,
        registration_number=body.registration_number,
        address=body.address,
        bank_account=body.bank_account,
        bank_ifsc=body.bank_ifsc,
        contact_phone=body.contact_phone,
        contact_email=body.contact_email,
    )
    db.commit()
    return union


@router.get("", response_model=list[UnionResponse])
def list_unions(
    skip: int = Query(0),
    limit: int = Query(100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = UnionService(db)
    return svc.list_unions(skip=skip, limit=limit)


@router.get("/{union_id}", response_model=UnionResponse)
def get_union(
    union_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = UnionService(db)
    return svc.get_union(union_id)


@router.post("/{union_id}/memberships", response_model=UnionMembershipResponse)
def create_membership(
    union_id: str,
    body: UnionMembershipCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = UnionService(db)
    membership = svc.create_membership(
        union_id=union_id,
        worker_id=body.worker_id,
        subscription_amount=body.subscription_amount or 0.0,
        subscription_frequency=body.subscription_frequency or "monthly",
        cba_coverage_scope=body.cba_coverage_scope,
    )
    db.commit()
    return membership


@router.get("/{union_id}/memberships", response_model=list[UnionMembershipResponse])
def list_memberships(
    union_id: str,
    status: str | None = Query(None),
    skip: int = Query(0),
    limit: int = Query(100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = UnionService(db)
    return svc.list_members(union_id=union_id, status=status, skip=skip, limit=limit)


@router.post("/memberships/{membership_id}/cancel", response_model=UnionMembershipResponse)
def cancel_membership(
    membership_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = UnionService(db)
    membership = svc.cancel_membership(membership_id)
    db.commit()
    return membership


@router.post("/{union_id}/cbas", response_model=CBAResponse)
def create_cba(
    union_id: str,
    body: CBACreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = UnionService(db)
    cba = svc.create_cba(
        union_id=union_id,
        name=body.name,
        effective_from=body.effective_from,
        effective_to=body.effective_to,
        minimum_wage_floor=body.minimum_wage_floor,
        overtime_premium_percent=body.overtime_premium_percent,
        working_hours_limit=body.working_hours_limit,
        safety_conditions=body.safety_conditions,
    )
    db.commit()
    return cba


@router.get("/{union_id}/cbas", response_model=list[CBAResponse])
def list_cbas(
    union_id: str,
    status: str | None = Query(None),
    skip: int = Query(0),
    limit: int = Query(100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = UnionService(db)
    return svc.list_cbas(union_id=union_id, status=status, skip=skip, limit=limit)


@router.get("/cbas/{cba_id}", response_model=CBAResponse)
def get_cba(
    cba_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = UnionService(db)
    return svc.get_cba(cba_id)


@router.get("/cbas/{cba_id}/enforcement", response_model=CBAEnforcementResponse)
def enforce_cba(
    cba_id: str,
    worker_id: str = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = UnionService(db)
    cba = svc.get_cba(cba_id)
    result = svc.enforce_cba(worker_id=worker_id, wage_run_line=None)
    return result


@router.post("/deductions", response_model=SubscriptionDeductionResponse)
def record_deduction(
    body: SubscriptionDeductionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = UnionService(db)
    deduction = svc.record_deduction(
        membership_id=body.membership_id,
        wage_run_id=body.wage_run_id,
        amount=body.amount,
    )
    db.commit()
    return deduction


@router.post("/deductions/{deduction_id}/remit", response_model=SubscriptionDeductionResponse)
def mark_remitted(
    deduction_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = UnionService(db)
    deduction = svc.mark_remitted(deduction_id)
    db.commit()
    return deduction
