from datetime import datetime, timezone, timedelta

from sqlalchemy.orm import Session, joinedload

from epic1_core_data_models.core.exceptions import NotFound, BusinessRuleViolation
from epic1_core_data_models.models.base import generate_id
from epic1_core_data_models.models.grievance import Grievance, GrievanceStage

_STAGE_ORDER = ["contractor", "employer", "labour_office", "court"]
_STAGE_DEADLINE_HOURS = 72


class GrievanceService:
    def __init__(self, db: Session):
        self.db = db

    def file(
        self,
        worker_id: str,
        category: str,
        description: str,
        attachment_urls: str | None = None,
        is_anonymous: bool = False,
    ) -> Grievance:
        tracking_id = generate_id("GD_", 8)
        now = datetime.now(timezone.utc)
        deadline = now + timedelta(hours=_STAGE_DEADLINE_HOURS)

        grievance = Grievance(
            worker_id=worker_id,
            category=category,
            description=description,
            attachment_urls=attachment_urls,
            is_anonymous=1 if is_anonymous else 0,
            tracking_id=tracking_id,
            current_stage="contractor",
            status="open",
            stage_deadline=deadline,
        )
        self.db.add(grievance)
        self.db.flush()

        stage = GrievanceStage(
            grievance_id=grievance.id,
            stage_name="contractor",
            status="pending",
            entered_at=now,
            deadline=deadline,
            escalated_by="system",
        )
        self.db.add(stage)
        self.db.flush()
        return grievance

    def get(self, grievance_id: str) -> Grievance:
        g = self.db.query(Grievance).options(
            joinedload(Grievance.stages)
        ).filter(Grievance.id == grievance_id).first()
        if not g:
            raise NotFound("Grievance not found")
        return g

    def get_by_tracking(self, tracking_id: str) -> Grievance:
        g = self.db.query(Grievance).options(
            joinedload(Grievance.stages)
        ).filter(Grievance.tracking_id == tracking_id).first()
        if not g:
            raise NotFound("Grievance not found")
        return g

    def resolve(self, grievance_id: str, resolution_notes: str) -> Grievance:
        g = self._get_active(grievance_id)
        now = datetime.now(timezone.utc)

        active_stage = self.db.query(GrievanceStage).filter(
            GrievanceStage.grievance_id == grievance_id,
            GrievanceStage.stage_name == g.current_stage,
            GrievanceStage.status == "pending",
        ).first()
        if active_stage:
            active_stage.status = "resolved"
            active_stage.resolved_at = now
            active_stage.resolution = resolution_notes

        g.status = "resolved"
        g.resolved_at = now
        g.resolution_notes = resolution_notes
        self.db.flush()
        return g

    def escalate(self, grievance_id: str, reason: str | None = None) -> Grievance:
        g = self._get_active(grievance_id)
        current_idx = _STAGE_ORDER.index(g.current_stage)

        if current_idx >= len(_STAGE_ORDER) - 1:
            raise BusinessRuleViolation("Grievance is at the final stage, cannot escalate further")

        now = datetime.now(timezone.utc)
        next_stage = _STAGE_ORDER[current_idx + 1]
        deadline = now + timedelta(hours=_STAGE_DEADLINE_HOURS)

        active_stage = self.db.query(GrievanceStage).filter(
            GrievanceStage.grievance_id == grievance_id,
            GrievanceStage.stage_name == g.current_stage,
            GrievanceStage.status == "pending",
        ).first()
        if active_stage:
            active_stage.status = "escalated"
            active_stage.resolved_at = now
            active_stage.resolution = reason or "Escalated to next stage"

        g.current_stage = next_stage
        g.stage_deadline = deadline

        new_stage = GrievanceStage(
            grievance_id=grievance_id,
            stage_name=next_stage,
            status="pending",
            entered_at=now,
            deadline=deadline,
            escalated_by="system",
        )
        self.db.add(new_stage)
        self.db.flush()
        return g

    def assign(self, grievance_id: str, assigned_to: str) -> Grievance:
        g = self._get_active(grievance_id)
        g.assigned_to = assigned_to

        active_stage = self.db.query(GrievanceStage).filter(
            GrievanceStage.grievance_id == grievance_id,
            GrievanceStage.stage_name == g.current_stage,
            GrievanceStage.status == "pending",
        ).first()
        if active_stage:
            active_stage.assigned_to = assigned_to

        self.db.flush()
        return g

    def list(
        self,
        worker_id: str | None = None,
        status: str | None = None,
        category: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ):
        q = self.db.query(Grievance)
        if worker_id:
            q = q.filter(Grievance.worker_id == worker_id)
        if status:
            q = q.filter(Grievance.status == status)
        if category:
            q = q.filter(Grievance.category == category)
        return q.order_by(Grievance.created_at.desc()).offset(skip).limit(limit).all()

    def check_overdue(self) -> list[Grievance]:
        now = datetime.now(timezone.utc)
        overdue = self.db.query(Grievance).filter(
            Grievance.status == "open",
            Grievance.stage_deadline < now,
        ).all()

        escalated = []
        for g in overdue:
            try:
                self.escalate(g.id, "Auto-escalated: deadline expired")
                escalated.append(g)
            except BusinessRuleViolation:
                g.status = "escalated_lr"
                self.db.flush()
                escalated.append(g)
        return escalated

    def summary(self, worker_id: str | None = None) -> dict:
        q = self.db.query(Grievance)
        if worker_id:
            q = q.filter(Grievance.worker_id == worker_id)

        all_g = q.all()
        now = datetime.now(timezone.utc)
        total = len(all_g)
        open_c = sum(1 for g in all_g if g.status == "open")
        escalated_c = sum(1 for g in all_g if g.status in ("escalated", "escalated_lr"))
        resolved_c = sum(1 for g in all_g if g.status == "resolved")
        overdue_c = sum(1 for g in all_g if g.status == "open" and g.stage_deadline and g.stage_deadline < now)

        return {
            "total": total,
            "open": open_c,
            "escalated": escalated_c,
            "resolved": resolved_c,
            "overdue": overdue_c,
        }

    def _get_active(self, grievance_id: str) -> Grievance:
        g = self.db.query(Grievance).filter(Grievance.id == grievance_id).first()
        if not g:
            raise NotFound("Grievance not found")
        if g.status == "resolved":
            raise BusinessRuleViolation("Grievance is already resolved")
        return g
