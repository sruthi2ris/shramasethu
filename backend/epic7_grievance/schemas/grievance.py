from datetime import datetime
from pydantic import BaseModel, Field


class GrievanceFileRequest(BaseModel):
    worker_id: str = Field(...)
    category: str = Field(...)
    description: str = Field(..., min_length=10)
    attachment_urls: str | None = None
    is_anonymous: bool = False


class GrievanceResolveRequest(BaseModel):
    grievance_id: str = Field(...)
    resolution_notes: str = Field(..., min_length=10)


class GrievanceEscalateRequest(BaseModel):
    grievance_id: str = Field(...)
    reason: str | None = None


class GrievanceAssignRequest(BaseModel):
    grievance_id: str = Field(...)
    assigned_to: str = Field(...)


class StageResponse(BaseModel):
    id: str
    stage_name: str
    assigned_to: str | None
    deadline: datetime | None
    status: str
    entered_at: datetime
    resolved_at: datetime | None
    resolution: str | None
    escalated_by: str

    class Config:
        from_attributes = True


class GrievanceResponse(BaseModel):
    id: str
    worker_id: str
    category: str
    description: str
    attachment_urls: str | None
    is_anonymous: bool
    tracking_id: str
    current_stage: str
    status: str
    assigned_to: str | None
    stage_deadline: datetime | None
    resolved_at: datetime | None
    resolution_notes: str | None
    created_at: datetime
    stages: list[StageResponse] | None = None

    class Config:
        from_attributes = True


class GrievanceSummaryResponse(BaseModel):
    total: int
    open: int
    escalated: int
    resolved: int
    overdue: int
