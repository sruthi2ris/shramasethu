from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.deps import get_current_user
from epic1_core_data_models.models.user import User

from epic8_incident.schemas.incident import (
    IncidentReportRequest, IncidentAssignRequest,
    IncidentInvestigateRequest, IncidentClaimRequest,
    IncidentResponse, IncidentSummaryResponse,
)
from epic8_incident.services.incident import IncidentService

router = APIRouter()


@router.post("", response_model=IncidentResponse)
def report_incident(
    body: IncidentReportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = IncidentService(db)
    incident = svc.report(
        site_id=body.site_id,
        reported_by=body.reported_by,
        category=body.category,
        description=body.description,
        photo_urls=body.photo_urls,
        latitude=body.latitude,
        longitude=body.longitude,
        incident_datetime=body.incident_datetime,
        is_emergency=body.is_emergency or 0,
    )
    db.commit()
    return incident


@router.get("/summary", response_model=IncidentSummaryResponse)
def get_incident_summary(
    site_id: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = IncidentService(db)
    return svc.summary(site_id=site_id)


@router.get("/{incident_id}", response_model=IncidentResponse)
def get_incident(
    incident_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = IncidentService(db)
    return svc.get(incident_id)


@router.post("/{incident_id}/assign", response_model=IncidentResponse)
def assign_incident(
    incident_id: str,
    body: IncidentAssignRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = IncidentService(db)
    incident = svc.assign_officer(incident_id, body.assigned_to)
    db.commit()
    return incident


@router.post("/{incident_id}/investigate", response_model=IncidentResponse)
def investigate_incident(
    incident_id: str,
    body: IncidentInvestigateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = IncidentService(db)
    incident = svc.complete_investigation(
        incident_id=incident_id,
        root_cause=body.root_cause,
        corrective_actions=body.corrective_actions,
        preventive_measures=body.preventive_measures,
    )
    db.commit()
    return incident


@router.post("/{incident_id}/claim", response_model=IncidentResponse)
def claim_incident(
    incident_id: str,
    body: IncidentClaimRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = IncidentService(db)
    incident = svc.update_claim(
        incident_id=incident_id,
        claim_id=body.insurance_claim_id,
        status=body.insurance_claim_status,
    )
    db.commit()
    return incident


@router.get("", response_model=list[IncidentResponse])
def list_incidents(
    site_id: str | None = Query(None),
    reported_by: str | None = Query(None),
    category: str | None = Query(None),
    severity: str | None = Query(None),
    status: str | None = Query(None),
    skip: int = Query(0),
    limit: int = Query(100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = IncidentService(db)
    return svc.list(
        site_id=site_id,
        reported_by=reported_by,
        category=category,
        severity=severity,
        status=status,
        skip=skip,
        limit=limit,
    )
