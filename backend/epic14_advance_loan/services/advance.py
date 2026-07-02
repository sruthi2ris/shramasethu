import json
from datetime import datetime, timezone, timedelta, date
from sqlalchemy.orm import Session
from sqlalchemy import func

from epic1_core_data_models.core.exceptions import NotFound, BusinessRuleViolation
from epic1_core_data_models.models.advance_loan import AdvanceRequest, RepaymentInstallment
from epic1_core_data_models.models.worker import WorkerContractorLink


AUTO_APPROVAL_LIMIT = 5000.0
MINIMUM_TENURE_DAYS = 15
ADVANCE_PERCENT = 0.5
MIN_ADVANCE_AMOUNT = 100.0


class AdvanceService:
    def __init__(self, db: Session):
        self.db = db

    def check_eligibility(self, worker_id: str, contractor_id: str) -> dict:
        link = (
            self.db.query(WorkerContractorLink)
            .filter(
                WorkerContractorLink.worker_id == worker_id,
                WorkerContractorLink.contractor_id == contractor_id,
                WorkerContractorLink.status == "active",
            )
            .first()
        )
        if not link:
            return {
                "eligible": False,
                "max_advance_amount": 0.0,
                "accrued_wages": 0.0,
                "existing_advance_balance": 0.0,
                "minimum_tenure_days": MINIMUM_TENURE_DAYS,
                "reason": "Worker is not linked to this contractor",
            }

        tenure_days = (date.today() - link.start_date).days
        if tenure_days < MINIMUM_TENURE_DAYS:
            return {
                "eligible": False,
                "max_advance_amount": 0.0,
                "accrued_wages": 0.0,
                "existing_advance_balance": 0.0,
                "minimum_tenure_days": MINIMUM_TENURE_DAYS,
                "reason": f"Minimum {MINIMUM_TENURE_DAYS} days tenure required. Current tenure: {tenure_days} days",
            }

        daily_rate = link.agreed_rate or 0.0
        if link.rate_type == "monthly" and daily_rate > 0:
            daily_rate = daily_rate / 30.0

        accrued_wages = tenure_days * daily_rate

        active_statuses = ["pending", "auto_approved", "approved", "disbursed"]
        existing_advances = (
            self.db.query(func.coalesce(func.sum(AdvanceRequest.amount_requested), 0.0))
            .filter(
                AdvanceRequest.worker_id == worker_id,
                AdvanceRequest.contractor_id == contractor_id,
                AdvanceRequest.status.in_(active_statuses),
            )
            .scalar()
        )

        existing_repaid = (
            self.db.query(func.coalesce(func.sum(AdvanceRequest.repaid_amount), 0.0))
            .filter(
                AdvanceRequest.worker_id == worker_id,
                AdvanceRequest.contractor_id == contractor_id,
                AdvanceRequest.status.in_(active_statuses),
            )
            .scalar()
        )

        existing_advance_balance = max(0.0, existing_advances - existing_repaid)
        max_advance_amount = max(0.0, (accrued_wages * ADVANCE_PERCENT) - existing_advance_balance)

        eligible = max_advance_amount >= MIN_ADVANCE_AMOUNT
        reason = None if eligible else "Maximum advance amount is below minimum threshold"

        return {
            "eligible": eligible,
            "max_advance_amount": round(max_advance_amount, 2),
            "accrued_wages": round(accrued_wages, 2),
            "existing_advance_balance": round(existing_advance_balance, 2),
            "minimum_tenure_days": MINIMUM_TENURE_DAYS,
            "reason": reason,
        }

    def request(
        self,
        worker_id: str,
        contractor_id: str,
        amount_requested: float,
    ) -> AdvanceRequest:
        eligibility = self.check_eligibility(worker_id, contractor_id)
        if not eligibility["eligible"]:
            raise BusinessRuleViolation(
                eligibility["reason"] or "Worker is not eligible for advance"
            )

        if amount_requested > eligibility["max_advance_amount"]:
            raise BusinessRuleViolation(
                f"Requested amount {amount_requested} exceeds maximum advance amount {eligibility['max_advance_amount']}"
            )

        if amount_requested <= AUTO_APPROVAL_LIMIT:
            status = "auto_approved"
            approved_at = datetime.now(timezone.utc)
            amount_approved = amount_requested
        else:
            status = "pending"
            approved_at = None
            amount_approved = None

        repayment_percent = 25.0
        total_repayment = amount_requested * (1 + repayment_percent / 100)

        now = datetime.now(timezone.utc)
        installment_count = 4
        installment_amount = round(total_repayment / installment_count, 2)
        schedule = []
        for i in range(installment_count):
            due = now + timedelta(weeks=i + 1)
            schedule.append({"due_date": due.isoformat(), "amount": installment_amount})
        schedule[-1]["amount"] = round(total_repayment - (installment_amount * (installment_count - 1)), 2)

        advance = AdvanceRequest(
            worker_id=worker_id,
            contractor_id=contractor_id,
            amount_requested=amount_requested,
            amount_approved=amount_approved,
            status=status,
            approved_at=approved_at,
            repayment_percent=repayment_percent,
            total_repayment=total_repayment,
            repaid_amount=0.0,
            repayment_schedule=json.dumps(schedule),
        )

        self.db.add(advance)
        self.db.flush()
        return advance

    def approve(
        self,
        advance_id: str,
        amount_approved: float,
        approved: bool,
        rejection_reason: str | None = None,
        approved_by: str | None = None,
    ) -> AdvanceRequest:
        advance = self.db.query(AdvanceRequest).filter(AdvanceRequest.id == advance_id).first()
        if not advance:
            raise NotFound("Advance request not found")

        if advance.status not in ("pending", "auto_approved"):
            raise BusinessRuleViolation(
                f"Advance is already in status {advance.status}. Cannot approve/reject"
            )

        if approved:
            advance.status = "approved"
            advance.amount_approved = amount_approved
            advance.approved_by = approved_by
            advance.approved_at = datetime.now(timezone.utc)

            total_repayment = amount_approved * (1 + advance.repayment_percent / 100)
            advance.total_repayment = total_repayment
        else:
            advance.status = "rejected"
            advance.rejection_reason = rejection_reason

        self.db.flush()
        return advance

    def disburse(self, advance_id: str, disbursement_method: str) -> AdvanceRequest:
        advance = self.db.query(AdvanceRequest).filter(AdvanceRequest.id == advance_id).first()
        if not advance:
            raise NotFound("Advance request not found")

        if advance.status not in ("approved", "auto_approved"):
            raise BusinessRuleViolation(
                f"Advance must be approved before disbursement. Current status: {advance.status}"
            )

        advance.status = "disbursed"
        advance.disbursed_at = datetime.now(timezone.utc)
        advance.disbursement_method = disbursement_method

        schedule = json.loads(advance.repayment_schedule or "[]")
        for item in schedule:
            installment = RepaymentInstallment(
                advance_id=advance.id,
                due_date=datetime.fromisoformat(item["due_date"]),
                amount=item["amount"],
                paid_amount=0.0,
                status="pending",
            )
            self.db.add(installment)

        self.db.flush()
        return advance

    def record_repayment(
        self,
        advance_id: str,
        wage_run_id: str,
        amount: float,
    ) -> AdvanceRequest:
        advance = self.db.query(AdvanceRequest).filter(AdvanceRequest.id == advance_id).first()
        if not advance:
            raise NotFound("Advance request not found")

        if advance.status == "closed":
            raise BusinessRuleViolation("Advance is already fully repaid")

        pending_installments = (
            self.db.query(RepaymentInstallment)
            .filter(
                RepaymentInstallment.advance_id == advance_id,
                RepaymentInstallment.status == "pending",
            )
            .order_by(RepaymentInstallment.due_date.asc())
            .all()
        )

        if not pending_installments:
            raise BusinessRuleViolation("No pending installments found for this advance")

        remaining = amount
        now = datetime.now(timezone.utc)
        for installment in pending_installments:
            if remaining <= 0:
                break

            due = installment.amount - installment.paid_amount
            paid = min(remaining, due)
            installment.paid_amount += paid
            installment.paid_at = now
            installment.wage_run_id = wage_run_id
            installment.status = "paid" if installment.paid_amount >= installment.amount else "deducted"
            remaining -= paid

        advance.repaid_amount = (advance.repaid_amount or 0.0) + (amount - remaining)

        if advance.repaid_amount >= advance.total_repayment:
            advance.status = "closed"

        self.db.flush()
        return advance

    def list_by_worker(
        self,
        worker_id: str,
        status: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[AdvanceRequest]:
        q = self.db.query(AdvanceRequest).filter(AdvanceRequest.worker_id == worker_id)
        if status:
            q = q.filter(AdvanceRequest.status == status)
        return q.order_by(AdvanceRequest.created_at.desc()).offset(skip).limit(limit).all()

    def get(self, advance_id: str) -> AdvanceRequest:
        advance = self.db.query(AdvanceRequest).filter(AdvanceRequest.id == advance_id).first()
        if not advance:
            raise NotFound("Advance request not found")
        return advance

    def list(
        self,
        contractor_id: str | None = None,
        status: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[AdvanceRequest]:
        q = self.db.query(AdvanceRequest)
        if contractor_id:
            q = q.filter(AdvanceRequest.contractor_id == contractor_id)
        if status:
            q = q.filter(AdvanceRequest.status == status)
        return q.order_by(AdvanceRequest.created_at.desc()).offset(skip).limit(limit).all()
