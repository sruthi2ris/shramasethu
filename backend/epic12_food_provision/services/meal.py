from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session

from epic1_core_data_models.core.exceptions import NotFound, BusinessRuleViolation
from epic1_core_data_models.models.base import generate_id
from epic1_core_data_models.models.food_provision import MealPlan, MealPreference, MealDelivery, MealReceipt
from epic1_core_data_models.models.site import Site
from epic1_core_data_models.models.worker import Worker


class MealService:
    def __init__(self, db: Session):
        self.db = db

    def create_plan(
        self,
        site_id: str,
        meal_date: datetime,
        meal_type: str,
        planned_veg: int = 0,
        planned_nonveg: int = 0,
        meal_time: datetime | None = None,
        vendor_name: str | None = None,
        vendor_contact: str | None = None,
    ) -> MealPlan:
        site = self.db.query(Site).filter(Site.id == site_id).first()
        if not site:
            raise NotFound("Site not found")

        plan = MealPlan(
            site_id=site_id,
            meal_date=meal_date,
            meal_type=meal_type,
            planned_veg=planned_veg,
            planned_nonveg=planned_nonveg,
            meal_time=meal_time,
            vendor_name=vendor_name,
            vendor_contact=vendor_contact,
            status="planned",
        )

        self.db.add(plan)
        self.db.flush()
        return plan

    def get_plan(self, meal_plan_id: str) -> MealPlan:
        plan = self.db.query(MealPlan).filter(MealPlan.id == meal_plan_id).first()
        if not plan:
            raise NotFound("Meal plan not found")
        return plan

    def list_plans(
        self,
        site_id: str | None = None,
        status: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[MealPlan]:
        q = self.db.query(MealPlan)
        if site_id:
            q = q.filter(MealPlan.site_id == site_id)
        if status:
            q = q.filter(MealPlan.status == status)

        return q.order_by(MealPlan.meal_date.desc()).offset(skip).limit(limit).all()

    def _recalculate_confirmed_counts(self, meal_plan_id: str) -> None:
        veg_count = (
            self.db.query(MealPreference)
            .filter(
                MealPreference.meal_plan_id == meal_plan_id,
                MealPreference.preference == "veg",
            )
            .count()
        )
        nonveg_count = (
            self.db.query(MealPreference)
            .filter(
                MealPreference.meal_plan_id == meal_plan_id,
                MealPreference.preference == "nonveg",
            )
            .count()
        )

        plan = self.get_plan(meal_plan_id)
        plan.confirmed_veg = veg_count
        plan.confirmed_nonveg = nonveg_count
        self.db.flush()

    def set_preferences(
        self,
        meal_plan_id: str,
        worker_id: str,
        preference: str,
    ) -> MealPreference:
        plan = self.get_plan(meal_plan_id)
        if plan.status not in ("planned", "confirmed"):
            raise BusinessRuleViolation(
                "Preferences can only be set for planned or confirmed meal plans"
            )

        worker = self.db.query(Worker).filter(Worker.id == worker_id).first()
        if not worker:
            raise NotFound("Worker not found")

        existing = (
            self.db.query(MealPreference)
            .filter(
                MealPreference.meal_plan_id == meal_plan_id,
                MealPreference.worker_id == worker_id,
            )
            .first()
        )

        if existing:
            existing.preference = preference
            existing.confirmed_at = datetime.now(timezone.utc)
            result = existing
        else:
            pref = MealPreference(
                meal_plan_id=meal_plan_id,
                worker_id=worker_id,
                preference=preference,
                confirmed_at=datetime.now(timezone.utc),
            )
            self.db.add(pref)
            result = pref

        self.db.flush()
        self._recalculate_confirmed_counts(meal_plan_id)
        return result

    def confirm_preferences(self, meal_plan_id: str) -> MealPlan:
        plan = self.get_plan(meal_plan_id)
        if plan.status != "planned":
            raise BusinessRuleViolation(
                "Only planned meal plans can be confirmed"
            )

        if plan.meal_time:
            now = datetime.now(timezone.utc)
            deadline = plan.meal_time - timedelta(hours=2)
            if now >= deadline:
                raise BusinessRuleViolation(
                    "Cannot confirm preferences within 2 hours of meal time"
                )

        plan.status = "confirmed"
        plan.locked_at = datetime.now(timezone.utc)
        self._recalculate_confirmed_counts(meal_plan_id)
        return plan

    def record_delivery(
        self,
        meal_plan_id: str,
        delivered_veg: int = 0,
        delivered_nonveg: int = 0,
        photo_url: str | None = None,
        notes: str | None = None,
    ) -> MealDelivery:
        plan = self.get_plan(meal_plan_id)
        if plan.status not in ("confirmed", "locked"):
            raise BusinessRuleViolation(
                "Delivery can only be recorded for confirmed or locked meal plans"
            )

        delivery = MealDelivery(
            meal_plan_id=meal_plan_id,
            delivered_veg=delivered_veg,
            delivered_nonveg=delivered_nonveg,
            photo_url=photo_url,
            notes=notes,
            delivered_at=datetime.now(timezone.utc),
            status="delivered",
        )

        self.db.add(delivery)

        plan.status = "delivered"
        self.db.flush()
        return delivery

    def confirm_receipt(
        self,
        meal_plan_id: str,
        worker_id: str,
        received: bool,
    ) -> MealReceipt:
        plan = self.get_plan(meal_plan_id)
        if plan.status != "delivered":
            raise BusinessRuleViolation(
                "Receipts can only be confirmed after delivery"
            )

        worker = self.db.query(Worker).filter(Worker.id == worker_id).first()
        if not worker:
            raise NotFound("Worker not found")

        existing = (
            self.db.query(MealReceipt)
            .filter(
                MealReceipt.meal_plan_id == meal_plan_id,
                MealReceipt.worker_id == worker_id,
            )
            .first()
        )

        if existing:
            existing.received = received
            existing.confirmed_at = datetime.now(timezone.utc)
            result = existing
        else:
            receipt = MealReceipt(
                meal_plan_id=meal_plan_id,
                worker_id=worker_id,
                received=received,
                confirmed_at=datetime.now(timezone.utc),
            )
            self.db.add(receipt)
            result = receipt

        self.db.flush()
        return result

    def get_reconciliation(self, meal_plan_id: str) -> dict:
        plan = self.get_plan(meal_plan_id)

        delivery = (
            self.db.query(MealDelivery)
            .filter(MealDelivery.meal_plan_id == meal_plan_id)
            .order_by(MealDelivery.created_at.desc())
            .first()
        )

        all_receipts = (
            self.db.query(MealReceipt)
            .filter(MealReceipt.meal_plan_id == meal_plan_id)
            .all()
        )

        confirmed_receipts = sum(1 for r in all_receipts if r.received)
        non_receipts = sum(1 for r in all_receipts if not r.received)

        discrepancy_flag = False
        if delivery:
            if (
                delivery.delivered_veg != plan.confirmed_veg
                or delivery.delivered_nonveg != plan.confirmed_nonveg
            ):
                discrepancy_flag = True
        if non_receipts > 0:
            discrepancy_flag = True

        return {
            "planned_veg": plan.planned_veg,
            "planned_nonveg": plan.planned_nonveg,
            "confirmed_veg": plan.confirmed_veg,
            "confirmed_nonveg": plan.confirmed_nonveg,
            "delivered_veg": delivery.delivered_veg if delivery else 0,
            "delivered_nonveg": delivery.delivered_nonveg if delivery else 0,
            "confirmed_receipts": confirmed_receipts,
            "non_receipts": non_receipts,
            "discrepancy_flag": discrepancy_flag,
        }
