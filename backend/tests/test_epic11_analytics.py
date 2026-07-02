import pytest
from datetime import datetime, timezone, timedelta, date
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from epic1_core_data_models.database import Base, get_db
from epic1_core_data_models.models.user import User, UserType
from epic1_core_data_models.models.employer import PrincipalEmployer
from epic1_core_data_models.models.site import Site
from epic1_core_data_models.models.contractor import Contractor
from epic1_core_data_models.models.worker import Worker, WorkerContractorLink
from epic1_core_data_models.models.attendance import Shift
from epic1_core_data_models.models.compliance import StatutoryFiling, ComplianceFlag
from epic1_core_data_models.models.grievance import Grievance
from epic1_core_data_models.core.deps import get_current_user
from app.main import app

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


mock_user = User(
    id="usr_analytics",
    email="analytics@example.com",
    phone="8888888888",
    password_hash="hash",
    full_name="Analytics Admin",
    user_type=UserType.SYSTEM_ADMIN,
    is_active=True,
    is_verified=True,
)


def override_get_current_user():
    return mock_user


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

client = TestClient(app)


@pytest.fixture(autouse=True)
def seed_data():
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_get_current_user

    db = TestingSessionLocal()
    for table in reversed(Base.metadata.sorted_tables):
        db.execute(table.delete())
    db.commit()

    user = User(
        id="usr_analytics",
        email="analytics@example.com",
        phone="8888888888",
        password_hash="hash",
        full_name="Analytics Admin",
        user_type=UserType.SYSTEM_ADMIN,
        is_active=True,
        is_verified=True,
    )
    db.add(user)

    contractor_user = User(
        id="usr_contractor",
        email="contractor@example.com",
        phone="7777777777",
        password_hash="hash",
        full_name="Contractor Admin",
        user_type=UserType.CONTRACTOR,
        is_active=True,
        is_verified=True,
    )
    db.add(contractor_user)

    employer = PrincipalEmployer(
        id="emp_001",
        user_id="usr_analytics",
        legal_name="BuildCo",
        registration_number="REG001",
        state="Karnataka",
        industry="construction",
    )
    db.add(employer)

    contractor = Contractor(
        id="ctr_001",
        user_id="usr_contractor",
        legal_name="LabourCo",
    )
    db.add(contractor)

    site = Site(
        id="site_001",
        employer_id="emp_001",
        name="Site Alpha",
        state="Karnataka",
        site_type="construction",
    )
    db.add(site)
    db.flush()

    worker1 = Worker(
        id="wrk_001",
        full_name="Ramesh",
        skill_grade="unskilled",
        status="active",
        esic_number="ESIC123",
    )
    worker2 = Worker(
        id="wrk_002",
        full_name="Suresh",
        skill_grade="semi_skilled",
        status="active",
    )
    db.add_all([worker1, worker2])

    now = datetime.now(timezone.utc)
    db.add(WorkerContractorLink(
        worker_id="wrk_001",
        contractor_id="ctr_001",
        site_id="site_001",
        start_date=now.date(),
        status="active",
    ))
    db.add(WorkerContractorLink(
        worker_id="wrk_002",
        contractor_id="ctr_001",
        site_id="site_001",
        start_date=now.date(),
        status="active",
    ))

    today_noon = datetime.combine(now.date(), datetime.min.time(), tzinfo=timezone.utc) + timedelta(hours=12)
    yesterday_noon = today_noon - timedelta(days=1)

    db.add(Shift(
        worker_id="wrk_001",
        site_id="site_001",
        contractor_id="ctr_001",
        checkin_at=today_noon,
        checkout_at=today_noon + timedelta(hours=9),
        hours_worked=8.0,
        overtime_hours=1.0,
        status="completed",
    ))
    db.add(Shift(
        worker_id="wrk_002",
        site_id="site_001",
        contractor_id="ctr_001",
        checkin_at=yesterday_noon,
        checkout_at=yesterday_noon + timedelta(hours=8),
        hours_worked=8.0,
        overtime_hours=0.0,
        status="completed",
    ))

    db.add(StatutoryFiling(
        employer_id="emp_001",
        filing_type="epf",
        period_month=5,
        period_year=2026,
        status="submitted",
        submitted_at=now - timedelta(days=5),
        due_date=now + timedelta(days=10),
    ))
    db.add(StatutoryFiling(
        employer_id="emp_001",
        filing_type="esi",
        period_month=5,
        period_year=2026,
        status="draft",
        due_date=now - timedelta(days=2),
    ))

    db.add(ComplianceFlag(
        site_id="site_001",
        employer_id="emp_001",
        flag_type="break_violation",
        severity="medium",
        description="Missed break on shift",
        status="open",
    ))

    db.add(Grievance(
        worker_id="wrk_002",
        category="wages",
        description="Delayed payment",
        tracking_id="GRV001",
        status="open",
    ))

    db.commit()
    db.close()
    yield


