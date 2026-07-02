from datetime import datetime, timezone

from sqlalchemy.orm import Session

from epic1_core_data_models.core.exceptions import NotFound, BusinessRuleViolation
from epic1_core_data_models.models.attendance import Shift
from epic1_core_data_models.models.worker import Worker
from epic1_core_data_models.models.site import Site
from epic1_core_data_models.config import settings


class AttendanceService:
    def __init__(self, db: Session):
        self.db = db

    def checkin(
        self,
        worker_id: str,
        site_id: str,
        contractor_id: str,
        scheduled_start: datetime | None = None,
        scheduled_end: datetime | None = None,
        break_minutes: int = 0,
        checkin_method: str = "app_qr",
        checkin_gps_lat: str | None = None,
        checkin_gps_lng: str | None = None,
        face_confidence_score: float | None = None,
        liveness_score: float | None = None,
        device_fingerprint: str | None = None,
        is_offline: bool = False,
        offline_hash: str | None = None,
    ) -> Shift:
        worker = self.db.query(Worker).filter(Worker.id == worker_id).first()
        if not worker:
            raise NotFound("Worker not found")
        if worker.status == "blacklisted":
            raise BusinessRuleViolation("Blacklisted workers cannot check in")

        active = self.db.query(Shift).filter(
            Shift.worker_id == worker_id,
            Shift.checkin_at.isnot(None),
            Shift.checkout_at.is_(None),
            Shift.status == "active",
        ).first()
        if active:
            raise BusinessRuleViolation(
                f"Worker already checked in (shift: {active.id}). Check out first."
            )

        now = datetime.now(timezone.utc)
        shift = Shift(
            worker_id=worker_id,
            site_id=site_id,
            contractor_id=contractor_id,
            scheduled_start=scheduled_start or now,
            scheduled_end=scheduled_end,
            break_minutes=break_minutes,
            checkin_at=now,
            checkin_method=checkin_method,
            checkin_gps_lat=checkin_gps_lat,
            checkin_gps_lng=checkin_gps_lng,
            face_confidence_score=face_confidence_score,
            liveness_score=liveness_score,
            device_fingerprint=device_fingerprint,
            is_offline=1 if is_offline else 0,
            offline_hash=offline_hash,
            sync_status="pending" if is_offline else "synced",
            hours_worked=0.0,
            overtime_hours=0.0,
            status="active",
        )
        self.db.add(shift)
        self.db.flush()
        return shift

    def checkout(
        self,
        shift_id: str,
        checkout_gps_lat: str | None = None,
        checkout_gps_lng: str | None = None,
        notes: str | None = None,
    ) -> Shift:
        shift = self._get_shift(shift_id)
        if shift.checkout_at:
            raise BusinessRuleViolation("Shift already checked out")

        now = datetime.now(timezone.utc)
        shift.checkout_at = now
        shift.checkout_gps_lat = checkout_gps_lat
        shift.checkout_gps_lng = checkout_gps_lng
        shift.notes = notes or shift.notes

        if shift.checkin_at:
            total_seconds = (now - shift.checkin_at).total_seconds()
            hours = max(0.0, round(total_seconds / 3600, 2))
            if shift.actual_break_minutes:
                hours -= shift.actual_break_minutes / 60
            shift.hours_worked = max(0.0, round(hours, 2))

            threshold = settings.OVERTIME_DAILY_THRESHOLD_BOCW
            if shift.hours_worked > threshold:
                shift.overtime_hours = round(shift.hours_worked - threshold, 2)

        self.db.flush()
        return shift

    def start_break(self, shift_id: str) -> dict:
        shift = self._get_shift(shift_id)
        if shift.checkout_at:
            raise BusinessRuleViolation("Cannot start break after checkout")
        if shift.status == "on_break":
            raise BusinessRuleViolation("Worker is already on break")

        shift.status = "on_break"
        self.db.flush()
        return {"shift_id": shift.id, "break_started_at": datetime.now(timezone.utc)}

    def end_break(self, shift_id: str, actual_break_minutes: int | None = None) -> Shift:
        shift = self._get_shift(shift_id)
        if shift.status != "on_break":
            raise BusinessRuleViolation("Worker is not on break")

        shift.status = "active"
        if actual_break_minutes is not None:
            shift.actual_break_minutes = actual_break_minutes
        self.db.flush()
        return shift

    def waive_break(self, shift_id: str, waive: bool, waive_reason: str | None = None) -> Shift:
        shift = self._get_shift(shift_id)
        shift.break_waived = 1 if waive else 0
        if waive:
            shift.actual_break_minutes = 0
        self.db.flush()
        return shift

    def approve_overtime(self, shift_id: str, approved: bool) -> Shift:
        shift = self._get_shift(shift_id)
        if shift.overtime_hours <= 0:
            raise BusinessRuleViolation("No overtime to approve")
        shift.overtime_approved = 1 if approved else 0
        if approved:
            shift.overtime_approved_at = datetime.now(timezone.utc)
        self.db.flush()
        return shift

    def get_shift(self, shift_id: str) -> Shift:
        return self._get_shift(shift_id)

    def _get_shift(self, shift_id: str) -> Shift:
        shift = self.db.query(Shift).filter(Shift.id == shift_id).first()
        if not shift:
            raise NotFound("Shift not found")
        return shift

    def get_worker_active_shift(self, worker_id: str) -> Shift | None:
        return self.db.query(Shift).filter(
            Shift.worker_id == worker_id,
            Shift.checkin_at.isnot(None),
            Shift.checkout_at.is_(None),
            Shift.status != "cancelled",
        ).first()

    def list_worker_shifts(self, worker_id: str, skip: int = 0, limit: int = 100):
        return (
            self.db.query(Shift)
            .filter(Shift.worker_id == worker_id)
            .order_by(Shift.checkin_at.desc().nullslast())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def list_site_shifts(
        self, site_id: str, date_from: datetime | None = None,
        date_to: datetime | None = None, skip: int = 0, limit: int = 100,
    ):
        q = self.db.query(Shift).filter(Shift.site_id == site_id)
        if date_from:
            q = q.filter(Shift.checkin_at >= date_from)
        if date_to:
            q = q.filter(Shift.checkin_at <= date_to)
        return q.order_by(Shift.checkin_at.desc().nullslast()).offset(skip).limit(limit).all()

    def sync_offline(self, records: list[dict]) -> dict:
        synced = 0
        failed = 0
        details = []

        for r in records:
            try:
                existing = self.db.query(Shift).filter(
                    Shift.offline_hash == r["offline_hash"],
                    Shift.is_offline == 1,
                ).first()
                if existing:
                    details.append({
                        "offline_hash": r["offline_hash"],
                        "status": "duplicate",
                        "shift_id": existing.id,
                    })
                    synced += 1
                    continue

                shift = Shift(
                    worker_id=r["worker_id"],
                    site_id=r["site_id"],
                    contractor_id=r["contractor_id"],
                    scheduled_start=r.get("checkin_at"),
                    checkin_at=r["checkin_at"],
                    checkout_at=r.get("checkout_at"),
                    checkin_method=r.get("checkin_method", "offline_qr"),
                    checkin_gps_lat=r.get("checkin_gps_lat"),
                    checkin_gps_lng=r.get("checkin_gps_lng"),
                    checkout_gps_lat=r.get("checkout_gps_lat"),
                    checkout_gps_lng=r.get("checkout_gps_lng"),
                    break_minutes=r.get("break_minutes", 0),
                    actual_break_minutes=r.get("actual_break_minutes"),
                    device_fingerprint=r.get("device_fingerprint"),
                    is_offline=1,
                    offline_hash=r["offline_hash"],
                    sync_status="synced",
                    status="active",
                )
                self.db.add(shift)
                self.db.flush()
                synced += 1
                details.append({
                    "offline_hash": r["offline_hash"],
                    "status": "synced",
                    "shift_id": shift.id,
                })
            except Exception as e:
                failed += 1
                details.append({
                    "offline_hash": r.get("offline_hash"),
                    "status": "failed",
                    "error": str(e),
                })

        return {"synced": synced, "failed": failed, "details": details}

    def summary(
        self,
        worker_id: str | None = None,
        site_id: str | None = None,
        contractor_id: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> dict:
        q = self.db.query(Shift).filter(Shift.status == "active")
        if worker_id:
            q = q.filter(Shift.worker_id == worker_id)
        if site_id:
            q = q.filter(Shift.site_id == site_id)
        if contractor_id:
            q = q.filter(Shift.contractor_id == contractor_id)
        if start_date:
            q = q.filter(Shift.checkin_at >= start_date)
        if end_date:
            q = q.filter(Shift.checkin_at <= end_date)

        shifts = q.all()
        total_shifts = len(shifts)
        total_hours = sum(s.hours_worked or 0 for s in shifts)
        total_overtime = sum(s.overtime_hours or 0 for s in shifts)
        present = sum(1 for s in shifts if s.checkout_at is not None)
        avg_hours = round(total_hours / present, 2) if present else 0.0

        return {
            "total_shifts": total_shifts,
            "total_hours": round(total_hours, 2),
            "total_overtime": round(total_overtime, 2),
            "present_days": present,
            "absent_days": total_shifts - present,
            "avg_hours_per_day": avg_hours,
        }
