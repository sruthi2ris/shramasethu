from datetime import datetime, timezone, timedelta

from sqlalchemy.orm import Session, joinedload

from epic1_core_data_models.core.exceptions import NotFound, BusinessRuleViolation
from epic1_core_data_models.models.payroll import WageRun, WageRunLine
from epic1_core_data_models.models.attendance import Shift
from epic1_core_data_models.models.worker import Worker, WorkerContractorLink
from epic1_core_data_models.models.contractor import Contractor
from epic1_core_data_models.config import settings


class PayrollService:
    def __init__(self, db: Session):
        self.db = db

    def create_from_attendance(
        self,
        contractor_id: str,
        site_id: str,
        period_start: datetime,
        period_end: datetime,
        notes: str | None = None,
    ) -> WageRun:
        existing = self.db.query(WageRun).filter(
            WageRun.contractor_id == contractor_id,
            WageRun.site_id == site_id,
            WageRun.period_start == period_start,
            WageRun.period_end == period_end,
            WageRun.status.in_(["draft", "approved"]),
        ).first()
        if existing:
            raise BusinessRuleViolation(
                f"Wage run already exists for this period (status: {existing.status})"
            )

        contractor = self.db.query(Contractor).filter(
            Contractor.id == contractor_id
        ).first()
        if not contractor:
            raise NotFound("Contractor not found")

        sla_deadline = period_start + timedelta(days=7)

        wage_run = WageRun(
            contractor_id=contractor_id,
            site_id=site_id,
            period_start=period_start,
            period_end=period_end,
            status="draft",
            sla_deadline=sla_deadline,
            notes=notes,
        )
        self.db.add(wage_run)
        self.db.flush()

        shifts = self.db.query(Shift).filter(
            Shift.contractor_id == contractor_id,
            Shift.site_id == site_id,
            Shift.checkin_at >= period_start,
            Shift.checkin_at <= period_end,
            Shift.checkout_at.isnot(None),
            Shift.status == "active",
        ).all()

        if not shifts:
            wage_run.status = "cancelled"
            self.db.flush()
            raise BusinessRuleViolation(
                "No completed shifts found for this period"
            )

        worker_data: dict[str, dict] = {}
        for s in shifts:
            wid = s.worker_id
            if wid not in worker_data:
                worker_data[wid] = {
                    "total_hours": 0.0,
                    "regular_hours": 0.0,
                    "overtime_hours": 0.0,
                }
            worker_data[wid]["total_hours"] += s.hours_worked or 0
            worker_data[wid]["regular_hours"] += max(
                0.0, (s.hours_worked or 0) - (s.overtime_hours or 0)
            )
            worker_data[wid]["overtime_hours"] += s.overtime_hours or 0

        for wid, data in worker_data.items():
            worker = self.db.query(Worker).filter(Worker.id == wid).first()
            if not worker:
                continue

            link = self.db.query(WorkerContractorLink).filter(
                WorkerContractorLink.worker_id == wid,
                WorkerContractorLink.contractor_id == contractor_id,
                WorkerContractorLink.site_id == site_id,
                WorkerContractorLink.status == "active",
            ).first()

            agreed_rate = link.agreed_rate if link else None
            if not agreed_rate:
                raise BusinessRuleViolation(
                    f"No agreed rate set for worker {wid}. Set rate before generating wage run."
                )
            applied_rate = agreed_rate
            rate_source = "agreed_rate"

            gross_wages = round(data["total_hours"] * applied_rate, 2)
            hourly_rate = applied_rate / settings.STANDARD_HOURS_PER_DAY
            ot_gross = round(
                data["overtime_hours"] * hourly_rate * settings.OT_MULTIPLIER, 2
            )
            total_gross = gross_wages + ot_gross

            epf_employee, epf_employer, eps_employer, epf_admin, edli_admin = (
                self._calc_epf(total_gross)
            )
            esic_employee, esic_employer = self._calc_esi(total_gross)
            tds = self._calc_tds_194c(
                total_gross, contractor.entity_type, contractor.pan,
            )
            pt = self._calc_professional_tax(total_gross, worker.state or "default")

            total_deductions = (
                epf_employee + esic_employee + tds + pt
            )
            net_pay = round(total_gross - total_deductions, 2)

            line = WageRunLine(
                wage_run_id=wage_run.id,
                worker_id=wid,
                total_hours=round(data["total_hours"], 2),
                regular_hours=round(data["regular_hours"], 2),
                overtime_hours=round(data["overtime_hours"], 2),
                agreed_rate=agreed_rate,
                applied_rate=applied_rate,
                rate_source=rate_source,
                gross_wages=round(total_gross, 2),
                epf_employee=epf_employee,
                eps_employer=eps_employer,
                epf_employer=epf_employer,
                epf_admin=epf_admin,
                edli_admin=edli_admin,
                esic_employee=esic_employee,
                esic_employer=esic_employer,
                tds_192=tds,
                professional_tax=pt,
                labour_cess=0.0,
                net_pay=net_pay,
                min_wage_floor=applied_rate or 0.0,
                min_wage_state=worker.state,
                min_wage_grade=worker.skill_grade,
            )
            self.db.add(line)

        self.db.flush()
        self._recalc_totals(wage_run)
        return wage_run

    def get_wage_run(self, wage_run_id: str) -> WageRun:
        wr = self.db.query(WageRun).options(
            joinedload(WageRun.lines)
        ).filter(WageRun.id == wage_run_id).first()
        if not wr:
            raise NotFound("Wage run not found")
        return wr

    def list_wage_runs(
        self,
        contractor_id: str | None = None,
        site_id: str | None = None,
        status: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ):
        q = self.db.query(WageRun)
        if contractor_id:
            q = q.filter(WageRun.contractor_id == contractor_id)
        if site_id:
            q = q.filter(WageRun.site_id == site_id)
        if status:
            q = q.filter(WageRun.status == status)
        return q.order_by(WageRun.created_at.desc()).offset(skip).limit(limit).all()

    def approve(self, wage_run_id: str, approved_by: str, notes: str | None = None) -> WageRun:
        wr = self.get_wage_run(wage_run_id)
        if wr.status != "draft":
            raise BusinessRuleViolation(f"Cannot approve wage run in status: {wr.status}")
        wr.status = "approved"
        wr.approved_at = datetime.now(timezone.utc)
        wr.approved_by = approved_by
        if notes:
            wr.notes = (wr.notes or "") + f"\nApproval notes: {notes}"
        self.db.flush()
        return wr

    def disburse(self, wage_run_id: str) -> WageRun:
        wr = self.get_wage_run(wage_run_id)
        if wr.status != "approved":
            raise BusinessRuleViolation(
                f"Wage run must be approved before disbursement (status: {wr.status})"
            )
        wr.status = "disbursed"
        wr.disbursement_initiated_at = datetime.now(timezone.utc)
        wr.disbursement_completed_at = datetime.now(timezone.utc)
        self.db.flush()
        return wr

    def cancel(self, wage_run_id: str) -> WageRun:
        wr = self.get_wage_run(wage_run_id)
        if wr.status == "disbursed":
            raise BusinessRuleViolation("Cannot cancel a wage run that has been disbursed")
        wr.status = "cancelled"
        self.db.flush()
        return wr

    def update_line(
        self,
        line_id: str,
        bonus: float | None = None,
        allowances: float | None = None,
        advance_deduction: float | None = None,
        union_subscription: float | None = None,
    ) -> WageRunLine:
        line = self.db.query(WageRunLine).filter(WageRunLine.id == line_id).first()
        if not line:
            raise NotFound("Wage run line not found")

        wr = self.db.query(WageRun).filter(WageRun.id == line.wage_run_id).first()
        if wr and wr.status != "draft":
            raise BusinessRuleViolation("Can only modify lines in draft wage runs")

        if bonus is not None:
            line.bonus = bonus
        if allowances is not None:
            line.allowances = allowances
        if advance_deduction is not None:
            line.advance_deduction = advance_deduction
        if union_subscription is not None:
            line.union_subscription = union_subscription

        adjusted_gross = line.gross_wages + line.bonus + line.allowances
        line.net_pay = round(
            adjusted_gross
            - line.epf_employee
            - line.esic_employee
            - line.tds_192
            - line.professional_tax
            - line.advance_deduction
            - line.union_subscription,
            2,
        )
        self.db.flush()

        if wr:
            self._recalc_totals(wr)
        return line

    def summary(
        self,
        contractor_id: str | None = None,
        site_id: str | None = None,
        status: str | None = None,
    ) -> dict:
        q = self.db.query(WageRun)
        if contractor_id:
            q = q.filter(WageRun.contractor_id == contractor_id)
        if site_id:
            q = q.filter(WageRun.site_id == site_id)
        if status:
            q = q.filter(WageRun.status == status)

        runs = q.all()
        total_gross = sum(r.total_gross for r in runs)
        total_net = sum(r.total_net for r in runs)
        total_epf = sum(r.total_epf for r in runs)
        total_esi = sum(r.total_esi for r in runs)
        total_tds = sum(r.total_tds for r in runs)
        worker_ids = set()
        for r in runs:
            for line in r.lines:
                worker_ids.add(line.worker_id)

        return {
            "total_wage_runs": len(runs),
            "total_gross": round(total_gross, 2),
            "total_net": round(total_net, 2),
            "total_epf": round(total_epf, 2),
            "total_esi": round(total_esi, 2),
            "total_tds": round(total_tds, 2),
            "total_workers": len(worker_ids),
        }

    def _calc_epf(self, gross: float) -> tuple[float, float, float, float, float]:
        capped = min(gross, settings.EPS_WAGE_CEILING)
        epf_employee = round(gross * settings.EPF_EMPLOYEE_RATE, 2)
        eps_employer = round(capped * settings.EPS_EMPLOYER_RATE, 2)
        epf_employer = round(capped * settings.EPF_EMPLOYER_RATE, 2)
        epf_admin = round(capped * settings.EPF_ADMIN_RATE, 2)
        edli_admin = round(capped * settings.EDLI_ADMIN_RATE, 2)
        return epf_employee, epf_employer, eps_employer, epf_admin, edli_admin

    def _calc_esi(self, gross: float) -> tuple[float, float]:
        if gross <= settings.ESIC_WAGE_CEILING:
            employee = round(gross * settings.ESI_EMPLOYEE_RATE, 2)
            employer = round(gross * settings.ESI_EMPLOYER_RATE, 2)
            return employee, employer
        return 0.0, 0.0

    def _calc_tds_194c(self, gross: float, entity_type: str, pan: str | None) -> float:
        if gross <= 0:
            return 0.0
        if gross <= settings.TDS_194C_THRESHOLD:
            return 0.0
        if not pan:
            rate = settings.TDS_SECTION_206AA_RATE
        elif entity_type in ("individual", "huf"):
            rate = settings.TDS_194C_RATE_INDIVIDUAL
        else:
            rate = settings.TDS_194C_RATE_OTHER
        return round(gross * rate, 2)

    def _calc_professional_tax(self, gross: float, state: str) -> float:
        slab = _PT_SLABS.get(state, _PT_SLABS["default"])
        for threshold, tax in sorted(slab.items()):
            if gross <= threshold:
                return tax
        return list(slab.values())[-1]

    def _recalc_totals(self, wr: WageRun):
        lines = self.db.query(WageRunLine).filter(
            WageRunLine.wage_run_id == wr.id
        ).all()
        wr.total_gross = round(sum(l.gross_wages for l in lines), 2)
        wr.total_net = round(sum(l.net_pay for l in lines), 2)
        wr.total_epf = round(
            sum(l.epf_employee + l.epf_employer + l.eps_employer + l.epf_admin + l.edli_admin for l in lines), 2
        )
        wr.total_esi = round(
            sum(l.esic_employee + l.esic_employer for l in lines), 2
        )
        wr.total_tds = round(sum(l.tds_192 for l in lines), 2)
        wr.total_pt = round(sum(l.professional_tax for l in lines), 2)
        wr.total_cess = round(sum(l.labour_cess for l in lines), 2)
        wr.total_union_sub = round(sum(l.union_subscription for l in lines), 2)
        wr.total_advance_deduction = round(
            sum(l.advance_deduction for l in lines), 2
        )
        self.db.flush()


_PT_SLABS: dict[str, dict[float, float]] = {
    "default": {0: 0.0, 7500: 0.0, 10000: 150.0, float("inf"): 200.0},
    "Karnataka": {0: 0.0, 15000: 0.0, 20000: 150.0, float("inf"): 200.0},
    "Maharashtra": {0: 0.0, 7500: 0.0, 10000: 175.0, float("inf"): 208.0},
    "Tamil Nadu": {0: 0.0, 21200: 0.0, 30000: 180.0, float("inf"): 192.0},
    "Uttar Pradesh": {0: 0.0, 15000: 0.0, 25000: 125.0, float("inf"): 208.0},
    "Delhi": {0: 0.0, float("inf"): 0.0},
    "Rajasthan": {0: 0.0, 15000: 0.0, float("inf"): 100.0},
}
