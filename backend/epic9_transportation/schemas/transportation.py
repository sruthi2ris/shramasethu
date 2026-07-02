from datetime import datetime
from pydantic import BaseModel, Field


class TripCreateRequest(BaseModel):
    site_id: str = Field(...)
    driver_id: str | None = Field(default=None)
    vehicle_number: str = Field(...)
    vehicle_capacity: int = Field(..., gt=0)
    route_details: str | None = Field(default=None)
    scheduled_start: datetime = Field(...)
    estimated_duration_minutes: int | None = Field(default=None)
    driver_rate_per_hour: float | None = Field(default=0.0)


class TripUpdateRequest(BaseModel):
    vehicle_number: str | None = Field(default=None)
    vehicle_capacity: int | None = Field(default=None, gt=0)
    route_details: str | None = Field(default=None)
    scheduled_start: datetime | None = Field(default=None)
    estimated_duration_minutes: int | None = Field(default=None)
    driver_id: str | None = Field(default=None)
    driver_rate_per_hour: float | None = Field(default=None)


class TripWorkerAssignRequest(BaseModel):
    worker_id: str = Field(...)
    pickup_point: str = Field(...)
    scheduled_pickup_time: datetime = Field(...)


class TripWorkerBoardRequest(BaseModel):
    boarded_at: datetime | None = Field(default=None)
    boarding_lat: str | None = Field(default=None)
    boarding_lon: str | None = Field(default=None)


class TripCompleteRequest(BaseModel):
    distance_km: float | None = Field(default=0.0)
    actual_end: datetime | None = Field(default=None)


class TripWorkerResponse(BaseModel):
    id: str
    trip_id: str
    worker_id: str
    pickup_point: str
    scheduled_pickup_time: datetime
    boarded_at: datetime | None
    boarding_lat: str | None
    boarding_lon: str | None
    status: str

    class Config:
        from_attributes = True


class TripResponse(BaseModel):
    id: str
    site_id: str
    driver_id: str | None
    vehicle_number: str
    vehicle_capacity: int
    route_details: str | None
    scheduled_start: datetime
    estimated_duration_minutes: int | None
    status: str
    actual_start: datetime | None
    actual_end: datetime | None
    vehicle_cost: float
    driver_rate_per_hour: float
    distance_km: float
    total_cost: float
    created_at: datetime
    updated_at: datetime
    workers: list[TripWorkerResponse] | None = None

    class Config:
        from_attributes = True


class BoardingSummaryResponse(BaseModel):
    total_assigned: int
    boarded: int
    missed: int
    pending: int
