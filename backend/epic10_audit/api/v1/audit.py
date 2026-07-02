from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.deps import get_current_user
from epic1_core_data_models.models.user import User

from epic10_audit.schemas.audit import (
    AuditLogRequest,
    AuditLogResponse,
    IntegrityReportResponse,
    IntegrityResult,
)
from epic10_audit.services.audit import AuditService
from epic11_analytics.services.export import ExportService

router = APIRouter()


@router.post("/logs", response_model=AuditLogResponse)
def create_audit_log(
    body: AuditLogRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AuditService(db)
    entry = svc.log(
        actor_id=body.actor_id,
        action_type=body.action_type,
        entity_type=body.entity_type,
        entity_id=body.entity_id,
        event_type=body.event_type,
        before_state=body.before_state,
        after_state=body.after_state,
        extra_data=body.extra_data,
        shard_id=body.shard_id,
    )
    db.commit()
    return entry


@router.get("/logs", response_model=list[AuditLogResponse])
def list_audit_logs(
    actor_id: str | None = Query(None),
    entity_type: str | None = Query(None),
    entity_id: str | None = Query(None),
    action_type: str | None = Query(None),
    shard_id: int | None = Query(None),
    skip: int = Query(0),
    limit: int = Query(100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AuditService(db)
    return svc.list(
        actor_id=actor_id,
        entity_type=entity_type,
        entity_id=entity_id,
        action_type=action_type,
        shard_id=shard_id,
        skip=skip,
        limit=limit,
    )


@router.get("/logs/{log_id}", response_model=AuditLogResponse)
def get_audit_log(
    log_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AuditService(db)
    return svc.get(log_id)


@router.post("/verify", response_model=IntegrityResult)
def verify_audit_chain(
    shard_id: int = Query(0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AuditService(db)
    return svc.verify_integrity(shard_id=shard_id)


@router.get("/integrity-report", response_model=IntegrityReportResponse)
def get_integrity_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AuditService(db)
    return svc.integrity_report()


@router.get("/export")
def export_audit_logs(
    format: str = Query("csv", pattern="^(csv|pdf)$"),
    actor_id: str | None = Query(None),
    entity_type: str | None = Query(None),
    entity_id: str | None = Query(None),
    action_type: str | None = Query(None),
    shard_id: int | None = Query(None),
    limit: int = Query(1000, le=10000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AuditService(db)
    logs = svc.list(
        actor_id=actor_id,
        entity_type=entity_type,
        entity_id=entity_id,
        action_type=action_type,
        shard_id=shard_id,
        skip=0,
        limit=limit,
    )
    if format == "csv":
        content = ExportService.audit_logs_csv(logs)
        media = "text/csv"
    else:
        content = ExportService.audit_logs_pdf(logs)
        media = "application/pdf"
    return Response(
        content=content,
        media_type=media,
        headers={"Content-Disposition": f'attachment; filename="audit_logs.{format}"'},
    )
