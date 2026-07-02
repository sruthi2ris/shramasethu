import csv
import io
from datetime import datetime, timezone

from epic1_core_data_models.models.base import generate_id

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False


class ExportService:
    BRAND = "Shram Sethu / DailyWagePlatform"

    @classmethod
    def _report_meta(cls) -> dict:
        return {
            "report_id": generate_id("RPT_", 8),
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
            "brand": cls.BRAND,
        }

    @classmethod
    def workforce_csv(cls, data: dict) -> bytes:
        buf = io.StringIO()
        writer = csv.writer(buf, quoting=csv.QUOTE_MINIMAL)
        meta = cls._report_meta()
        writer.writerow(["report_id", meta["report_id"]])
        writer.writerow(["generated_at", meta["generated_at"]])
        writer.writerow([])
        writer.writerow(["metric", "value"])
        writer.writerow(["date_from", data["date_from"]])
        writer.writerow(["date_to", data["date_to"]])
        writer.writerow(["active_workers_today", data["active_workers_today"]])
        writer.writerow(["expected_workers", data["expected_workers"]])
        writer.writerow(["attendance_rate", f"{data['attendance_rate']:.2f}"])
        writer.writerow(["total_hours_worked", f"{data['total_hours_worked']:.2f}"])
        writer.writerow(["overtime_hours", f"{data['overtime_hours']:.2f}"])
        writer.writerow(["overtime_percent", f"{data['overtime_percent']:.2f}"])
        writer.writerow([])
        writer.writerow(["date", "present", "absenteeism_rate"])
        for row in data["absenteeism_trend"]:
            writer.writerow([row["date"], row["present"], f"{row['absenteeism_rate']:.2f}"])
        writer.writerow([])
        writer.writerow(["skill_grade", "workers", "hours_worked"])
        for row in data["by_skill_grade"]:
            writer.writerow([row["skill_grade"], row["workers"], f"{row['hours_worked']:.2f}"])
        return buf.getvalue().encode("utf-8-sig")

    @classmethod
    def compliance_csv(cls, data: dict) -> bytes:
        buf = io.StringIO()
        writer = csv.writer(buf, quoting=csv.QUOTE_MINIMAL)
        meta = cls._report_meta()
        writer.writerow(["report_id", meta["report_id"]])
        writer.writerow(["generated_at", meta["generated_at"]])
        writer.writerow([])
        writer.writerow(["metric", "value"])
        for key in (
            "compliance_score", "epfo_compliance_pct", "esi_coverage_pct",
            "tds_accuracy_pct", "pt_filing_status_pct", "pending_flags",
            "overdue_filings", "audit_chain_valid", "alert_threshold",
        ):
            writer.writerow([key, data[key]])
        writer.writerow([])
        writer.writerow(["site_id", "site_name", "score"])
        for site in data["site_scores"]:
            writer.writerow([site["site_id"], site["site_name"], f"{site['score']:.1f}"])
        return buf.getvalue().encode("utf-8-sig")

    @classmethod
    def compliance_trend_csv(cls, data: dict) -> bytes:
        buf = io.StringIO()
        writer = csv.writer(buf, quoting=csv.QUOTE_MINIMAL)
        meta = cls._report_meta()
        writer.writerow(["report_id", meta["report_id"]])
        writer.writerow(["generated_at", meta["generated_at"]])
        writer.writerow(["employer_id", data.get("employer_id") or ""])
        writer.writerow([])
        writer.writerow(["date", "score"])
        for point in data["trend"]:
            writer.writerow([point["date"], f"{point['score']:.1f}"])
        return buf.getvalue().encode("utf-8-sig")

    @classmethod
    def attrition_csv(cls, data: dict) -> bytes:
        buf = io.StringIO()
        writer = csv.writer(buf, quoting=csv.QUOTE_MINIMAL)
        meta = cls._report_meta()
        writer.writerow(["report_id", meta["report_id"]])
        writer.writerow(["generated_at", meta["generated_at"]])
        writer.writerow([])
        writer.writerow([
            "worker_id", "worker_name", "skill_grade", "risk_score", "top_factors",
        ])
        for worker in data["at_risk_workers"]:
            factors = "; ".join(f["factor"] for f in worker["top_factors"])
            writer.writerow([
                worker["worker_id"],
                worker["worker_name"],
                worker.get("skill_grade") or "",
                worker["risk_score"],
                factors,
            ])
        return buf.getvalue().encode("utf-8-sig")

    @classmethod
    def demand_forecast_csv(cls, data: dict) -> bytes:
        buf = io.StringIO()
        writer = csv.writer(buf, quoting=csv.QUOTE_MINIMAL)
        meta = cls._report_meta()
        writer.writerow(["report_id", meta["report_id"]])
        writer.writerow(["generated_at", meta["generated_at"]])
        writer.writerow(["site_id", data["site_id"]])
        writer.writerow(["model_type", data.get("model_type", "heuristic")])
        writer.writerow([])
        writer.writerow(["date", "day_of_week", "total_recommended", "by_skill_grade"])
        for row in data["forecasts"]:
            grades = "; ".join(f"{k}:{v}" for k, v in row["recommended_headcount"].items())
            writer.writerow([
                row["date"], row["day_of_week"], row["total_recommended"], grades,
            ])
        return buf.getvalue().encode("utf-8-sig")

    @classmethod
    def audit_logs_csv(cls, logs: list) -> bytes:
        buf = io.StringIO()
        writer = csv.writer(buf, quoting=csv.QUOTE_MINIMAL)
        meta = cls._report_meta()
        writer.writerow(["report_id", meta["report_id"]])
        writer.writerow(["generated_at", meta["generated_at"]])
        writer.writerow([])
        writer.writerow([
            "id", "sequence_id", "actor_id", "action_type", "entity_type",
            "entity_id", "server_timestamp", "entry_hash",
        ])
        for log in logs:
            ts = log.server_timestamp
            if hasattr(ts, "strftime"):
                ts = ts.strftime("%Y-%m-%d %H:%M:%S")
            writer.writerow([
                log.id, log.sequence_id, log.actor_id, log.action_type,
                log.entity_type, log.entity_id or "", ts, log.entry_hash,
            ])
        return buf.getvalue().encode("utf-8-sig")

    @classmethod
    def _pdf_document(cls, title: str, rows: list[list[str]]) -> bytes:
        if not HAS_REPORTLAB:
            raise RuntimeError("reportlab is required for PDF export")

        meta = cls._report_meta()
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = [
            Paragraph(cls.BRAND, styles["Title"]),
            Paragraph(title, styles["Heading2"]),
            Paragraph(f"Report ID: {meta['report_id']}", styles["Normal"]),
            Paragraph(f"Generated: {meta['generated_at']} UTC", styles["Normal"]),
            Spacer(1, 0.5 * cm),
        ]

        if rows:
            table = Table(rows, repeatRows=1)
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a5276")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6f7")]),
            ]))
            story.append(table)

        doc.build(story, onFirstPage=cls._page_footer, onLaterPages=cls._page_footer)
        return buffer.getvalue()

    @staticmethod
    def _page_footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.drawString(2 * cm, 1 * cm, f"Page {doc.page}")
        canvas.restoreState()

    @classmethod
    def workforce_pdf(cls, data: dict) -> bytes:
        rows = [
            ["Metric", "Value"],
            ["Date range", f"{data['date_from']} to {data['date_to']}"],
            ["Active workers today", str(data["active_workers_today"])],
            ["Attendance rate (%)", f"{data['attendance_rate']:.2f}"],
            ["Total hours", f"{data['total_hours_worked']:.2f}"],
            ["Overtime (%)", f"{data['overtime_percent']:.2f}"],
        ]
        return cls._pdf_document("Workforce Productivity Report", rows)

    @classmethod
    def compliance_pdf(cls, data: dict) -> bytes:
        rows = [
            ["Metric", "Value"],
            ["Compliance score", f"{data['compliance_score']:.1f}"],
            ["EPFO compliance (%)", f"{data['epfo_compliance_pct']:.2f}"],
            ["ESI coverage (%)", f"{data['esi_coverage_pct']:.2f}"],
            ["TDS accuracy (%)", f"{data['tds_accuracy_pct']:.2f}"],
            ["Pending flags", str(data["pending_flags"])],
            ["Overdue filings", str(data["overdue_filings"])],
        ]
        return cls._pdf_document("Compliance Health Report", rows)

    @classmethod
    def compliance_trend_pdf(cls, data: dict) -> bytes:
        rows = [["Date", "Score"]] + [
            [p["date"], f"{p['score']:.1f}"] for p in data["trend"][-30:]
        ]
        return cls._pdf_document("Compliance Score Trend (30-day view)", rows)

    @classmethod
    def attrition_pdf(cls, data: dict) -> bytes:
        rows = [["Worker", "Grade", "Risk score", "Factors"]]
        for w in data["at_risk_workers"][:50]:
            factors = ", ".join(f["factor"] for f in w["top_factors"])
            rows.append([w["worker_name"], w.get("skill_grade") or "", str(w["risk_score"]), factors])
        return cls._pdf_document("Attrition Risk Report", rows)

    @classmethod
    def demand_forecast_pdf(cls, data: dict) -> bytes:
        rows = [["Date", "Total headcount", "Model"]]
        model = data.get("model_type", "heuristic")
        for f in data["forecasts"]:
            rows.append([f["date"], str(f["total_recommended"]), model])
        return cls._pdf_document("Demand Forecast Report", rows)

    @classmethod
    def audit_logs_pdf(cls, logs: list) -> bytes:
        rows = [["Seq", "Actor", "Action", "Entity", "Timestamp"]]
        for log in logs[:100]:
            ts = log.server_timestamp
            if hasattr(ts, "strftime"):
                ts = ts.strftime("%Y-%m-%d %H:%M:%S")
            rows.append([
                str(log.sequence_id), log.actor_id, log.action_type,
                log.entity_type, str(ts),
            ])
        return cls._pdf_document("Audit Log Export", rows)
