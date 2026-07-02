from datetime import datetime
from pydantic import BaseModel, Field


class FilingGenerateRequest(BaseModel):
    employer_id: str = Field(...)
    filing_type: str = Field(...)
    period_month: int = Field(..., ge=1, le=12)
    period_year: int = Field(..., ge=2020, le=2100)


class FilingSubmitRequest(BaseModel):
    filing_id: str = Field(...)
    reference_number: str | None = None


class FilingResponse(BaseModel):
    id: str
    employer_id: str
    filing_type: str
    filing_subtype: str | None
    period_month: int
    period_year: int
    status: str
    total_amount: float
    worker_count: int
    due_date: datetime | None
    submitted_at: datetime | None
    reference_number: str | None
    error_log: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class FlagCreateRequest(BaseModel):
    employer_id: str | None = None
    contractor_id: str | None = None
    site_id: str | None = None
    flag_type: str = Field(...)
    severity: str = "medium"
    description: str | None = None


class FlagResolveRequest(BaseModel):
    flag_id: str = Field(...)
    resolution_notes: str | None = None


class FlagResponse(BaseModel):
    id: str
    site_id: str | None
    contractor_id: str | None
    employer_id: str | None
    flag_type: str
    severity: str
    description: str | None
    status: str
    resolved_at: datetime | None
    resolved_by: str | None
    resolution_notes: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class ComplianceCheckResponse(BaseModel):
    employer_id: str
    overdue_filings: list[FilingResponse]
    open_flags: list[FlagResponse]
    total_violations: int
    overall_status: str
