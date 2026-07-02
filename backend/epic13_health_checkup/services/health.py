from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session

from epic1_core_data_models.core.exceptions import NotFound, BusinessRuleViolation
from epic1_core_data_models.models.health_checkup import HealthCheckup
from epic1_core_data_models.models.worker import Worker


class HealthService:
    def __init__(self, db: Session):
        self.db = db

    def schedule(
        self,
        worker_id: str,
        site_id: str,
        scheduled_date: datetime,
        checkup_type: str,
        due_date: datetime | None = None,
    ) -> HealthCheckup:
        worker = self.db.query(Worker).filter(Worker.id == worker_id).first()
        if not worker:
            raise NotFound("Worker not found")

        checkup = HealthCheckup(
            worker_id=worker_id,
            site_id=site_id,
            scheduled_date=scheduled_date,
            checkup_type=checkup_type,
            status="scheduled",
            due_date=due_date,
        )

        self.db.add(checkup)
        self.db.flush()
        return checkup

    def complete_checkup(
        self,
        checkup_id: str,
        hospital_name: str,
        hospital_id: str | None = None,
        doctor_name: str | None = None,
        report_url: str | None = None,
        fit_status: str | None = None,
        restrictions: str | None = None,
    ) -> HealthCheckup:
        checkup = self.get(checkup_id)
        if checkup.status == "completed":
            raise BusinessRuleViolation("Checkup has already been completed")
        if checkup.status == "cancelled":
            raise BusinessRuleViolation("Cannot complete a cancelled checkup")

        checkup.status = "completed"
        checkup.hospital_name = hospital_name
        checkup.hospital_id = hospital_id
        checkup.doctor_name = doctor_name
        checkup.report_url = report_url
        checkup.fit_status = fit_status
        checkup.restrictions = restrictions
        checkup.completed_at = datetime.now(timezone.utc)

        self.db.flush()
        return checkup

    def reschedule(self, checkup_id: str, new_date: datetime) -> HealthCheckup:
        checkup = self.get(checkup_id)
        if checkup.status == "completed":
            raise BusinessRuleViolation("Cannot reschedule a completed checkup")
        if checkup.status == "cancelled":
            raise BusinessRuleViolation("Cannot reschedule a cancelled checkup")

        checkup.reschedule_count = (checkup.reschedule_count or 0) + 1
        if checkup.reschedule_count > 2:
            raise BusinessRuleViolation("requires supervisor approval")

        checkup.scheduled_date = new_date
        checkup.status = "scheduled"

        self.db.flush()
        return checkup

    def get_worker_fit_status(self, worker_id: str) -> dict:
        worker = self.db.query(Worker).filter(Worker.id == worker_id).first()
        if not worker:
            raise NotFound("Worker not found")

        latest = (
            self.db.query(HealthCheckup)
            .filter(
                HealthCheckup.worker_id == worker_id,
                HealthCheckup.status == "completed",
            )
            .order_by(HealthCheckup.completed_at.desc())
            .first()
        )

        if not latest:
            return {
                "worker_id": worker_id,
                "fit_status": None,
                "restrictions": None,
                "last_checkup_date": None,
                "checkup_status": None,
            }

        return {
            "worker_id": worker_id,
            "fit_status": latest.fit_status,
            "restrictions": latest.restrictions,
            "last_checkup_date": latest.completed_at,
            "checkup_status": latest.status,
        }

    def list_by_worker(
        self,
        worker_id: str,
        skip: int = 0,
        limit: int = 100,
    ) -> list[HealthCheckup]:
        worker = self.db.query(Worker).filter(Worker.id == worker_id).first()
        if not worker:
            raise NotFound("Worker not found")

        return (
            self.db.query(HealthCheckup)
            .filter(HealthCheckup.worker_id == worker_id)
            .order_by(HealthCheckup.scheduled_date.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def list_due(
        self,
        site_id: str,
        days_ahead: int = 30,
    ) -> list[dict]:
        now = datetime.now(timezone.utc)
        end = now + timedelta(days=days_ahead)

        checkups = (
            self.db.query(HealthCheckup)
            .filter(
                HealthCheckup.site_id == site_id,
                HealthCheckup.status.in_(["scheduled"]),
            )
            .all()
        )

        result = []
        for c in checkups:
            due = c.due_date or c.scheduled_date
            status_tag = "green"
            if due < now:
                status_tag = "red"
            elif due <= end:
                status_tag = "amber"

            result.append({
                "id": c.id,
                "worker_id": c.worker_id,
                "site_id": c.site_id,
                "scheduled_date": c.scheduled_date,
                "due_date": c.due_date,
                "checkup_type": c.checkup_type,
                "status": c.status,
                "due_status": status_tag,
                "days_remaining": (due - now).days if due > now else 0,
                "reschedule_count": c.reschedule_count,
            })

        return result

    def get(self, checkup_id: str) -> HealthCheckup:
        checkup = (
            self.db.query(HealthCheckup)
            .filter(HealthCheckup.id == checkup_id)
            .first()
        )
        if not checkup:
            raise NotFound("Health checkup not found")
        return checkup

    def list(
        self,
        site_id: str | None = None,
        worker_id: str | None = None,
        status: str | None = None,
        checkup_type: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[HealthCheckup]:
        q = self.db.query(HealthCheckup)
        if site_id:
            q = q.filter(HealthCheckup.site_id == site_id)
        if worker_id:
            q = q.filter(HealthCheckup.worker_id == worker_id)
        if status:
            q = q.filter(HealthCheckup.status == status)
        if checkup_type:
            q = q.filter(HealthCheckup.checkup_type == checkup_type)

        return q.order_by(HealthCheckup.scheduled_date.desc()).offset(skip).limit(limit).all()
