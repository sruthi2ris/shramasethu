from datetime import date, datetime
from pydantic import BaseModel, Field


class WorkerOnboardRequest(BaseModel):
    full_name: str = Field(..., max_length=255)
    phone: str | None = None
    aadhaar_xml: str | None = None
    aadhaar_qr_data: str | None = None
    face_photo_base64: str | None = None
    dob: date | None = None
    gender: str | None = None
    skill_grade: str = "unskilled"
    skill_certifications: str | None = None
    address: str | None = None
    state: str | None = None
    contractor_id: str = Field(...)
    site_id: str = Field(...)
    agreed_rate: float | None = None


class WorkerResponse(BaseModel):
    id: str
    full_name: str
    phone: str | None
    aadhaar_verified: int
    skill_grade: str
    status: str
    uan: str | None
    face_photo_url: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class WorkerLinkRequest(BaseModel):
    worker_id: str = Field(...)
    contractor_id: str = Field(...)
    site_id: str = Field(...)
    agreed_rate: float | None = None


class BlacklistRequest(BaseModel):
    worker_id: str = Field(...)
    employer_id: str = Field(...)
    reason: str = Field(..., min_length=1)


class SkillUpgradeRequest(BaseModel):
    worker_id: str = Field(...)
    new_grade: str = Field(...)
    certification: str | None = None


class BulkOnboardRequest(BaseModel):
    workers: list[WorkerOnboardRequest]


class AadhaarVerifyRequest(BaseModel):
    aadhaar_xml: str | None = None
    aadhaar_qr_data: str | None = None
    face_photo_base64: str | None = None


class BlacklistDisputeRequest(BaseModel):
    worker_id: str = Field(...)
    reason: str = Field(..., min_length=10)


class BlacklistStatusResponse(BaseModel):
    worker_id: str
    is_blacklisted: bool
    reason: str | None
    can_dispute: bool
    dispute_tracking_id: str | None
