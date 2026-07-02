from datetime import datetime
from pydantic import BaseModel, Field


class IncidentReportRequest(BaseModel):
    site_id: str = Field(...)
    reported_by: str | None = Field(default=None)
    category: str = Field(...)  # e.g. injury, property_damage, near_miss, hazard, fire, chemical_spill, security_breach
    description: str | None = Field(default=None)
    photo_urls: str | None = Field(default=None)
    latitude: str | None = Field(default=None)
    longitude: str | None = Field(default=None)
    incident_datetime: datetime = Field(...)
    is_emergency: int | None = Field(default=0)


class IncidentAssignRequest(BaseModel):
    assigned_to: str = Field(...)


class IncidentInvestigateRequest(BaseModel):
    root_cause: str = Field(...)
    corrective_actions: str = Field(...)
    preventive_measures: str = Field(...)


class IncidentClaimRequest(BaseModel):
    insurance_claim_id: str = Field(...)
    insurance_claim_status: str = Field(...)


class IncidentResponse(BaseModel):
    id: str
    site_id: str
    reported_by: str | None
    category: str
    severity: str
    description: str | None
    photo_urls: str | None
    latitude: str | None
    longitude: str | None
    incident_datetime: datetime
    is_emergency: int
    status: str
    reported_to_p1_at: datetime | None
    reported_to_p4_at: datetime | None
    safety_officer_assigned: str | None
    root_cause: str | None
    corrective_actions: str | None
    preventive_measures: str | None
    investigation_deadline: datetime | None
    investigation_completed_at: datetime | None
    insurance_claim_filed: int
    insurance_claim_id: str | None
    insurance_claim_status: str | None
    insurance_filed_at: datetime | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class IncidentSummaryResponse(BaseModel):
    total: int
    reported: int
    assigned: int
    investigated: int
    emergency_count: int
    claims_filed: int
