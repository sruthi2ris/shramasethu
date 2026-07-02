from datetime import datetime
from pydantic import BaseModel, Field


class WageRunCreateRequest(BaseModel):
    contractor_id: str = Field(...)
    site_id: str = Field(...)
    period_start: datetime = Field(...)
    period_end: datetime = Field(...)
    notes: str | None = None


class WageRunLineResponse(BaseModel):
    id: str
    worker_id: str
    total_hours: float
    regular_hours: float
    overtime_hours: float
    agreed_rate: float | None
    applied_rate: float | None
    rate_source: str | None
    gross_wages: float
    epf_employee: float
    eps_employer: float
    epf_employer: float
    esic_employee: float
    esic_employer: float
    tds_192: float
    professional_tax: float
    labour_cess: float
    net_pay: float
    min_wage_floor: float | None
    min_wage_state: str | None

    class Config:
        from_attributes = True


class WageRunResponse(BaseModel):
    id: str
    contractor_id: str
    site_id: str
    period_start: datetime
    period_end: datetime
    status: str
    total_gross: float
    total_net: float
    total_epf: float
    total_esi: float
    total_tds: float
    total_pt: float
    total_cess: float
    total_union_sub: float
    total_advance_deduction: float
    disbursement_initiated_at: datetime | None
    disbursement_completed_at: datetime | None
    sla_deadline: datetime | None
    approved_at: datetime | None
    approved_by: str | None
    notes: str | None
    created_at: datetime
    lines: list[WageRunLineResponse] | None = None

    class Config:
        from_attributes = True


class WageRunApproveRequest(BaseModel):
    wage_run_id: str = Field(...)
    notes: str | None = None


class WageRunDisburseRequest(BaseModel):
    wage_run_id: str = Field(...)


class WageRunCancelRequest(BaseModel):
    wage_run_id: str = Field(...)


class WageRunLineUpdateRequest(BaseModel):
    line_id: str = Field(...)
    bonus: float | None = None
    allowances: float | None = None
    advance_deduction: float | None = None
    union_subscription: float | None = None
    notes: str | None = None


class PayrollSummaryResponse(BaseModel):
    total_wage_runs: int
    total_gross: float
    total_net: float
    total_epf: float
    total_esi: float
    total_tds: float
    total_workers: int
