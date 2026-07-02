from datetime import datetime, timezone
from sqlalchemy.orm import Session, joinedload

from epic1_core_data_models.core.exceptions import NotFound, BusinessRuleViolation, BadRequest
from epic1_core_data_models.models.base import generate_id
from epic1_core_data_models.models.union_cba import Union, UnionMembership, CollectiveBargainingAgreement, SubscriptionDeduction
from epic1_core_data_models.models.worker import Worker


class UnionService:
    def __init__(self, db: Session):
        self.db = db

    def create_union(
        self,
        name: str,
        registration_number: str | None = None,
        address: str | None = None,
        bank_account: str | None = None,
        bank_ifsc: str | None = None,
        contact_phone: str | None = None,
        contact_email: str | None = None,
    ) -> Union:
        union = Union(
            name=name,
            registration_number=registration_number,
            address=address,
            bank_account=bank_account,
            bank_ifsc=bank_ifsc,
            contact_phone=contact_phone,
            contact_email=contact_email,
            status="active",
        )
        self.db.add(union)
        self.db.flush()
        return union

    def get_union(self, union_id: str) -> Union:
        union = self.db.query(Union).filter(Union.id == union_id).first()
        if not union:
            raise NotFound("Union not found")
        return union

    def list_unions(self, skip: int = 0, limit: int = 100) -> list[Union]:
        return self.db.query(Union).order_by(Union.name).offset(skip).limit(limit).all()

    def create_membership(
        self,
        union_id: str,
        worker_id: str,
        subscription_amount: float = 0.0,
        subscription_frequency: str = "monthly",
        cba_coverage_scope: str | None = None,
    ) -> UnionMembership:
        union = self.get_union(union_id)
        if union.status != "active":
            raise BusinessRuleViolation("Union is not active")

        worker = self.db.query(Worker).filter(Worker.id == worker_id).first()
        if not worker:
            raise NotFound("Worker not found")

        existing = (
            self.db.query(UnionMembership)
            .filter(
                UnionMembership.union_id == union_id,
                UnionMembership.worker_id == worker_id,
                UnionMembership.status == "active",
            )
            .first()
        )
        if existing:
            raise BusinessRuleViolation("Worker is already an active member of this union")

        membership = UnionMembership(
            union_id=union_id,
            worker_id=worker_id,
            membership_start_date=datetime.now(timezone.utc),
            subscription_amount=subscription_amount,
            subscription_frequency=subscription_frequency,
            cba_coverage_scope=cba_coverage_scope,
            status="active",
        )
        self.db.add(membership)
        self.db.flush()
        return membership

    def get_membership(self, membership_id: str) -> UnionMembership:
        membership = (
            self.db.query(UnionMembership)
            .options(joinedload(UnionMembership.union), joinedload(UnionMembership.worker))
            .filter(UnionMembership.id == membership_id)
            .first()
        )
        if not membership:
            raise NotFound("Membership not found")
        return membership

    def cancel_membership(self, membership_id: str) -> UnionMembership:
        membership = self.get_membership(membership_id)
        if membership.status == "cancelled":
            raise BusinessRuleViolation("Membership is already cancelled")

        membership.status = "cancelled"
        membership.cancelled_at = datetime.now(timezone.utc)
        self.db.flush()
        return membership

    def list_members(
        self,
        union_id: str,
        status: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[UnionMembership]:
        q = self.db.query(UnionMembership).filter(UnionMembership.union_id == union_id)
        if status:
            q = q.filter(UnionMembership.status == status)
        return q.order_by(UnionMembership.membership_start_date.desc()).offset(skip).limit(limit).all()

    def create_cba(
        self,
        union_id: str,
        name: str,
        effective_from: datetime,
        effective_to: datetime | None = None,
        minimum_wage_floor: float | None = None,
        overtime_premium_percent: float | None = None,
        working_hours_limit: int | None = None,
        safety_conditions: str | None = None,
    ) -> CollectiveBargainingAgreement:
        union = self.get_union(union_id)

        overlapping = (
            self.db.query(CollectiveBargainingAgreement)
            .filter(
                CollectiveBargainingAgreement.union_id == union_id,
                CollectiveBargainingAgreement.status == "active",
            )
            .all()
        )
        for cba in overlapping:
            cba.status = "expired"

        cba = CollectiveBargainingAgreement(
            union_id=union_id,
            name=name,
            effective_from=effective_from,
            effective_to=effective_to,
            minimum_wage_floor=minimum_wage_floor,
            overtime_premium_percent=overtime_premium_percent,
            working_hours_limit=working_hours_limit,
            safety_conditions=safety_conditions,
            status="active",
        )
        self.db.add(cba)
        self.db.flush()
        return cba

    def get_cba(self, cba_id: str) -> CollectiveBargainingAgreement:
        cba = (
            self.db.query(CollectiveBargainingAgreement)
            .options(joinedload(CollectiveBargainingAgreement.union))
            .filter(CollectiveBargainingAgreement.id == cba_id)
            .first()
        )
        if not cba:
            raise NotFound("CBA not found")
        return cba

    def get_active_cba(self, union_id: str) -> CollectiveBargainingAgreement | None:
        return (
            self.db.query(CollectiveBargainingAgreement)
            .filter(
                CollectiveBargainingAgreement.union_id == union_id,
                CollectiveBargainingAgreement.status == "active",
            )
            .first()
        )

    def list_cbas(
        self,
        union_id: str,
        status: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[CollectiveBargainingAgreement]:
        q = self.db.query(CollectiveBargainingAgreement).filter(
            CollectiveBargainingAgreement.union_id == union_id
        )
        if status:
            q = q.filter(CollectiveBargainingAgreement.status == status)
        return q.order_by(CollectiveBargainingAgreement.effective_from.desc()).offset(skip).limit(limit).all()

    def enforce_cba(self, worker_id: str, wage_run_line: dict | None = None) -> dict:
        membership = (
            self.db.query(UnionMembership)
            .filter(
                UnionMembership.worker_id == worker_id,
                UnionMembership.status == "active",
            )
            .first()
        )
        if not membership:
            return {
                "cba_name": None,
                "cba_effective": False,
                "minimum_wage_floor": None,
                "overtime_premium_percent": None,
                "highest_applicable_rate": None,
                "terms_active": False,
            }

        cba = self.get_active_cba(membership.union_id)
        if not cba:
            return {
                "cba_name": None,
                "cba_effective": False,
                "minimum_wage_floor": None,
                "overtime_premium_percent": None,
                "highest_applicable_rate": None,
                "terms_active": True,
            }

        rates = [cba.minimum_wage_floor]
        if wage_run_line:
            agreed_rate = wage_run_line.get("agreed_rate") or wage_run_line.get("rate", 0)
            statutory_min = wage_run_line.get("statutory_minimum_wage", 0)
            rates.extend([agreed_rate, statutory_min])

        filtered = [r for r in rates if r is not None]
        highest_applicable_rate = max(filtered) if filtered else None

        return {
            "cba_name": cba.name,
            "cba_effective": True,
            "minimum_wage_floor": cba.minimum_wage_floor,
            "overtime_premium_percent": cba.overtime_premium_percent,
            "highest_applicable_rate": highest_applicable_rate,
            "terms_active": True,
        }

    def record_deduction(
        self,
        membership_id: str,
        wage_run_id: str | None = None,
        amount: float = 0.0,
    ) -> SubscriptionDeduction:
        membership = self.get_membership(membership_id)
        if membership.status != "active":
            raise BusinessRuleViolation("Cannot deduct from an inactive membership")

        deduction = SubscriptionDeduction(
            membership_id=membership_id,
            wage_run_id=wage_run_id,
            amount=amount,
            deducted_at=datetime.now(timezone.utc),
            remitted=False,
        )
        self.db.add(deduction)
        self.db.flush()
        return deduction

    def mark_remitted(self, deduction_id: str) -> SubscriptionDeduction:
        deduction = (
            self.db.query(SubscriptionDeduction)
            .options(joinedload(SubscriptionDeduction.membership))
            .filter(SubscriptionDeduction.id == deduction_id)
            .first()
        )
        if not deduction:
            raise NotFound("Deduction not found")
        if deduction.remitted:
            raise BusinessRuleViolation("Deduction has already been remitted")

        deduction.remitted = True
        deduction.remitted_at = datetime.now(timezone.utc)
        self.db.flush()
        return deduction

    def list_deductions(
        self,
        membership_id: str,
        remitted: bool | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[SubscriptionDeduction]:
        q = self.db.query(SubscriptionDeduction).filter(
            SubscriptionDeduction.membership_id == membership_id
        )
        if remitted is not None:
            q = q.filter(SubscriptionDeduction.remitted == remitted)
        return q.order_by(SubscriptionDeduction.deducted_at.desc()).offset(skip).limit(limit).all()
