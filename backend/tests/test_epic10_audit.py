import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from epic1_core_data_models.database import Base, get_db
from epic1_core_data_models.models.user import User, UserType
from epic1_core_data_models.core.deps import get_current_user
from epic10_audit.services.audit import AuditService, compute_entry_hash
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
    id="usr_audit",
    email="audit@example.com",
    phone="9999999999",
    password_hash="hash",
    full_name="Audit Admin",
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
def clear_audit_logs():
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_get_current_user

    db = TestingSessionLocal()
    db.query(Base.metadata.tables["audit_logs"]).delete()
    db.commit()
    db.close()
    yield


def test_compute_entry_hash_deterministic():
    from datetime import datetime, timezone
    ts = datetime(2026, 6, 23, 12, 0, 0, tzinfo=timezone.utc)
    h1 = compute_entry_hash("abc", ts, "actor1", "create", {"a": 1}, {"b": 2})
    h2 = compute_entry_hash("abc", ts, "actor1", "create", {"a": 1}, {"b": 2})
    assert h1 == h2
    assert len(h1) == 64


def test_log_audit_entry():
    resp = client.post("/api/v1/audit/logs", json={
        "actor_id": "usr_audit",
        "action_type": "create",
        "entity_type": "Shift",
        "entity_id": "shf_001",
        "event_type": "attendance",
        "after_state": {"status": "checked_in"},
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["sequence_id"] == 1
    assert data["prev_hash"] is None
    assert data["entry_hash"]
    assert data["extra_data"]["event_type"] == "attendance"


def test_hash_chain_links_entries():
    for i in range(3):
        client.post("/api/v1/audit/logs", json={
            "actor_id": "usr_audit",
            "action_type": "update",
            "entity_type": "WageRun",
            "entity_id": f"wgr_{i}",
            "event_type": "financial",
            "before_state": {"step": i},
            "after_state": {"step": i + 1},
        })

    resp = client.get("/api/v1/audit/logs")
    assert resp.status_code == 200
    entries = resp.json()
    assert len(entries) == 3
    assert entries[0]["sequence_id"] == 1
    assert entries[0]["prev_hash"] is None
    assert entries[1]["prev_hash"] == entries[0]["entry_hash"]
    assert entries[2]["prev_hash"] == entries[1]["entry_hash"]


def test_reject_non_material_action():
    resp = client.post("/api/v1/audit/logs", json={
        "actor_id": "usr_audit",
        "action_type": "read",
        "entity_type": "Shift",
        "event_type": "attendance",
    })
    assert resp.status_code == 422


def test_verify_integrity_valid_chain():
    client.post("/api/v1/audit/logs", json={
        "actor_id": "usr_audit",
        "action_type": "approve",
        "entity_type": "WageRun",
        "event_type": "financial",
        "after_state": {"status": "approved"},
    })
    client.post("/api/v1/audit/logs", json={
        "actor_id": "usr_audit",
        "action_type": "create",
        "entity_type": "Grievance",
        "event_type": "grievance",
        "after_state": {"status": "open"},
    })

    resp = client.post("/api/v1/audit/verify?shard_id=0")
    assert resp.status_code == 200
    data = resp.json()
    assert data["valid"] is True
    assert data["entries_checked"] == 2
    assert data["breaches"] == []


def test_verify_integrity_detects_tampering():
    db = TestingSessionLocal()
    svc = AuditService(db)
    svc.log(
        actor_id="usr_audit",
        action_type="create",
        entity_type="Shift",
        event_type="shift",
        after_state={"status": "active"},
    )
    db.commit()

    from epic1_core_data_models.models.audit import AuditLog
    row = db.query(AuditLog).first()
    row.entry_hash = "0" * 64
    db.commit()
    db.close()

    resp = client.post("/api/v1/audit/verify?shard_id=0")
    assert resp.status_code == 200
    data = resp.json()
    assert data["valid"] is False
    assert any(b["issue"] == "entry_hash_mismatch" for b in data["breaches"])


def test_integrity_report():
    client.post("/api/v1/audit/logs", json={
        "actor_id": "usr_audit",
        "action_type": "create",
        "entity_type": "ConsentRecord",
        "event_type": "consent",
        "after_state": {"granted": True},
    })

    resp = client.get("/api/v1/audit/integrity-report")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_entries"] == 1
    assert data["all_valid"] is True


def test_export_audit_logs_csv():
    client.post("/api/v1/audit/logs", json={
        "actor_id": "usr_audit",
        "action_type": "create",
        "entity_type": "Shift",
        "event_type": "shift",
    })
    resp = client.get("/api/v1/audit/export?format=csv")
    assert resp.status_code == 200
    assert b"entry_hash" in resp.content


def test_export_audit_logs_pdf():
    resp = client.get("/api/v1/audit/export?format=pdf")
    assert resp.status_code == 200
    assert resp.content[:4] == b"%PDF"


def test_list_audit_logs_filtered():
    client.post("/api/v1/audit/logs", json={
        "actor_id": "usr_audit",
        "action_type": "create",
        "entity_type": "Shift",
        "entity_id": "shf_a",
        "event_type": "shift",
    })
    client.post("/api/v1/audit/logs", json={
        "actor_id": "usr_other",
        "action_type": "update",
        "entity_type": "WageRun",
        "entity_id": "wgr_b",
        "event_type": "financial",
    })

    resp = client.get("/api/v1/audit/logs?entity_type=Shift")
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    assert resp.json()[0]["entity_type"] == "Shift"
