from datetime import datetime
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.deps import get_current_user
from epic1_core_data_models.models.user import User

from epic4_attendance.schemas.attendance import (
    CheckInRequest, CheckOutRequest, BreakStartRequest, BreakEndRequest,
    BreakWaiveRequest, OvertimeApproveRequest, ShiftResponse,
    OfflineSyncRequest, OfflineSyncResponse,
    AttendanceSummaryRequest, AttendanceSummaryResponse,
)
from epic4_attendance.services.attendance import AttendanceService

router = APIRouter()


@router.post("/checkin", response_model=ShiftResponse)
def checkin(
    body: CheckInRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AttendanceService(db)
    shift = svc.checkin(
        worker_id=body.worker_id,
        site_id=body.site_id,
        contractor_id=body.contractor_id,
        scheduled_start=body.scheduled_start,
        scheduled_end=body.scheduled_end,
        break_minutes=body.break_minutes,
        checkin_method=body.checkin_method,
        checkin_gps_lat=body.checkin_gps_lat,
        checkin_gps_lng=body.checkin_gps_lng,
        device_fingerprint=body.device_fingerprint,
        is_offline=body.is_offline,
        offline_hash=body.offline_hash,
    )
    db.commit()
    return shift


@router.post("/checkout", response_model=ShiftResponse)
def checkout(
    body: CheckOutRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AttendanceService(db)
    shift = svc.checkout(
        shift_id=body.shift_id,
        checkout_gps_lat=body.checkout_gps_lat,
        checkout_gps_lng=body.checkout_gps_lng,
        notes=body.notes,
    )
    db.commit()
    return shift


@router.post("/break/start")
def start_break(
    body: BreakStartRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AttendanceService(db)
    result = svc.start_break(body.shift_id)
    db.commit()
    return result


@router.post("/break/end", response_model=ShiftResponse)
def end_break(
    body: BreakEndRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AttendanceService(db)
    shift = svc.end_break(body.shift_id, body.actual_break_minutes)
    db.commit()
    return shift


@router.post("/break/waive", response_model=ShiftResponse)
def waive_break(
    body: BreakWaiveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AttendanceService(db)
    shift = svc.waive_break(body.shift_id, body.waive, body.waive_reason)
    db.commit()
    return shift


@router.post("/overtime/approve", response_model=ShiftResponse)
def approve_overtime(
    body: OvertimeApproveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AttendanceService(db)
    shift = svc.approve_overtime(body.shift_id, body.approved)
    db.commit()
    return shift


@router.get("/shifts/{shift_id}", response_model=ShiftResponse)
def get_shift(
    shift_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AttendanceService(db)
    return svc.get_shift(shift_id)


@router.get("/active/{worker_id}")
def get_active_shift(
    worker_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AttendanceService(db)
    shift = svc.get_worker_active_shift(worker_id)
    if not shift:
        return {"active": False, "shift": None}
    return {"active": True, "shift": ShiftResponse.model_validate(shift)}


@router.get("/workers/{worker_id}", response_model=list[ShiftResponse])
def list_worker_shifts(
    worker_id: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AttendanceService(db)
    return svc.list_worker_shifts(worker_id, skip, limit)


@router.get("/sites/{site_id}", response_model=list[ShiftResponse])
def list_site_shifts(
    site_id: str,
    date_from: datetime | None = Query(None),
    date_to: datetime | None = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AttendanceService(db)
    return svc.list_site_shifts(site_id, date_from, date_to, skip, limit)


@router.post("/offline-sync", response_model=OfflineSyncResponse)
def sync_offline(
    body: OfflineSyncRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AttendanceService(db)
    result = svc.sync_offline([r.model_dump() for r in body.records])
    db.commit()
    return OfflineSyncResponse(**result)


@router.post("/summary", response_model=AttendanceSummaryResponse)
def attendance_summary(
    body: AttendanceSummaryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AttendanceService(db)
    result = svc.summary(
        worker_id=body.worker_id,
        site_id=body.site_id,
        contractor_id=body.contractor_id,
        start_date=body.start_date,
        end_date=body.end_date,
    )
    return AttendanceSummaryResponse(**result)
