import hashlib
from datetime import date, datetime, timezone

from sqlalchemy.orm import Session

from epic1_core_data_models.core.exceptions import NotFound, Conflict, BusinessRuleViolation
from epic1_core_data_models.models.base import generate_id
from epic1_core_data_models.models.worker import Worker, WorkerContractorLink
from epic1_core_data_models.models.grievance import Grievance


class WorkerOnboardingService:
    def __init__(self, db: Session):
        self.db = db

    def onboard(
        self,
        full_name: str,
        contractor_id: str,
        site_id: str,
        phone: str | None = None,
        aadhaar_xml: str | None = None,
        aadhaar_qr_data: str | None = None,
        face_photo_base64: str | None = None,
        dob: date | None = None,
        gender: str | None = None,
        skill_grade: str = "unskilled",
        skill_certifications: str | None = None,
        address: str | None = None,
        state: str | None = None,
        agreed_rate: float | None = None,
    ) -> Worker:
        aadhaar_hash = None
        aadhaar_verified = 0
        source = aadhaar_xml or aadhaar_qr_data

        if source:
            aadhaar_hash = hashlib.sha256(source.encode()).hexdigest()
            existing = self.db.query(Worker).filter(
                Worker.aadhaar_hash == aadhaar_hash
            ).first()
            if existing:
                if existing.status == "blacklisted":
                    raise BusinessRuleViolation(
                        "Worker is blacklisted and cannot be re-onboarded"
                    )
                self._link_existing(existing, contractor_id, site_id, agreed_rate)
                return existing

            aadhaar_verified = 1

        worker = Worker(
            full_name=full_name,
            phone=phone,
            aadhaar_hash=aadhaar_hash,
            aadhaar_verified=aadhaar_verified,
            face_photo_url=face_photo_base64,
            dob=dob,
            gender=gender,
            skill_grade=skill_grade,
            skill_certifications=skill_certifications,
            address=address,
            state=state,
            status="active",
        )
        self.db.add(worker)
        self.db.flush()

        link = WorkerContractorLink(
            worker_id=worker.id,
            contractor_id=contractor_id,
            site_id=site_id,
            start_date=date.today(),
            agreed_rate=agreed_rate,
            rate_type="daily",
            status="active",
        )
        self.db.add(link)
        self.db.flush()
        return worker

    def _link_existing(
        self,
        worker: Worker,
        contractor_id: str,
        site_id: str,
        agreed_rate: float | None = None,
    ):
        active = self.db.query(WorkerContractorLink).filter(
            WorkerContractorLink.worker_id == worker.id,
            WorkerContractorLink.contractor_id == contractor_id,
            WorkerContractorLink.site_id == site_id,
            WorkerContractorLink.status == "active",
        ).first()
        if not active:
            link = WorkerContractorLink(
                worker_id=worker.id,
                contractor_id=contractor_id,
                site_id=site_id,
                start_date=date.today(),
                agreed_rate=agreed_rate,
                status="active",
            )
            self.db.add(link)
            self.db.flush()

    def get_worker(self, worker_id: str) -> Worker:
        worker = self.db.query(Worker).filter(Worker.id == worker_id).first()
        if not worker:
            raise NotFound("Worker not found")
        return worker

    def blacklist(self, worker_id: str, employer_id: str, reason: str) -> Worker:
        worker = self.get_worker(worker_id)
        worker.status = "blacklisted"
        self.db.flush()
        return worker

    def dispute_blacklist(self, worker_id: str, reason: str) -> Grievance:
        worker = self.get_worker(worker_id)
        if worker.status != "blacklisted":
            raise BusinessRuleViolation("Worker is not blacklisted")

        existing_dispute = self.db.query(Grievance).filter(
            Grievance.worker_id == worker_id,
            Grievance.category == "blacklist_dispute",
            Grievance.status == "open",
        ).first()
        if existing_dispute:
            return existing_dispute

        tracking_id = generate_id("GD_", 8)
        grievance = Grievance(
            worker_id=worker_id,
            category="blacklist_dispute",
            description=reason,
            is_anonymous=0,
            tracking_id=tracking_id,
            current_stage="contractor",
            status="open",
            stage_deadline=datetime.now(timezone.utc),
        )
        self.db.add(grievance)
        self.db.flush()
        return grievance

    def upgrade_skill(self, worker_id: str, new_grade: str) -> Worker:
        valid_grades = ["unskilled", "semi_skilled", "skilled", "highly_skilled"]
        if new_grade not in valid_grades:
            raise BusinessRuleViolation(f"Invalid grade. Must be one of: {valid_grades}")

        worker = self.get_worker(worker_id)
        worker.skill_grade = new_grade
        self.db.flush()
        return worker

    def list_by_contractor(self, contractor_id: str, skip: int = 0, limit: int = 100):
        return (
            self.db.query(Worker)
            .join(WorkerContractorLink)
            .filter(
                WorkerContractorLink.contractor_id == contractor_id,
                WorkerContractorLink.status == "active",
            )
            .offset(skip)
            .limit(limit)
            .all()
        )

    def list_by_site(self, site_id: str, skip: int = 0, limit: int = 100):
        return (
            self.db.query(Worker)
            .join(WorkerContractorLink)
            .filter(
                WorkerContractorLink.site_id == site_id,
                WorkerContractorLink.status == "active",
            )
            .offset(skip)
            .limit(limit)
            .all()
        )

    def search(self, query: str):
        pattern = f"%{query}%"
        return (
            self.db.query(Worker)
            .filter(
                Worker.full_name.ilike(pattern) | Worker.phone.ilike(pattern)
            )
            .limit(20)
            .all()
        )
