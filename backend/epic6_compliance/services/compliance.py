from datetime import datetime, timezone, timedelta
from calendar import monthrange

from sqlalchemy.orm import Session

from epic1_core_data_models.core.exceptions import NotFound, BusinessRuleViolation
from epic1_core_data_models.models.compliance import StatutoryFiling, ComplianceFlag
from epic1_core_data_models.models.payroll import WageRun, WageRunLine
from epic1_core_data_models.models.employer import PrincipalEmployer
from epic1_core_data_models.config import settings


_FILING_DUE_DAYS: dict[str, int] = {
    "epf": 15,
    "esi": 15,
    "tds": 7,
    "pt": 15,
    "lwf": 15,
    "gstr": 20,
}


class ComplianceService:
    def __init__(self, db: Session):
        self.db = db

    def generate_filing(
        self,
        employer_id: str,
        filing_type: str,
        period_month: int,
        period_year: int,
    ) -> StatutoryFiling:
        existing = self.db.query(StatutoryFiling).filter(
            StatutoryFiling.employer_id == employer_id,
            StatutoryFiling.filing_type == filing_type,
            StatutoryFiling.period_month == period_month,
            StatutoryFiling.period_year == period_year,
        ).first()
        if existing:
            raise BusinessRuleViolation(
                f"Filing already exists (status: {existing.status})"
            )

        employer = self.db.query(PrincipalEmployer).filter(
            PrincipalEmployer.id == employer_id
        ).first()
        if not employer:
            raise NotFound("Employer not found")

        due_days = _FILING_DUE_DAYS.get(filing_type, 15)
        _, days_in_month = monthrange(period_year, period_month)
        due_date = datetime(period_year, period_month, days_in_month) + timedelta(days=due_days)

        total_amount, worker_count = self._compute_filing_totals(
            employer_id, filing_type, period_month, period_year
        )

        filing = StatutoryFiling(
            employer_id=employer_id,
            filing_type=filing_type,
            filing_subtype=self._filing_subtype(filing_type),
            period_month=period_month,
            period_year=period_year,
            status="draft",
            total_amount=total_amount,
            worker_count=worker_count,
            due_date=due_date,
        )
        self.db.add(filing)
        self.db.flush()
        return filing

    def submit_filing(
        self,
        filing_id: str,
        reference_number: str | None = None,
    ) -> StatutoryFiling:
        filing = self.db.query(StatutoryFiling).filter(
            StatutoryFiling.id == filing_id
        ).first()
        if not filing:
            raise NotFound("Filing not found")
        if filing.status == "submitted":
            raise BusinessRuleViolation("Filing already submitted")

        filing.status = "submitted"
        filing.submitted_at = datetime.now(timezone.utc)
        if reference_number:
            filing.reference_number = reference_number

        self._check_overdue_flag(filing)
        self.db.flush()
        return filing

    def list_filings(
        self,
        employer_id: str | None = None,
        filing_type: str | None = None,
        status: str | None = None,
        period_month: int | None = None,
        period_year: int | None = None,
        skip: int = 0,
        limit: int = 100,
    ):
        q = self.db.query(StatutoryFiling)
        if employer_id:
            q = q.filter(StatutoryFiling.employer_id == employer_id)
        if filing_type:
            q = q.filter(StatutoryFiling.filing_type == filing_type)
        if status:
            q = q.filter(StatutoryFiling.status == status)
        if period_month:
            q = q.filter(StatutoryFiling.period_month == period_month)
        if period_year:
            q = q.filter(StatutoryFiling.period_year == period_year)
        return q.order_by(
            StatutoryFiling.period_year.desc(),
            StatutoryFiling.period_month.desc(),
        ).offset(skip).limit(limit).all()

    def get_filing(self, filing_id: str) -> StatutoryFiling:
        filing = self.db.query(StatutoryFiling).filter(
            StatutoryFiling.id == filing_id
        ).first()
        if not filing:
            raise NotFound("Filing not found")
        return filing

    def create_flag(
        self,
        employer_id: str | None = None,
        contractor_id: str | None = None,
        site_id: str | None = None,
        flag_type: str = "general",
        severity: str = "medium",
        description: str | None = None,
    ) -> ComplianceFlag:
        flag = ComplianceFlag(
            employer_id=employer_id,
            contractor_id=contractor_id,
            site_id=site_id,
            flag_type=flag_type,
            severity=severity,
            description=description,
            status="open",
        )
        self.db.add(flag)
        self.db.flush()
        return flag

    def resolve_flag(
        self,
        flag_id: str,
        resolved_by: str,
        resolution_notes: str | None = None,
    ) -> ComplianceFlag:
        flag = self.db.query(ComplianceFlag).filter(
            ComplianceFlag.id == flag_id
        ).first()
        if not flag:
            raise NotFound("Flag not found")
        if flag.status == "resolved":
            raise BusinessRuleViolation("Flag already resolved")

        flag.status = "resolved"
        flag.resolved_at = datetime.now(timezone.utc)
        flag.resolved_by = resolved_by
        flag.resolution_notes = resolution_notes
        self.db.flush()
        return flag

    def list_flags(
        self,
        employer_id: str | None = None,
        contractor_id: str | None = None,
        site_id: str | None = None,
        flag_type: str | None = None,
        status: str | None = None,
        severity: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ):
        q = self.db.query(ComplianceFlag)
        if employer_id:
            q = q.filter(ComplianceFlag.employer_id == employer_id)
        if contractor_id:
            q = q.filter(ComplianceFlag.contractor_id == contractor_id)
        if site_id:
            q = q.filter(ComplianceFlag.site_id == site_id)
        if flag_type:
            q = q.filter(ComplianceFlag.flag_type == flag_type)
        if status:
            q = q.filter(ComplianceFlag.status == status)
        if severity:
            q = q.filter(ComplianceFlag.severity == severity)
        return q.order_by(ComplianceFlag.created_at.desc()).offset(skip).limit(limit).all()

    def check_employer(self, employer_id: str) -> dict:
        overdue = self.db.query(StatutoryFiling).filter(
            StatutoryFiling.employer_id == employer_id,
            StatutoryFiling.status.in_(["draft", "overdue"]),
        ).all()

        flags = self.db.query(ComplianceFlag).filter(
            ComplianceFlag.employer_id == employer_id,
            ComplianceFlag.status == "open",
        ).all()

        overdue_filings = []
        for f in overdue:
            if f.due_date and f.due_date < datetime.now(timezone.utc):
                overdue_filings.append(f)
                if f.status != "overdue":
                    f.status = "overdue"
                    self.db.flush()

        open_flags_count = len(flags)
        overdue_count = len(overdue_filings)
        total = open_flags_count + overdue_count

        if total == 0:
            overall = "compliant"
        elif total <= 3:
            overall = "attention_needed"
        else:
            overall = "non_compliant"

        self.db.flush()
        return {
            "employer_id": employer_id,
            "overdue_filings": overdue_filings,
            "open_flags": flags,
            "total_violations": total,
            "overall_status": overall,
        }

    def auto_detect_flags(self, employer_id: str) -> list[ComplianceFlag]:
        created = []

        overdue = self.db.query(StatutoryFiling).filter(
            StatutoryFiling.employer_id == employer_id,
            StatutoryFiling.status.in_(["draft", "overdue"]),
            StatutoryFiling.due_date < datetime.now(timezone.utc),
        ).all()
        for f in overdue:
            f.status = "overdue"
            flag = self.create_flag(
                employer_id=employer_id,
                flag_type=f"overdue_{f.filing_type}",
                severity="high",
                description=(
                    f"{f.filing_type.upper()} filing for "
                    f"{f.period_month}/{f.period_year} is overdue"
                ),
            )
            created.append(flag)

        return created

    def _compute_filing_totals(
        self, employer_id: str, filing_type: str, period_month: int, period_year: int,
    ) -> tuple[float, int]:
        start = datetime(period_year, period_month, 1)
        if period_month == 12:
            end = datetime(period_year + 1, 1, 1) - timedelta(seconds=1)
        else:
            end = datetime(period_year, period_month + 1, 1) - timedelta(seconds=1)

        period_start = start
        period_end = end

        lines = (
            self.db.query(WageRunLine)
            .join(WageRun)
            .filter(
                WageRun.status.in_(["approved", "disbursed"]),
                WageRun.period_start <= period_end,
                WageRun.period_end >= period_start,
            )
        ).all()

        if not lines:
            return 0.0, 0

        worker_ids = set()
        total = 0.0

        for line in lines:
            worker_ids.add(line.worker_id)
            if filing_type == "epf":
                total += line.epf_employee + line.epf_employer + line.eps_employer + line.epf_admin + line.edli_admin
            elif filing_type == "esi":
                total += line.esic_employee + line.esic_employer
            elif filing_type == "tds":
                total += line.tds_192
            elif filing_type == "pt":
                total += line.professional_tax
            elif filing_type == "lwf":
                total += line.labour_cess
            else:
                total += line.gross_wages

        return round(total, 2), len(worker_ids)

    def _filing_subtype(self, filing_type: str) -> str | None:
        subs = {
            "epf": "ECR",
            "esi": "Half-Yearly",
            "tds": "194C",
            "pt": "Monthly",
            "lwf": "Monthly",
            "gstr": "Monthly",
        }
        return subs.get(filing_type)

    def _check_overdue_flag(self, filing: StatutoryFiling):
        if not filing.due_date:
            return
        if filing.due_date < datetime.now(timezone.utc) and filing.status != "submitted":
            filing.status = "overdue"
            self.create_flag(
                employer_id=filing.employer_id,
                flag_type=f"overdue_{filing.filing_type}",
                severity="high",
                description=(
                    f"{filing.filing_type.upper()} filing for "
                    f"{filing.period_month}/{filing.period_year} is overdue"
                ),
            )
