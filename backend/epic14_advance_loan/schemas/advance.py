from datetime import datetime
from pydantic import BaseModel, Field


class AdvanceRequestCreate(BaseModel):
    worker_id: str = Field(...)
    contractor_id: str = Field(...)
    amount_requested: float = Field(..., gt=0)


class AdvanceApproveRequest(BaseModel):
    amount_approved: float = Field(...)
    approved: bool = Field(...)
    rejection_reason: str | None = Field(default=None)


class AdvanceDisburseRequest(BaseModel):
    disbursement_method: str = Field(...)


class RepaymentInstallmentItem(BaseModel):
    due_date: datetime
    amount: float


class RepaymentScheduleResponse(BaseModel):
    installments: list[RepaymentInstallmentItem]


class AdvanceRequestResponse(BaseModel):
    id: str
    worker_id: str
    contractor_id: str
    amount_requested: float
    amount_approved: float | None
    status: str
    rejection_reason: str | None
    approved_by: str | None
    approved_at: datetime | None
    disbursed_at: datetime | None
    disbursement_method: str | None
    repayment_percent: float
    total_repayment: float
    repaid_amount: float
    repayment_schedule: str | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RepaymentInstallmentResponse(BaseModel):
    id: str
    advance_id: str
    wage_run_id: str | None
    due_date: datetime
    amount: float
    paid_amount: float
    status: str
    paid_at: datetime | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class WorkerAdvanceEligibilityResponse(BaseModel):
    eligible: bool
    max_advance_amount: float
    accrued_wages: float
    existing_advance_balance: float
    minimum_tenure_days: int
    reason: str | None
