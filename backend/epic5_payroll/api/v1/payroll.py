from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.deps import get_current_user
from epic1_core_data_models.models.user import User

from epic5_payroll.schemas.payroll import (
    WageRunCreateRequest, WageRunResponse, WageRunLineResponse,
    WageRunApproveRequest, WageRunDisburseRequest, WageRunCancelRequest,
    WageRunLineUpdateRequest, PayrollSummaryResponse,
)
from epic5_payroll.services.payroll import PayrollService

router = APIRouter()


@router.post("/runs", response_model=WageRunResponse)
def create_wage_run(
    body: WageRunCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = PayrollService(db)
    wr = svc.create_from_attendance(
        contractor_id=body.contractor_id,
        site_id=body.site_id,
        period_start=body.period_start,
        period_end=body.period_end,
        notes=body.notes,
    )
    db.commit()
    return wr


@router.get("/runs/{wage_run_id}", response_model=WageRunResponse)
def get_wage_run(
    wage_run_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = PayrollService(db)
    return svc.get_wage_run(wage_run_id)


@router.get("/runs", response_model=list[WageRunResponse])
def list_wage_runs(
    contractor_id: str | None = Query(None),
    site_id: str | None = Query(None),
    status: str | None = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = PayrollService(db)
    return svc.list_wage_runs(contractor_id, site_id, status, skip, limit)


@router.post("/approve", response_model=WageRunResponse)
def approve_wage_run(
    body: WageRunApproveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = PayrollService(db)
    wr = svc.approve(body.wage_run_id, current_user.id, body.notes)
    db.commit()
    return wr


@router.post("/disburse", response_model=WageRunResponse)
def disburse_wage_run(
    body: WageRunDisburseRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = PayrollService(db)
    wr = svc.disburse(body.wage_run_id)
    db.commit()
    return wr


@router.post("/cancel", response_model=WageRunResponse)
def cancel_wage_run(
    body: WageRunCancelRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = PayrollService(db)
    wr = svc.cancel(body.wage_run_id)
    db.commit()
    return wr


@router.patch("/lines", response_model=WageRunLineResponse)
def update_line(
    body: WageRunLineUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = PayrollService(db)
    line = svc.update_line(
        line_id=body.line_id,
        bonus=body.bonus,
        allowances=body.allowances,
        advance_deduction=body.advance_deduction,
        union_subscription=body.union_subscription,
    )
    db.commit()
    return line


@router.get("/summary", response_model=PayrollSummaryResponse)
def payroll_summary(
    contractor_id: str | None = Query(None),
    site_id: str | None = Query(None),
    status: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = PayrollService(db)
    return svc.summary(contractor_id, site_id, status)
