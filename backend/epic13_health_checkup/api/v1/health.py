from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.deps import get_current_user
from epic1_core_data_models.models.user import User

from epic13_health_checkup.schemas.health import (
    CheckupScheduleRequest,
    CheckupCompleteRequest,
    CheckupRescheduleRequest,
    CheckupResponse,
    WorkerFitStatusResponse,
)
from epic13_health_checkup.services.health import HealthService

router = APIRouter()


@router.post("/checkups", response_model=CheckupResponse)
def schedule_checkup(
    body: CheckupScheduleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = HealthService(db)
    checkup = svc.schedule(
        worker_id=body.worker_id,
        site_id=body.site_id,
        scheduled_date=body.scheduled_date,
        checkup_type=body.checkup_type,
        due_date=body.due_date,
    )
    db.commit()
    return checkup


@router.get("/checkups", response_model=list[CheckupResponse])
def list_checkups(
    site_id: str | None = Query(None),
    worker_id: str | None = Query(None),
    status: str | None = Query(None),
    checkup_type: str | None = Query(None),
    skip: int = Query(0),
    limit: int = Query(100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = HealthService(db)
    return svc.list(
        site_id=site_id,
        worker_id=worker_id,
        status=status,
        checkup_type=checkup_type,
        skip=skip,
        limit=limit,
    )


@router.get("/checkups/{checkup_id}", response_model=CheckupResponse)
def get_checkup(
    checkup_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = HealthService(db)
    return svc.get(checkup_id)


@router.put("/checkups/{checkup_id}/complete", response_model=CheckupResponse)
def complete_checkup(
    checkup_id: str,
    body: CheckupCompleteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = HealthService(db)
    checkup = svc.complete_checkup(
        checkup_id=checkup_id,
        hospital_name=body.hospital_name,
        hospital_id=body.hospital_id,
        doctor_name=body.doctor_name,
        report_url=body.report_url,
        fit_status=body.fit_status,
        restrictions=body.restrictions,
    )
    db.commit()
    return checkup


@router.post("/checkups/{checkup_id}/reschedule", response_model=CheckupResponse)
def reschedule_checkup(
    checkup_id: str,
    body: CheckupRescheduleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = HealthService(db)
    checkup = svc.reschedule(checkup_id, body.scheduled_date)
    db.commit()
    return checkup


@router.get("/workers/{worker_id}/fit-status", response_model=WorkerFitStatusResponse)
def get_worker_fit_status(
    worker_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = HealthService(db)
    return svc.get_worker_fit_status(worker_id)
