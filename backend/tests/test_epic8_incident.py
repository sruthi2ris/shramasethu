import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from epic1_core_data_models.database import Base, get_db
from epic1_core_data_models.models.employer import PrincipalEmployer
from epic1_core_data_models.models.site import Site
from epic1_core_data_models.models.worker import Worker
from epic1_core_data_models.models.user import User, UserType
from epic1_core_data_models.core.deps import get_current_user
from app.main import app

from sqlalchemy.pool import StaticPool

# Setup test DB
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
Base.metadata.create_all(bind=engine)


# Dependency overrides
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Mock current user
mock_user = User(
    id="usr_123",
    email="test@example.com",
    phone="1234567890",
    password_hash="hash",
    full_name="Test User",
    user_type=UserType.SYSTEM_ADMIN,
    is_active=True,
    is_verified=True
)


def override_get_current_user():
    return mock_user

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_data():
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_get_current_user
    # Clear tables
    db = TestingSessionLocal()
    db.query(Base.metadata.tables["incidents"]).delete()
    db.query(Base.metadata.tables["workers"]).delete()
    db.query(Base.metadata.tables["sites"]).delete()
    db.query(Base.metadata.tables["principal_employers"]).delete()
    db.query(Base.metadata.tables["users"]).delete()
    db.commit()

    # Seed initial user for Principal Employer dependency
    user = User(
        id="usr_123",
        email="test@example.com",
        phone="1234567890",
        password_hash="hash",
        full_name="Test User",
        user_type=UserType.SYSTEM_ADMIN,
        is_active=True,
        is_verified=True
    )
    db.add(user)
    db.flush()

    # Seed initial entities
    employer = PrincipalEmployer(
        id="emp_123",
        user_id="usr_123",
        legal_name="Test Corp",
        registration_number="REG123",
        state="Karnataka",
        industry="construction"
    )
    db.add(employer)
    db.flush()

    site = Site(
        id="site_123",
        employer_id="emp_123",
        name="Construction Site A",
        state="Karnataka",
        site_type="construction"
    )
    db.add(site)
    db.flush()

    worker = Worker(
        id="wrk_123",
        full_name="Rajesh Kumar",
        skill_grade="unskilled",
        status="active"
    )
    db.add(worker)
    db.commit()
    db.close()



