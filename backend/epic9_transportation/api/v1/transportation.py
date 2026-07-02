from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.deps import get_current_user
from epic1_core_data_models.models.user import User

from epic9_transportation.schemas.transportation import (
    TripCreateRequest, TripUpdateRequest,
    TripWorkerAssignRequest, TripWorkerBoardRequest,
    TripCompleteRequest,
    TripResponse, TripWorkerResponse, BoardingSummaryResponse,
)
from epic9_transportation.services.transportation import TransportationService

router = APIRouter()


@router.post("", response_model=TripResponse)
def create_trip(
    body: TripCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = TransportationService(db)
    trip = svc.create_trip(
        site_id=body.site_id,
        vehicle_number=body.vehicle_number,
        vehicle_capacity=body.vehicle_capacity,
        scheduled_start=body.scheduled_start,
        driver_id=body.driver_id,
        route_details=body.route_details,
        estimated_duration_minutes=body.estimated_duration_minutes,
        driver_rate_per_hour=body.driver_rate_per_hour or 0.0,
    )
    db.commit()
    return trip


@router.get("/{trip_id}", response_model=TripResponse)
def get_trip(
    trip_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = TransportationService(db)
    return svc.get_trip(trip_id)


@router.put("/{trip_id}", response_model=TripResponse)
def update_trip(
    trip_id: str,
    body: TripUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = TransportationService(db)
    trip = svc.update_trip(
        trip_id=trip_id,
        vehicle_number=body.vehicle_number,
        vehicle_capacity=body.vehicle_capacity,
        route_details=body.route_details,
        scheduled_start=body.scheduled_start,
        estimated_duration_minutes=body.estimated_duration_minutes,
        driver_id=body.driver_id,
        driver_rate_per_hour=body.driver_rate_per_hour,
    )
    db.commit()
    return trip


@router.get("", response_model=list[TripResponse])
def list_trips(
    site_id: str | None = Query(None),
    driver_id: str | None = Query(None),
    status: str | None = Query(None),
    skip: int = Query(0),
    limit: int = Query(100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = TransportationService(db)
    return svc.list_trips(
        site_id=site_id,
        driver_id=driver_id,
        status=status,
        skip=skip,
        limit=limit,
    )


@router.post("/{trip_id}/start", response_model=TripResponse)
def start_trip(
    trip_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = TransportationService(db)
    trip = svc.start_trip(trip_id)
    db.commit()
    return trip


@router.post("/{trip_id}/complete", response_model=TripResponse)
def complete_trip(
    trip_id: str,
    body: TripCompleteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = TransportationService(db)
    trip = svc.complete_trip(
        trip_id=trip_id,
        distance_km=body.distance_km or 0.0,
        actual_end=body.actual_end,
    )
    db.commit()
    return trip


@router.post("/{trip_id}/cancel", response_model=TripResponse)
def cancel_trip(
    trip_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = TransportationService(db)
    trip = svc.cancel_trip(trip_id)
    db.commit()
    return trip


@router.post("/{trip_id}/workers", response_model=list[TripWorkerResponse])
def assign_workers(
    trip_id: str,
    body: list[TripWorkerAssignRequest],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = TransportationService(db)
    assignments = [a.model_dump() for a in body]
    workers = svc.assign_workers(trip_id, assignments)
    db.commit()
    return workers


@router.post("/{trip_id}/workers/{worker_id}/board", response_model=TripWorkerResponse)
def board_worker(
    trip_id: str,
    worker_id: str,
    body: TripWorkerBoardRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = TransportationService(db)
    tw = svc.board_worker(
        trip_id=trip_id,
        worker_id=worker_id,
        boarded_at=body.boarded_at,
        boarding_lat=body.boarding_lat,
        boarding_lon=body.boarding_lon,
    )
    db.commit()
    return tw


@router.post("/{trip_id}/workers/{worker_id}/missed", response_model=TripWorkerResponse)
def mark_missed(
    trip_id: str,
    worker_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = TransportationService(db)
    tw = svc.mark_missed(trip_id, worker_id)
    db.commit()
    return tw


@router.get("/{trip_id}/boarding-summary", response_model=BoardingSummaryResponse)
def boarding_summary(
    trip_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = TransportationService(db)
    return svc.get_boarding_summary(trip_id)
