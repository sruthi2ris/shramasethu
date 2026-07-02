from datetime import datetime
from pydantic import BaseModel, Field


class UnionCreateRequest(BaseModel):
    name: str = Field(...)
    registration_number: str | None = Field(default=None)
    address: str | None = Field(default=None)
    bank_account: str | None = Field(default=None)
    bank_ifsc: str | None = Field(default=None)
    contact_phone: str | None = Field(default=None)
    contact_email: str | None = Field(default=None)


class UnionMembershipCreateRequest(BaseModel):
    union_id: str = Field(...)
    worker_id: str = Field(...)
    subscription_amount: float | None = Field(default=0.0)
    subscription_frequency: str | None = Field(default="monthly")
    cba_coverage_scope: str | None = Field(default=None)


class CBACreateRequest(BaseModel):
    union_id: str = Field(...)
    name: str = Field(...)
    effective_from: datetime = Field(...)
    effective_to: datetime | None = Field(default=None)
    minimum_wage_floor: float | None = Field(default=None)
    overtime_premium_percent: float | None = Field(default=None)
    working_hours_limit: int | None = Field(default=None)
    safety_conditions: str | None = Field(default=None)


class SubscriptionDeductionRequest(BaseModel):
    membership_id: str = Field(...)
    wage_run_id: str | None = Field(default=None)
    amount: float = Field(...)


class UnionResponse(BaseModel):
    id: str
    name: str
    registration_number: str | None
    address: str | None
    bank_account: str | None
    bank_ifsc: str | None
    contact_phone: str | None
    contact_email: str | None
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UnionMembershipResponse(BaseModel):
    id: str
    union_id: str
    worker_id: str
    membership_start_date: datetime
    subscription_amount: float
    subscription_frequency: str
    cba_coverage_scope: str | None
    status: str
    cancelled_at: datetime | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CBAResponse(BaseModel):
    id: str
    union_id: str
    name: str
    effective_from: datetime
    effective_to: datetime | None
    minimum_wage_floor: float | None
    overtime_premium_percent: float | None
    working_hours_limit: int | None
    safety_conditions: str | None
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SubscriptionDeductionResponse(BaseModel):
    id: str
    membership_id: str
    wage_run_id: str | None
    amount: float
    deducted_at: datetime | None
    remitted: bool
    remitted_at: datetime | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CBAEnforcementResponse(BaseModel):
    cba_name: str | None
    cba_effective: bool
    minimum_wage_floor: float | None
    overtime_premium_percent: float | None
    highest_applicable_rate: float | None
    terms_active: bool