def test_report_minor_incident():
    payload = {
        "site_id": "site_123",
        "reported_by": "wrk_123",
        "category": "hazard",
        "description": "Minor water leak in basement",
        "incident_datetime": datetime.now(timezone.utc).isoformat()
    }
    response = client.post("/api/v1/incidents", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["category"] == "hazard"
    assert data["severity"] == "moderate"  # classified as moderate due to 'leak'
    assert data["is_emergency"] == 0
    assert data["insurance_claim_filed"] == 0


def test_report_critical_incident_by_category():
    payload = {
        "site_id": "site_123",
        "reported_by": "wrk_123",
        "category": "fire",
        "description": "Small sparks observed on the main panel",
        "incident_datetime": datetime.now(timezone.utc).isoformat()
    }
    response = client.post("/api/v1/incidents", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["category"] == "fire"
    assert data["severity"] == "critical"
    assert data["is_emergency"] == 1
    assert data["reported_to_p1_at"] is not None
    assert data["reported_to_p4_at"] is not None


def test_report_critical_incident_by_keywords():
    payload = {
        "site_id": "site_123",
        "reported_by": "wrk_123",
        "category": "near_miss",
        "description": "Scaffolding collapse occurred during lunch break",
        "incident_datetime": datetime.now(timezone.utc).isoformat()
    }
    response = client.post("/api/v1/incidents", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["severity"] == "critical"  # 'collapse' is a critical keyword
    assert data["is_emergency"] == 1
    assert data["insurance_claim_filed"] == 1
    assert data["insurance_claim_id"].startswith("CLM_")
    assert data["insurance_claim_status"] == "filed"


def test_report_invalid_site():
    payload = {
        "site_id": "site_invalid",
        "reported_by": "wrk_123",
        "category": "hazard",
        "description": "Wires exposed",
        "incident_datetime": datetime.now(timezone.utc).isoformat()
    }
    response = client.post("/api/v1/incidents", json=payload)
    assert response.status_code == 404
    assert response.json()["detail"] == "Site not found"


def test_assign_safety_officer():
    # Report first
    payload = {
        "site_id": "site_123",
        "reported_by": "wrk_123",
        "category": "hazard",
        "description": "Tripping hazard near elevator shaft",
        "incident_datetime": datetime.now(timezone.utc).isoformat()
    }
    rep_response = client.post("/api/v1/incidents", json=payload)
    incident_id = rep_response.json()["id"]

    # Assign
    assign_payload = {"assigned_to": "usr_safety_789"}
    response = client.post(f"/api/v1/incidents/{incident_id}/assign", json=assign_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "assigned"
    assert data["safety_officer_assigned"] == "usr_safety_789"
    assert data["investigation_deadline"] is not None


def test_complete_investigation():
    # Report
    payload = {
        "site_id": "site_123",
        "reported_by": "wrk_123",
        "category": "hazard",
        "description": "Exposed high voltage wires",
        "incident_datetime": datetime.now(timezone.utc).isoformat()
    }
    rep_response = client.post("/api/v1/incidents", json=payload)
    incident_id = rep_response.json()["id"]

    # Assign
    client.post(f"/api/v1/incidents/{incident_id}/assign", json={"assigned_to": "usr_safety_789"})

    # Investigate
    invest_payload = {
        "root_cause": "Contractor used subpar insulation tape",
        "corrective_actions": "Replaced entire cable run",
        "preventive_measures": "Enforce vendor audits for material quality"
    }
    response = client.post(f"/api/v1/incidents/{incident_id}/investigate", json=invest_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "investigated"
    assert data["root_cause"] == "Contractor used subpar insulation tape"
    assert data["corrective_actions"] == "Replaced entire cable run"
    assert data["investigation_completed_at"] is not None


def test_manual_insurance_claim():
    # Report minor hazard
    payload = {
        "site_id": "site_123",
        "reported_by": "wrk_123",
        "category": "hazard",
        "description": "Uneven surface leading to trips",
        "incident_datetime": datetime.now(timezone.utc).isoformat()
    }
    rep_response = client.post("/api/v1/incidents", json=payload)
    incident_id = rep_response.json()["id"]

    # Update claim
    claim_payload = {
        "insurance_claim_id": "INC_CLAIM_999",
        "insurance_claim_status": "approved"
    }
    response = client.post(f"/api/v1/incidents/{incident_id}/claim", json=claim_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["insurance_claim_filed"] == 1
    assert data["insurance_claim_id"] == "INC_CLAIM_999"
    assert data["insurance_claim_status"] == "approved"
    assert data["insurance_filed_at"] is not None


def test_list_and_summary_incidents():
    # Report two incidents
    client.post("/api/v1/incidents", json={
        "site_id": "site_123",
        "reported_by": "wrk_123",
        "category": "hazard",
        "description": "Water leak in floor 3",
        "incident_datetime": datetime.now(timezone.utc).isoformat()
    })
    client.post("/api/v1/incidents", json={
        "site_id": "site_123",
        "reported_by": "wrk_123",
        "category": "fire",
        "description": "Trash can caught fire",
        "incident_datetime": datetime.now(timezone.utc).isoformat()
    })

    # Test list
    list_response = client.get("/api/v1/incidents")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 2

    # Test summary
    summary_response = client.get("/api/v1/incidents/summary")
    assert summary_response.status_code == 200
    summary_data = summary_response.json()
    assert summary_data["total"] == 2
    assert summary_data["emergency_count"] == 1
