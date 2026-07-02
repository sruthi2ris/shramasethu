from pydantic import BaseModel, Field


class AbsenteeismDay(BaseModel):
    date: str
    present: int
    absenteeism_rate: float


class ProductivityBreakdown(BaseModel):
    workers: int
    hours_worked: float
    overtime_hours: float | None = None


class SkillGradeBreakdown(BaseModel):
    skill_grade: str
    workers: int
    hours_worked: float


class WorkforceProductivityResponse(BaseModel):
    date_from: str
    date_to: str
    active_workers_today: int
    expected_workers: int
    attendance_rate: float
    total_hours_worked: float
    overtime_hours: float
    overtime_percent: float
    absenteeism_trend: list[AbsenteeismDay]
    by_site: list[dict]
    by_contractor: list[dict]
    by_skill_grade: list[SkillGradeBreakdown]


class SiteComplianceScore(BaseModel):
    site_id: str
    site_name: str
    score: float


class ComplianceHealthResponse(BaseModel):
    compliance_score: float
    epfo_compliance_pct: float
    esi_coverage_pct: float
    tds_accuracy_pct: float
    pt_filing_status_pct: float
    pending_flags: int
    overdue_filings: int
    audit_chain_valid: bool
    score_components: dict[str, float]
    sites_below_threshold: list[SiteComplianceScore]
    site_scores: list[SiteComplianceScore]
    alert_threshold: int = Field(default=60)


class DemandForecastDay(BaseModel):
    date: str
    day_of_week: int
    recommended_headcount: dict[str, int]
    total_recommended: int


class DemandForecastResponse(BaseModel):
    site_id: str
    horizon_days: int
    lookback_days: int
    forecasts: list[DemandForecastDay]


class AttritionFactor(BaseModel):
    factor: str
    detail: str
    weight: int


class AtRiskWorker(BaseModel):
    worker_id: str
    worker_name: str
    skill_grade: str | None
    risk_score: int
    top_factors: list[AttritionFactor]


class AttritionRiskResponse(BaseModel):
    site_id: str | None
    total_flagged: int
    at_risk_workers: list[AtRiskWorker]


class ComplianceTrendPoint(BaseModel):
    date: str
    score: float


class ComplianceScoreTrendResponse(BaseModel):
    employer_id: str | None
    site_id: str | None
    days: int
    trend: list[ComplianceTrendPoint]
    view_30: list[ComplianceTrendPoint]
    view_60: list[ComplianceTrendPoint]
    view_90: list[ComplianceTrendPoint]
    current_score: float
    alert_threshold: int = Field(default=60)


class MLForecastDay(DemandForecastDay):
    predicted_headcount: int | None = None


class DemandForecastMLResponse(BaseModel):
    site_id: str
    horizon_days: int
    lookback_days: int
    model_type: str
    model_metrics: dict
    forecasts: list[MLForecastDay]


class MLAtRiskWorker(AtRiskWorker):
    ml_probability: float | None = None


class AttritionRiskMLResponse(BaseModel):
    site_id: str | None
    model_type: str
    total_flagged: int
    at_risk_workers: list[MLAtRiskWorker]
    model_metrics: dict
