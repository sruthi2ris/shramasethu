import hashlib
import json
from datetime import datetime, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from epic1_core_data_models.core.exceptions import BusinessRuleViolation, NotFound
from epic1_core_data_models.models.audit import AuditLog

_MATERIAL_EVENT_TYPES = frozenset({
    "financial", "compliance", "attendance", "consent", "rbac", "grievance", "shift",
})
_MATERIAL_OPERATIONS = frozenset({
    "create", "update", "delete", "approve", "reject", "override",
})


def _canonical_json(value) -> str:
    if value is None:
        return ""
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _normalize_timestamp(ts: datetime) -> datetime:
    if ts.tzinfo is None:
        return ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc)


def compute_entry_hash(
    prev_hash: str | None,
    server_timestamp: datetime,
    actor_id: str,
    action_type: str,
    before_state,
    after_state,
) -> str:
    payload = (
        (prev_hash or "")
        + _normalize_timestamp(server_timestamp).isoformat()
        + actor_id
        + action_type
        + _canonical_json(before_state)
        + _canonical_json(after_state)
    )
    return hashlib.sha256(payload.encode()).hexdigest()


class AuditService:
    def __init__(self, db: Session):
        self.db = db

    def log(
        self,
        actor_id: str,
        action_type: str,
        entity_type: str,
        entity_id: str | None = None,
        before_state: dict | None = None,
        after_state: dict | None = None,
        event_type: str | None = None,
        extra_data: dict | None = None,
        shard_id: int = 0,
    ) -> AuditLog:
        if action_type not in _MATERIAL_OPERATIONS:
            raise BusinessRuleViolation(
                f"Action '{action_type}' is not a material audit operation"
            )
        if event_type and event_type not in _MATERIAL_EVENT_TYPES:
            raise BusinessRuleViolation(
                f"Event type '{event_type}' is not a material audit event"
            )

        now = datetime.now(timezone.utc)
        last_entry = (
            self.db.query(AuditLog)
            .filter(AuditLog.shard_id == shard_id)
            .order_by(AuditLog.sequence_id.desc())
            .first()
        )

        prev_hash = last_entry.entry_hash if last_entry else None
        sequence_id = (last_entry.sequence_id + 1) if last_entry else 1

        metadata = dict(extra_data or {})
        if event_type:
            metadata["event_type"] = event_type

        entry_hash = compute_entry_hash(
            prev_hash=prev_hash,
            server_timestamp=now,
            actor_id=actor_id,
            action_type=action_type,
            before_state=before_state,
            after_state=after_state,
        )

        entry = AuditLog(
            shard_id=shard_id,
            sequence_id=sequence_id,
            entry_hash=entry_hash,
            prev_hash=prev_hash,
            server_timestamp=now,
            actor_id=actor_id,
            action_type=action_type,
            entity_type=entity_type,
            entity_id=entity_id,
            before_state=before_state,
            after_state=after_state,
            extra_data=metadata or None,
        )
        self.db.add(entry)
        self.db.flush()
        return entry

    def get(self, log_id: str) -> AuditLog:
        entry = self.db.query(AuditLog).filter(AuditLog.id == log_id).first()
        if not entry:
            raise NotFound("Audit log entry not found")
        return entry

    def list(
        self,
        actor_id: str | None = None,
        entity_type: str | None = None,
        entity_id: str | None = None,
        action_type: str | None = None,
        shard_id: int | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[AuditLog]:
        q = self.db.query(AuditLog)
        if actor_id:
            q = q.filter(AuditLog.actor_id == actor_id)
        if entity_type:
            q = q.filter(AuditLog.entity_type == entity_type)
        if entity_id:
            q = q.filter(AuditLog.entity_id == entity_id)
        if action_type:
            q = q.filter(AuditLog.action_type == action_type)
        if shard_id is not None:
            q = q.filter(AuditLog.shard_id == shard_id)
        return (
            q.order_by(AuditLog.shard_id, AuditLog.sequence_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def verify_integrity(self, shard_id: int = 0) -> dict:
        entries = (
            self.db.query(AuditLog)
            .filter(AuditLog.shard_id == shard_id)
            .order_by(AuditLog.sequence_id.asc())
            .all()
        )

        if not entries:
            return {
                "shard_id": shard_id,
                "valid": True,
                "entries_checked": 0,
                "breaches": [],
            }

        breaches = []
        expected_prev = None
        expected_sequence = 1

        for entry in entries:
            if entry.sequence_id != expected_sequence:
                breaches.append({
                    "entry_id": entry.id,
                    "sequence_id": entry.sequence_id,
                    "issue": "sequence_gap",
                    "expected_sequence": expected_sequence,
                })

            if entry.prev_hash != expected_prev:
                breaches.append({
                    "entry_id": entry.id,
                    "sequence_id": entry.sequence_id,
                    "issue": "prev_hash_mismatch",
                })

            computed = compute_entry_hash(
                prev_hash=entry.prev_hash,
                server_timestamp=entry.server_timestamp,
                actor_id=entry.actor_id,
                action_type=entry.action_type,
                before_state=entry.before_state,
                after_state=entry.after_state,
            )
            if computed != entry.entry_hash:
                breaches.append({
                    "entry_id": entry.id,
                    "sequence_id": entry.sequence_id,
                    "issue": "entry_hash_mismatch",
                })

            expected_prev = entry.entry_hash
            expected_sequence = entry.sequence_id + 1

        return {
            "shard_id": shard_id,
            "valid": len(breaches) == 0,
            "entries_checked": len(entries),
            "breaches": breaches,
        }

    def integrity_report(self) -> dict:
        shard_ids = [
            row[0]
            for row in self.db.query(AuditLog.shard_id).distinct().all()
        ]
        if not shard_ids:
            shard_ids = [0]

        shard_results = [self.verify_integrity(shard_id=sid) for sid in shard_ids]
        total_entries = self.db.query(func.count(AuditLog.id)).scalar() or 0

        return {
            "total_entries": total_entries,
            "shards_checked": len(shard_results),
            "all_valid": all(r["valid"] for r in shard_results),
            "shard_results": shard_results,
        }
