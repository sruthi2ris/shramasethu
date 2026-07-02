from datetime import datetime
from pydantic import BaseModel, Field


class AuditLogRequest(BaseModel):
    actor_id: str = Field(...)
    action_type: str = Field(...)
    entity_type: str = Field(...)
    entity_id: str | None = Field(default=None)
    event_type: str | None = Field(default=None)
    before_state: dict | None = Field(default=None)
    after_state: dict | None = Field(default=None)
    extra_data: dict | None = Field(default=None)
    shard_id: int = Field(default=0)


class AuditLogResponse(BaseModel):
    id: str
    shard_id: int
    sequence_id: int
    entry_hash: str
    prev_hash: str | None
    server_timestamp: datetime
    actor_id: str
    action_type: str
    entity_type: str
    entity_id: str | None
    before_state: dict | None
    after_state: dict | None
    extra_data: dict | None

    class Config:
        from_attributes = True


class IntegrityBreach(BaseModel):
    entry_id: str
    sequence_id: int
    issue: str
    expected_sequence: int | None = None


class IntegrityResult(BaseModel):
    shard_id: int
    valid: bool
    entries_checked: int
    breaches: list[IntegrityBreach]


class IntegrityReportResponse(BaseModel):
    total_entries: int
    shards_checked: int
    all_valid: bool
    shard_results: list[IntegrityResult]
