from datetime import datetime
from pydantic import BaseModel, Field


class CheckupScheduleRequest(BaseModel):
    worker_id: str = Field(...)
    site_id: str = Field(...)
    scheduled_date: datetime = Field(...)
    checkup_type: str = Field(...)  # annual, pre_employment, role_based
    due_date: datetime | None = Field(default=None)


class CheckupCompleteRequest(BaseModel):
    hospital_name: str = Field(...)
    hospital_id: str | None = Field(default=None)
    doctor_name: str = Field(...)
    report_url: str | None = Field(default=None)
    fit_status: str = Field(...)  # fit, unfit, restricted
    restrictions: str | None = Field(default=None)
    completed_at: datetime | None = Field(default=None)


class CheckupRescheduleRequest(BaseModel):
    scheduled_date: datetime = Field(...)


class CheckupResponse(BaseModel):
    id: str
    worker_id: str
    site_id: str
    scheduled_date: datetime
    checkup_type: str
    status: str
    hospital_name: str | None
    hospital_id: str | None
    doctor_name: str | None
    report_url: str | None
    fit_status: str | None
    restrictions: str | None
    reschedule_count: int
    due_date: datetime | None
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class WorkerFitStatusResponse(BaseModel):
    worker_id: str
    fit_status: str | None
    restrictions: str | None
    last_checkup_date: datetime | None
    checkup_status: str | None
