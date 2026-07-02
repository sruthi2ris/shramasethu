from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session

from epic1_core_data_models.core.exceptions import NotFound, BusinessRuleViolation
from epic1_core_data_models.models.base import generate_id
from epic1_core_data_models.models.incident import Incident
from epic1_core_data_models.models.site import Site
from epic1_core_data_models.models.worker import Worker


class IncidentService:
    def __init__(self, db: Session):
        self.db = db

    def report(
        self,
        site_id: str,
        category: str,
        description: str | None = None,
        photo_urls: str | None = None,
        latitude: str | None = None,
        longitude: str | None = None,
        incident_datetime: datetime | None = None,
        reported_by: str | None = None,
        is_emergency: int = 0,
    ) -> Incident:
        # Validate site exists
        site = self.db.query(Site).filter(Site.id == site_id).first()
        if not site:
            raise NotFound("Site not found")

        # Validate worker exists if reported_by is provided
        if reported_by:
            worker = self.db.query(Worker).filter(Worker.id == reported_by).first()
            if not worker:
                raise NotFound("Worker not found")

        # Auto-classify severity based on category and description keywords
        desc_lower = (description or "").lower()
        critical_keywords = [
            "fatality", "fatal", "hospitalization", "hospitalized",
            "collapse", "death", "die", "injury", "sever", "severe"
        ]
        moderate_keywords = [
            "damage", "spill", "hazard", "breach", "leak"
        ]

        if category.lower() in ("fire", "chemical_spill", "injury"):
            severity = "critical"
        elif any(kw in desc_lower for kw in critical_keywords):
            severity = "critical"
        elif category.lower() in ("property_damage", "hazard", "security_breach"):
            severity = "moderate"
        elif any(kw in desc_lower for kw in moderate_keywords):
            severity = "moderate"
        else:
            severity = "minor"

        # Auto-classify emergency
        final_is_emergency = 0
        if is_emergency == 1 or severity == "critical" or category.lower() == "fire":
            final_is_emergency = 1

        # Timestamps for notifications
        now = datetime.now(timezone.utc)
        reported_to_p1_at = now if final_is_emergency == 1 else None
        reported_to_p4_at = now if final_is_emergency == 1 else None

        # Auto-trigger insurance claim if category is injury/accident or severity is critical
        insurance_claim_filed = 0
        insurance_claim_id = None
        insurance_claim_status = None
        insurance_filed_at = None

        if category.lower() in ("injury", "accident") or severity == "critical":
            insurance_claim_filed = 1
            insurance_claim_id = generate_id("CLM_", 8)
            insurance_claim_status = "filed"
            insurance_filed_at = now

        incident = Incident(
            site_id=site_id,
            reported_by=reported_by,
            category=category,
            severity=severity,
            description=description,
            photo_urls=photo_urls,
            latitude=latitude,
            longitude=longitude,
            incident_datetime=incident_datetime or now,
            is_emergency=final_is_emergency,
            status="reported",
            reported_to_p1_at=reported_to_p1_at,
            reported_to_p4_at=reported_to_p4_at,
            insurance_claim_filed=insurance_claim_filed,
            insurance_claim_id=insurance_claim_id,
            insurance_claim_status=insurance_claim_status,
            insurance_filed_at=insurance_filed_at,
        )

        self.db.add(incident)
        self.db.flush()
        return incident

    def get(self, incident_id: str) -> Incident:
        incident = self.db.query(Incident).filter(Incident.id == incident_id).first()
        if not incident:
            raise NotFound("Incident not found")
        return incident

    def assign_officer(self, incident_id: str, safety_officer_assigned: str) -> Incident:
        incident = self.get(incident_id)
        if incident.status == "investigated":
            raise BusinessRuleViolation("Incident investigation has already been completed")

        incident.safety_officer_assigned = safety_officer_assigned
        incident.investigation_deadline = datetime.now(timezone.utc) + timedelta(days=7)
        incident.status = "assigned"

        self.db.flush()
        return incident

    def complete_investigation(
        self,
        incident_id: str,
        root_cause: str,
        corrective_actions: str,
        preventive_measures: str,
    ) -> Incident:
        incident = self.get(incident_id)
        if incident.status == "investigated":
            raise BusinessRuleViolation("Incident investigation has already been completed")

        incident.root_cause = root_cause
        incident.corrective_actions = corrective_actions
        incident.preventive_measures = preventive_measures
        incident.investigation_completed_at = datetime.now(timezone.utc)
        incident.status = "investigated"

        self.db.flush()
        return incident

    def update_claim(self, incident_id: str, claim_id: str, status: str) -> Incident:
        incident = self.get(incident_id)
        
        incident.insurance_claim_id = claim_id
        incident.insurance_claim_status = status
        
        if incident.insurance_claim_filed == 0:
            incident.insurance_claim_filed = 1
            incident.insurance_filed_at = datetime.now(timezone.utc)

        self.db.flush()
        return incident

    def list(
        self,
        site_id: str | None = None,
        reported_by: str | None = None,
        category: str | None = None,
        severity: str | None = None,
        status: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Incident]:
        q = self.db.query(Incident)
        if site_id:
            q = q.filter(Incident.site_id == site_id)
        if reported_by:
            q = q.filter(Incident.reported_by == reported_by)
        if category:
            q = q.filter(Incident.category == category)
        if severity:
            q = q.filter(Incident.severity == severity)
        if status:
            q = q.filter(Incident.status == status)

        return q.order_by(Incident.created_at.desc()).offset(skip).limit(limit).all()

    def summary(self, site_id: str | None = None) -> dict:
        q = self.db.query(Incident)
        if site_id:
            q = q.filter(Incident.site_id == site_id)

        all_incidents = q.all()
        
        total = len(all_incidents)
        reported = sum(1 for inc in all_incidents if inc.status == "reported")
        assigned = sum(1 for inc in all_incidents if inc.status == "assigned")
        investigated = sum(1 for inc in all_incidents if inc.status == "investigated")
        emergency_count = sum(1 for inc in all_incidents if inc.is_emergency == 1)
        claims_filed = sum(1 for inc in all_incidents if inc.insurance_claim_filed == 1)

        return {
            "total": total,
            "reported": reported,
            "assigned": assigned,
            "investigated": investigated,
            "emergency_count": emergency_count,
            "claims_filed": claims_filed,
        }
