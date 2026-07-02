from datetime import date

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.deps import get_current_user
from epic1_core_data_models.models.user import User

from epic11_analytics.schemas.analytics import (
    WorkforceProductivityResponse,
    ComplianceHealthResponse,
    ComplianceScoreTrendResponse,
    DemandForecastResponse,
    DemandForecastMLResponse,
    AttritionRiskResponse,
    AttritionRiskMLResponse,
)
from epic11_analytics.services.analytics import AnalyticsService
from epic11_analytics.services.ml_models import AnalyticsMLService
from epic11_analytics.services.export import ExportService

router = APIRouter()

_EXPORT_HANDLERS = {
    "workforce": {
        "csv": ExportService.workforce_csv,
        "pdf": ExportService.workforce_pdf,
    },
    "compliance": {
        "csv": ExportService.compliance_csv,
        "pdf": ExportService.compliance_pdf,
    },
    "compliance-trend": {
        "csv": ExportService.compliance_trend_csv,
        "pdf": ExportService.compliance_trend_pdf,
    },
    "attrition": {
        "csv": ExportService.attrition_csv,
        "pdf": ExportService.attrition_pdf,
    },
    "demand-forecast": {
        "csv": ExportService.demand_forecast_csv,
        "pdf": ExportService.demand_forecast_pdf,
    },
}


def _file_response(content: bytes, filename: str, media_type: str) -> Response:
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/workforce", response_model=WorkforceProductivityResponse)
def get_workforce_productivity(
    site_id: str | None = Query(None),
    contractor_id: str | None = Query(None),
    date_from: date | None = Query(None),
    date_to: date | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AnalyticsService(db)
    return svc.workforce_productivity(
        site_id=site_id,
        contractor_id=contractor_id,
        date_from=date_from,
        date_to=date_to,
    )


@router.get("/compliance", response_model=ComplianceHealthResponse)
def get_compliance_health(
    employer_id: str | None = Query(None),
    site_id: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AnalyticsService(db)
    return svc.compliance_health(employer_id=employer_id, site_id=site_id)


@router.get("/compliance/trend", response_model=ComplianceScoreTrendResponse)
def get_compliance_score_trend(
    employer_id: str | None = Query(None),
    site_id: str | None = Query(None),
    days: int = Query(90, ge=30, le=90),
    view: int | None = Query(None, description="Shortcut: 30, 60, or 90 day window"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AnalyticsService(db)
    result = svc.compliance_score_trend(
        employer_id=employer_id, site_id=site_id, days=days,
    )
    if view in (30, 60, 90):
        key = f"view_{view}"
        result["trend"] = result[key]
    return result


@router.get("/demand-forecast/ml", response_model=DemandForecastMLResponse)
def get_demand_forecast_ml(
    site_id: str = Query(...),
    horizon_days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AnalyticsMLService(db)
    return svc.demand_forecast_ml(site_id=site_id, horizon_days=horizon_days)


@router.get("/demand-forecast", response_model=DemandForecastResponse)
def get_demand_forecast(
    site_id: str = Query(...),
    horizon_days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AnalyticsService(db)
    return svc.demand_forecast(site_id=site_id, horizon_days=horizon_days)


@router.get("/attrition-risk/ml", response_model=AttritionRiskMLResponse)
def get_attrition_risk_ml(
    site_id: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AnalyticsMLService(db)
    return svc.attrition_risk_ml(site_id=site_id)


@router.get("/attrition-risk", response_model=AttritionRiskResponse)
def get_attrition_risk(
    site_id: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AnalyticsService(db)
    return svc.attrition_risk(site_id=site_id)


@router.get("/export/{report_type}")
def export_analytics_report(
    report_type: str,
    format: str = Query("csv", pattern="^(csv|pdf)$"),
    site_id: str | None = Query(None),
    contractor_id: str | None = Query(None),
    employer_id: str | None = Query(None),
    horizon_days: int = Query(7, ge=1, le=30),
    days: int = Query(90, ge=30, le=90),
    use_ml: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    analytics = AnalyticsService(db)
    ml = AnalyticsMLService(db)

    if report_type == "workforce":
        data = analytics.workforce_productivity(
            site_id=site_id, contractor_id=contractor_id,
        )
    elif report_type == "compliance":
        data = analytics.compliance_health(employer_id=employer_id, site_id=site_id)
    elif report_type == "compliance-trend":
        data = analytics.compliance_score_trend(
            employer_id=employer_id, site_id=site_id, days=days,
        )
    elif report_type == "attrition":
        data = (
            ml.attrition_risk_ml(site_id=site_id)
            if use_ml
            else analytics.attrition_risk(site_id=site_id)
        )
    elif report_type == "demand-forecast":
        if not site_id:
            from epic1_core_data_models.core.exceptions import BusinessRuleViolation
            raise BusinessRuleViolation("site_id is required for demand-forecast export")
        data = (
            ml.demand_forecast_ml(site_id=site_id, horizon_days=horizon_days)
            if use_ml
            else analytics.demand_forecast(site_id=site_id, horizon_days=horizon_days)
        )
    else:
        from epic1_core_data_models.core.exceptions import NotFound
        raise NotFound(f"Unknown report type: {report_type}")

    handlers = _EXPORT_HANDLERS.get(report_type)
    if not handlers:
        from epic1_core_data_models.core.exceptions import NotFound
        raise NotFound(f"Unknown report type: {report_type}")

    content = handlers[format](data)
    media = "text/csv" if format == "csv" else "application/pdf"
    return _file_response(content, f"{report_type}.{format}", media)
