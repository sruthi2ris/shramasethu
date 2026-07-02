from collections import defaultdict
from datetime import datetime, timezone, timedelta, date

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from epic1_core_data_models.models.attendance import Shift
from epic1_core_data_models.models.compliance import StatutoryFiling, ComplianceFlag
from epic1_core_data_models.models.grievance import Grievance
from epic1_core_data_models.models.incident import Incident
from epic1_core_data_models.models.payroll import WageRun, WageRunLine
from epic1_core_data_models.models.site import Site
from epic1_core_data_models.models.worker import Worker, WorkerContractorLink
from epic10_audit.services.audit import AuditService

_COMPLIANCE_ALERT_THRESHOLD = 60
_FORECAST_LOOKBACK_DAYS = 28


def _as_utc(ts: datetime) -> datetime:
    if ts.tzinfo is None:
        return ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc)


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    def workforce_productivity(
        self,
        site_id: str | None = None,
        contractor_id: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> dict:
        today = datetime.now(timezone.utc).date()
        start = date_from or today - timedelta(days=6)
        end = date_to or today

        start_dt = datetime.combine(start, datetime.min.time(), tzinfo=timezone.utc)
        end_dt = datetime.combine(end, datetime.max.time(), tzinfo=timezone.utc)

        shift_q = self.db.query(Shift).filter(
            Shift.checkin_at.isnot(None),
            Shift.checkin_at >= start_dt,
            Shift.checkin_at <= end_dt,
        )
        if site_id:
            shift_q = shift_q.filter(Shift.site_id == site_id)
        if contractor_id:
            shift_q = shift_q.filter(Shift.contractor_id == contractor_id)

        shifts = shift_q.all()

        today_start = datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc)
        today_end = datetime.combine(today, datetime.max.time(), tzinfo=timezone.utc)
        today_shifts = [
            s for s in shifts
            if s.checkin_at and today_start <= _as_utc(s.checkin_at) <= today_end
        ]

        active_workers_today = len({s.worker_id for s in today_shifts})
        total_hours = round(sum(s.hours_worked or 0 for s in shifts), 2)
        overtime_hours = round(sum(s.overtime_hours or 0 for s in shifts), 2)
        overtime_percent = (
            round((overtime_hours / total_hours) * 100, 2) if total_hours > 0 else 0.0
        )

        expected_workers = self._expected_worker_count(site_id, contractor_id)
        attendance_rate = (
            round((active_workers_today / expected_workers) * 100, 2)
            if expected_workers > 0
            else 0.0
        )

        absenteeism_trend = self._absenteeism_trend(
            start, end, site_id, contractor_id, expected_workers,
        )

        by_site = self._group_productivity(shifts, "site_id")
        by_contractor = self._group_productivity(shifts, "contractor_id")
        by_skill_grade = self._group_by_skill_grade(shifts)

        return {
            "date_from": start.isoformat(),
            "date_to": end.isoformat(),
            "active_workers_today": active_workers_today,
            "expected_workers": expected_workers,
            "attendance_rate": attendance_rate,
            "total_hours_worked": total_hours,
            "overtime_hours": overtime_hours,
            "overtime_percent": overtime_percent,
            "absenteeism_trend": absenteeism_trend,
            "by_site": by_site,
            "by_contractor": by_contractor,
            "by_skill_grade": by_skill_grade,
        }

    def compliance_health(
        self,
        employer_id: str | None = None,
        site_id: str | None = None,
    ) -> dict:
        snapshot = self._compliance_snapshot(
            employer_id=employer_id,
            site_id=site_id,
            as_of=datetime.now(timezone.utc),
        )
        compliance_score = snapshot["compliance_score"]
        score_components = snapshot["score_components"]
        open_flags = snapshot["open_flags"]
        overdue_count = snapshot["overdue_filings"]
        audit_valid = snapshot["audit_chain_valid"]
        epfo_pct = snapshot["epfo_compliance_pct"]
        esi_pct = snapshot["esi_filing_compliance_pct"]
        tds_pct = snapshot["tds_compliance_pct"]
        pt_pct = snapshot["pt_compliance_pct"]
        esi_coverage_pct = snapshot["esi_coverage_pct"]

        site_scores = self._site_compliance_scores(employer_id)

        return {
            "compliance_score": compliance_score,
            "epfo_compliance_pct": epfo_pct,
            "esi_coverage_pct": esi_coverage_pct,
            "tds_accuracy_pct": tds_pct,
            "pt_filing_status_pct": pt_pct,
            "pending_flags": open_flags,
            "overdue_filings": overdue_count,
            "audit_chain_valid": audit_valid,
            "score_components": score_components,
            "sites_below_threshold": [
                s for s in site_scores if s["score"] < _COMPLIANCE_ALERT_THRESHOLD
            ],
            "site_scores": site_scores,
            "alert_threshold": _COMPLIANCE_ALERT_THRESHOLD,
        }

    def compliance_score_trend(
        self,
        employer_id: str | None = None,
        site_id: str | None = None,
        days: int = 90,
    ) -> dict:
        days = min(max(days, 30), 90)
        today = datetime.now(timezone.utc).date()
        trend = []

        for offset in range(days, -1, -1):
            as_of_day = today - timedelta(days=offset)
            as_of = datetime.combine(
                as_of_day, datetime.max.time(), tzinfo=timezone.utc,
            )
            snapshot = self._compliance_snapshot(
                employer_id=employer_id,
                site_id=site_id,
                as_of=as_of,
            )
            trend.append({
                "date": as_of_day.isoformat(),
                "score": snapshot["compliance_score"],
            })

        return {
            "employer_id": employer_id,
            "site_id": site_id,
            "days": days,
            "trend": trend,
            "view_30": trend[-31:] if len(trend) >= 31 else trend,
            "view_60": trend[-61:] if len(trend) >= 61 else trend,
            "view_90": trend,
            "current_score": trend[-1]["score"] if trend else 0.0,
            "alert_threshold": _COMPLIANCE_ALERT_THRESHOLD,
        }

    def demand_forecast(self, site_id: str, horizon_days: int = 7) -> dict:
        from epic1_core_data_models.core.exceptions import NotFound

        site = self.db.query(Site).filter(Site.id == site_id).first()
        if not site:
            raise NotFound("Site not found")

        cutoff = datetime.now(timezone.utc) - timedelta(days=_FORECAST_LOOKBACK_DAYS)
        shifts = (
            self.db.query(Shift)
            .filter(
                Shift.site_id == site_id,
                Shift.checkin_at.isnot(None),
                Shift.checkin_at >= cutoff,
            )
            .all()
        )

        by_dow_grade: dict[int, dict[str, list[int]]] = defaultdict(
            lambda: defaultdict(list),
        )
        worker_ids = {s.worker_id for s in shifts}
        workers = {
            w.id: w.skill_grade or "unskilled"
            for w in self.db.query(Worker).filter(Worker.id.in_(worker_ids)).all()
        } if worker_ids else {}

        for shift in shifts:
            dow = shift.checkin_at.weekday()
            grade = workers.get(shift.worker_id, "unskilled")
            by_dow_grade[dow][grade].append(1)

        today = datetime.now(timezone.utc).date()
        forecasts = []
        for offset in range(horizon_days):
            target = today + timedelta(days=offset)
            dow = target.weekday()
            grade_counts = by_dow_grade.get(dow, {})
            recommended = {
                grade: max(1, round(sum(counts) / max(len(set(
                    s.checkin_at.date() for s in shifts
                    if s.checkin_at and s.checkin_at.weekday() == dow
                )), 1)))
                for grade, counts in grade_counts.items()
            }
            if not recommended:
                recommended = {"unskilled": 0}

            forecasts.append({
                "date": target.isoformat(),
                "day_of_week": dow,
                "recommended_headcount": recommended,
                "total_recommended": sum(recommended.values()),
            })

        return {
            "site_id": site_id,
            "horizon_days": horizon_days,
            "lookback_days": _FORECAST_LOOKBACK_DAYS,
            "forecasts": forecasts,
        }

    def attrition_risk(self, site_id: str | None = None) -> dict:
        link_q = self.db.query(WorkerContractorLink).filter(
            WorkerContractorLink.status == "active",
        )
        if site_id:
            link_q = link_q.filter(WorkerContractorLink.site_id == site_id)
        active_links = link_q.all()
        worker_ids = [link.worker_id for link in active_links]

        if not worker_ids:
            return {"site_id": site_id, "at_risk_workers": [], "total_flagged": 0}

        workers = {
            w.id: w
            for w in self.db.query(Worker).filter(Worker.id.in_(worker_ids)).all()
        }

        cutoff = datetime.now(timezone.utc) - timedelta(days=30)
        shift_q = self.db.query(Shift).filter(
            Shift.worker_id.in_(worker_ids),
            Shift.checkin_at >= cutoff,
        )
        if site_id:
            shift_q = shift_q.filter(Shift.site_id == site_id)
        recent_shifts = shift_q.all()

        shifts_by_worker: dict[str, list] = defaultdict(list)
        for s in recent_shifts:
            shifts_by_worker[s.worker_id].append(s)

        grievance_counts = dict(
            self.db.query(Grievance.worker_id, func.count(Grievance.id))
            .filter(
                Grievance.worker_id.in_(worker_ids),
                Grievance.status == "open",
            )
            .group_by(Grievance.worker_id)
            .all()
        )

        at_risk = []
        for worker_id in worker_ids:
            worker = workers.get(worker_id)
            if not worker:
                continue

            factors = []
            worker_shifts = shifts_by_worker.get(worker_id, [])
            expected_days = 22
            attendance_days = len({
                s.checkin_at.date() for s in worker_shifts if s.checkin_at
            })
            attendance_rate = (attendance_days / expected_days) * 100

            if attendance_rate < 60:
                factors.append({
                    "factor": "low_attendance",
                    "detail": f"Attendance {round(attendance_rate, 1)}% in last 30 days",
                    "weight": 40,
                })

            grievance_count = grievance_counts.get(worker_id, 0)
            if grievance_count > 0:
                factors.append({
                    "factor": "open_grievances",
                    "detail": f"{grievance_count} open grievance(s)",
                    "weight": 30,
                })

            missed_shifts = sum(
                1 for s in worker_shifts
                if s.checkin_at and not s.checkout_at
            )
            if missed_shifts > 2:
                factors.append({
                    "factor": "incomplete_shifts",
                    "detail": f"{missed_shifts} shifts without checkout",
                    "weight": 20,
                })

            tenure_days = (
                datetime.now(timezone.utc).date()
                - (worker.created_at.date() if worker.created_at else today_date())
            ).days
            if tenure_days < 30:
                factors.append({
                    "factor": "short_tenure",
                    "detail": f"Only {tenure_days} days on platform",
                    "weight": 15,
                })

            if not factors:
                continue

            factors.sort(key=lambda f: f["weight"], reverse=True)
            risk_score = min(100, sum(f["weight"] for f in factors[:3]))

            at_risk.append({
                "worker_id": worker_id,
                "worker_name": worker.full_name,
                "skill_grade": worker.skill_grade,
                "risk_score": risk_score,
                "top_factors": factors[:3],
            })

        at_risk.sort(key=lambda w: w["risk_score"], reverse=True)

        return {
            "site_id": site_id,
            "total_flagged": len(at_risk),
            "at_risk_workers": at_risk,
        }

    def _expected_worker_count(
        self, site_id: str | None, contractor_id: str | None,
    ) -> int:
        q = self.db.query(WorkerContractorLink).filter(
            WorkerContractorLink.status == "active",
        )
        if site_id:
            q = q.filter(WorkerContractorLink.site_id == site_id)
        if contractor_id:
            q = q.filter(WorkerContractorLink.contractor_id == contractor_id)
        return q.count() or self.db.query(Worker).filter(Worker.status == "active").count()

    def _absenteeism_trend(
        self,
        start: date,
        end: date,
        site_id: str | None,
        contractor_id: str | None,
        expected_workers: int,
    ) -> list[dict]:
        trend = []
        current = start
        while current <= end:
            day_start = datetime.combine(current, datetime.min.time(), tzinfo=timezone.utc)
            day_end = datetime.combine(current, datetime.max.time(), tzinfo=timezone.utc)

            q = self.db.query(Shift.worker_id).filter(
                Shift.checkin_at >= day_start,
                Shift.checkin_at <= day_end,
            )
            if site_id:
                q = q.filter(Shift.site_id == site_id)
            if contractor_id:
                q = q.filter(Shift.contractor_id == contractor_id)

            present = len({row[0] for row in q.distinct().all()})
            absenteeism = (
                round(((expected_workers - present) / expected_workers) * 100, 2)
                if expected_workers > 0
                else 0.0
            )
            trend.append({
                "date": current.isoformat(),
                "present": present,
                "absenteeism_rate": max(0.0, absenteeism),
            })
            current += timedelta(days=1)
        return trend

    def _group_productivity(self, shifts: list[Shift], field: str) -> list[dict]:
        groups: dict[str, dict] = defaultdict(
            lambda: {"hours_worked": 0.0, "overtime_hours": 0.0, "worker_ids": set()},
        )
        for shift in shifts:
            key = getattr(shift, field)
            groups[key]["hours_worked"] += shift.hours_worked or 0
            groups[key]["overtime_hours"] += shift.overtime_hours or 0
            groups[key]["worker_ids"].add(shift.worker_id)

        return [
            {
                field: key,
                "workers": len(data["worker_ids"]),
                "hours_worked": round(data["hours_worked"], 2),
                "overtime_hours": round(data["overtime_hours"], 2),
            }
            for key, data in sorted(groups.items())
        ]

    def _group_by_skill_grade(self, shifts: list[Shift]) -> list[dict]:
        worker_ids = {s.worker_id for s in shifts}
        if not worker_ids:
            return []

        workers = {
            w.id: w.skill_grade or "unskilled"
            for w in self.db.query(Worker).filter(Worker.id.in_(worker_ids)).all()
        }

        grades: dict[str, dict] = defaultdict(
            lambda: {"hours_worked": 0.0, "worker_ids": set()},
        )
        for shift in shifts:
            grade = workers.get(shift.worker_id, "unskilled")
            grades[grade]["hours_worked"] += shift.hours_worked or 0
            grades[grade]["worker_ids"].add(shift.worker_id)

        return [
            {
                "skill_grade": grade,
                "workers": len(data["worker_ids"]),
                "hours_worked": round(data["hours_worked"], 2),
            }
            for grade, data in sorted(grades.items())
        ]

    def _filing_compliance_pct(
        self, filings: list[StatutoryFiling], filing_type: str,
    ) -> float:
        typed = [f for f in filings if f.filing_type == filing_type]
        if not typed:
            return 100.0
        on_time = sum(
            1 for f in typed
            if f.status == "submitted"
            and (
                not f.due_date
                or (
                    f.submitted_at
                    and _as_utc(f.submitted_at) <= _as_utc(f.due_date)
                )
            )
        )
        return round((on_time / len(typed)) * 100, 2)

    def _overall_filing_timeliness(self, filings: list[StatutoryFiling]) -> float:
        if not filings:
            return 100.0
        on_time = sum(
            1 for f in filings
            if f.status == "submitted"
            and (
                not f.due_date
                or (
                    f.submitted_at
                    and _as_utc(f.submitted_at) <= _as_utc(f.due_date)
                )
            )
        )
        return round((on_time / len(filings)) * 100, 2)

    def _esi_coverage_pct(self) -> float:
        total_workers = self.db.query(Worker).filter(Worker.status == "active").count()
        if total_workers == 0:
            return 100.0

        with_esic = self.db.query(Worker).filter(
            Worker.status == "active",
            Worker.esic_number.isnot(None),
            Worker.esic_number != "",
        ).count()

        recent_lines = (
            self.db.query(WageRunLine.worker_id)
            .join(WageRun)
            .filter(
                WageRun.status.in_(["approved", "disbursed"]),
                WageRunLine.esic_employee > 0,
            )
            .distinct()
            .count()
        )

        covered = max(with_esic, recent_lines)
        return round((covered / total_workers) * 100, 2)

    def _site_compliance_scores(self, employer_id: str | None) -> list[dict]:
        site_q = self.db.query(Site)
        if employer_id:
            site_q = site_q.filter(Site.employer_id == employer_id)
        sites = site_q.all()

        results = []
        for site in sites:
            open_flags = self.db.query(ComplianceFlag).filter(
                ComplianceFlag.site_id == site.id,
                ComplianceFlag.status == "open",
            ).count()

            incidents = self.db.query(Incident).filter(
                Incident.site_id == site.id,
                Incident.is_emergency == 1,
            ).count()

            score = max(0, 100 - (open_flags * 8) - (incidents * 10))
            results.append({
                "site_id": site.id,
                "site_name": site.name,
                "score": score,
            })

        return results

    def _compliance_snapshot(
        self,
        employer_id: str | None,
        site_id: str | None,
        as_of: datetime,
    ) -> dict:
        filing_q = self.db.query(StatutoryFiling)
        if employer_id:
            filing_q = filing_q.filter(StatutoryFiling.employer_id == employer_id)
        filings = [
            f for f in filing_q.all()
            if not f.created_at or _as_utc(f.created_at) <= as_of
        ]

        epfo_pct = self._filing_compliance_pct(filings, "epf")
        esi_pct = self._filing_compliance_pct(filings, "esi")
        tds_pct = self._filing_compliance_pct(filings, "tds")
        pt_pct = self._filing_compliance_pct(filings, "pt")

        flag_q = self.db.query(ComplianceFlag).filter(
            ComplianceFlag.created_at <= as_of,
            or_(
                ComplianceFlag.resolved_at.is_(None),
                ComplianceFlag.resolved_at > as_of,
            ),
        )
        if employer_id:
            flag_q = flag_q.filter(ComplianceFlag.employer_id == employer_id)
        if site_id:
            flag_q = flag_q.filter(ComplianceFlag.site_id == site_id)
        open_flags = flag_q.count()

        overdue_count = sum(
            1 for f in filings
            if f.status in ("draft", "overdue")
            and f.due_date
            and _as_utc(f.due_date) < as_of
            and (not f.submitted_at or _as_utc(f.submitted_at) > as_of)
        )

        esi_coverage_pct = self._esi_coverage_pct()

        audit_valid = True
        if as_of.date() >= datetime.now(timezone.utc).date():
            audit_valid = AuditService(self.db).integrity_report()["all_valid"]

        grievance_q = self.db.query(Grievance).filter(
            Grievance.created_at <= as_of,
            or_(
                Grievance.resolved_at.is_(None),
                Grievance.resolved_at > as_of,
            ),
        )
        open_grievances = grievance_q.count()

        incident_q = self.db.query(Incident).filter(
            Incident.created_at <= as_of,
            Incident.is_emergency == 1,
        )
        if site_id:
            incident_q = incident_q.filter(Incident.site_id == site_id)
        emergency_incidents = incident_q.count()

        score_components = {
            "epfo_compliance": epfo_pct,
            "esi_filing_compliance": esi_pct,
            "tds_compliance": tds_pct,
            "pt_compliance": pt_pct,
            "esi_coverage": esi_coverage_pct,
            "filing_timeliness": self._overall_filing_timeliness(filings),
            "flag_penalty": max(0, 100 - (open_flags * 5)),
            "overdue_penalty": max(0, 100 - (overdue_count * 10)),
            "audit_integrity": 100 if audit_valid else 0,
            "grievance_health": max(0, 100 - (open_grievances * 2)),
            "incident_health": max(0, 100 - (emergency_incidents * 5)),
        }

        weights = {
            "epfo_compliance": 0.13,
            "esi_filing_compliance": 0.09,
            "tds_compliance": 0.09,
            "pt_compliance": 0.09,
            "esi_coverage": 0.09,
            "filing_timeliness": 0.09,
            "flag_penalty": 0.09,
            "overdue_penalty": 0.09,
            "audit_integrity": 0.09,
            "grievance_health": 0.065,
            "incident_health": 0.065,
        }

        compliance_score = min(
            100.0,
            round(sum(score_components[k] * weights[k] for k in weights), 1),
        )

        return {
            "compliance_score": compliance_score,
            "score_components": score_components,
            "open_flags": open_flags,
            "overdue_filings": overdue_count,
            "audit_chain_valid": audit_valid,
            "epfo_compliance_pct": epfo_pct,
            "esi_filing_compliance_pct": esi_pct,
            "tds_compliance_pct": tds_pct,
            "pt_compliance_pct": pt_pct,
            "esi_coverage_pct": esi_coverage_pct,
        }


def today_date() -> date:
    return datetime.now(timezone.utc).date()