def test_workforce_productivity():
    resp = client.get("/api/v1/analytics/workforce?site_id=site_001")
    assert resp.status_code == 200
    data = resp.json()
    assert data["active_workers_today"] >= 1
    assert data["total_hours_worked"] >= 8.0
    assert data["overtime_percent"] > 0
    assert len(data["absenteeism_trend"]) == 7
    assert len(data["by_site"]) >= 1
    assert len(data["by_skill_grade"]) >= 1


def test_compliance_health():
    resp = client.get("/api/v1/analytics/compliance?employer_id=emp_001")
    assert resp.status_code == 200
    data = resp.json()
    assert 0 <= data["compliance_score"] <= 100
    assert data["epfo_compliance_pct"] == 100.0
    assert data["pending_flags"] == 1
    assert data["overdue_filings"] == 1
    assert data["audit_chain_valid"] is True
    assert "score_components" in data
    assert len(data["site_scores"]) == 1


def test_compliance_alerts_low_score_site():
    db = TestingSessionLocal()
    for _ in range(8):
        db.add(ComplianceFlag(
            site_id="site_001",
            employer_id="emp_001",
            flag_type="test_flag",
            severity="high",
            description="Test",
            status="open",
        ))
    db.commit()
    db.close()

    resp = client.get("/api/v1/analytics/compliance?employer_id=emp_001")
    data = resp.json()
    assert len(data["sites_below_threshold"]) >= 1
    assert data["sites_below_threshold"][0]["score"] < 60


def test_demand_forecast():
    resp = client.get("/api/v1/analytics/demand-forecast?site_id=site_001&horizon_days=7")
    assert resp.status_code == 200
    data = resp.json()
    assert data["site_id"] == "site_001"
    assert len(data["forecasts"]) == 7
    assert data["forecasts"][0]["total_recommended"] >= 0


def test_demand_forecast_invalid_site():
    resp = client.get("/api/v1/analytics/demand-forecast?site_id=site_missing")
    assert resp.status_code == 404


def test_attrition_risk_flags_worker():
    resp = client.get("/api/v1/analytics/attrition-risk?site_id=site_001")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_flagged"] >= 1
    flagged_ids = {w["worker_id"] for w in data["at_risk_workers"]}
    assert "wrk_002" in flagged_ids
    worker = next(w for w in data["at_risk_workers"] if w["worker_id"] == "wrk_002")
    assert len(worker["top_factors"]) >= 1
    assert any(f["factor"] == "open_grievances" for f in worker["top_factors"])


def test_compliance_score_trend():
    resp = client.get("/api/v1/analytics/compliance/trend?employer_id=emp_001&days=90")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["trend"]) == 91
    assert len(data["view_30"]) == 31
    assert len(data["view_60"]) == 61
    assert len(data["view_90"]) == 91
    assert "current_score" in data


def test_compliance_trend_view_filter():
    resp = client.get("/api/v1/analytics/compliance/trend?employer_id=emp_001&view=30")
    assert resp.status_code == 200
    assert len(resp.json()["trend"]) == 31


def test_demand_forecast_ml():
    resp = client.get("/api/v1/analytics/demand-forecast/ml?site_id=site_001")
    assert resp.status_code == 200
    data = resp.json()
    assert data["site_id"] == "site_001"
    assert data["model_type"] in ("linear_regression", "heuristic_fallback")
    assert len(data["forecasts"]) == 7
    assert "model_metrics" in data


def test_attrition_risk_ml():
    resp = client.get("/api/v1/analytics/attrition-risk/ml?site_id=site_001")
    assert resp.status_code == 200
    data = resp.json()
    assert "model_type" in data
    assert "model_metrics" in data


def test_export_workforce_csv():
    resp = client.get("/api/v1/analytics/export/workforce?format=csv&site_id=site_001")
    assert resp.status_code == 200
    assert "text/csv" in resp.headers["content-type"]
    assert b"attendance_rate" in resp.content


def test_export_compliance_pdf():
    resp = client.get("/api/v1/analytics/export/compliance?format=pdf&employer_id=emp_001")
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert resp.content[:4] == b"%PDF"


def test_export_compliance_trend_csv():
    resp = client.get(
        "/api/v1/analytics/export/compliance-trend?format=csv&employer_id=emp_001&days=30"
    )
    assert resp.status_code == 200
    assert b"score" in resp.content


def test_export_attrition_ml_csv():
    resp = client.get(
        "/api/v1/analytics/export/attrition?format=csv&site_id=site_001&use_ml=true"
    )
    assert resp.status_code == 200
    assert b"worker_id" in resp.content
