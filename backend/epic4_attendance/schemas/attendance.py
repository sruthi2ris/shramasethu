from datetime import datetime
from pydantic import BaseModel, Field


class CheckInRequest(BaseModel):
    worker_id: str = Field(...)
    site_id: str = Field(...)
    contractor_id: str = Field(...)
    scheduled_start: datetime | None = None
    scheduled_end: datetime | None = None
    break_minutes: int = 0
    checkin_method: str = "app_qr"
    checkin_gps_lat: str | None = None
    checkin_gps_lng: str | None = None
    face_photo_base64: str | None = None
    device_fingerprint: str | None = None
    is_offline: bool = False
    offline_hash: str | None = None


class CheckOutRequest(BaseModel):
    shift_id: str = Field(...)
    checkout_gps_lat: str | None = None
    checkout_gps_lng: str | None = None
    notes: str | None = None


class BreakStartRequest(BaseModel):
    shift_id: str = Field(...)


class BreakEndRequest(BaseModel):
    shift_id: str = Field(...)
    actual_break_minutes: int | None = None


class BreakWaiveRequest(BaseModel):
    shift_id: str = Field(...)
    waive: bool = Field(...)
    waive_reason: str | None = None


class OvertimeApproveRequest(BaseModel):
    shift_id: str = Field(...)
    approved: bool = Field(...)
    notes: str | None = None


class ShiftResponse(BaseModel):
    id: str
    worker_id: str
    site_id: str
    contractor_id: str
    scheduled_start: datetime | None
    scheduled_end: datetime | None
    break_minutes: int
    checkin_at: datetime | None
    checkout_at: datetime | None
    checkin_method: str
    checkin_gps_lat: str | None
    checkin_gps_lng: str | None
    hours_worked: float
    overtime_hours: float
    overtime_approved: bool
    actual_break_minutes: int | None
    status: str
    sync_status: str
    notes: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class OfflineSyncItem(BaseModel):
    worker_id: str = Field(...)
    site_id: str = Field(...)
    contractor_id: str = Field(...)
    checkin_at: datetime = Field(...)
    checkout_at: datetime | None = None
    checkin_method: str = "offline_qr"
    checkin_gps_lat: str | None = None
    checkin_gps_lng: str | None = None
    checkout_gps_lat: str | None = None
    checkout_gps_lng: str | None = None
    break_minutes: int = 0
    actual_break_minutes: int | None = None
    device_fingerprint: str | None = None
    offline_hash: str = Field(...)


class OfflineSyncRequest(BaseModel):
    records: list[OfflineSyncItem]


class OfflineSyncResponse(BaseModel):
    synced: int
    failed: int
    details: list[dict]


class AttendanceSummaryRequest(BaseModel):
    worker_id: str | None = None
    site_id: str | None = None
    contractor_id: str | None = None
    start_date: datetime
    end_date: datetime


class AttendanceSummaryResponse(BaseModel):
    total_shifts: int
    total_hours: float
    total_overtime: float
    present_days: int
    absent_days: int
    avg_hours_per_day: float
