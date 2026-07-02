from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session, joinedload

from epic1_core_data_models.core.exceptions import NotFound, BusinessRuleViolation, BadRequest
from epic1_core_data_models.models.base import generate_id
from epic1_core_data_models.models.transportation import Trip, TripWorker
from epic1_core_data_models.models.site import Site
from epic1_core_data_models.models.worker import Worker


class TransportationService:
    def __init__(self, db: Session):
        self.db = db

    def create_trip(
        self,
        site_id: str,
        vehicle_number: str,
        vehicle_capacity: int,
        scheduled_start: datetime,
        driver_id: str | None = None,
        route_details: str | None = None,
        estimated_duration_minutes: int | None = None,
        driver_rate_per_hour: float = 0.0,
    ) -> Trip:
        site = self.db.query(Site).filter(Site.id == site_id).first()
        if not site:
            raise NotFound("Site not found")

        max_advance = datetime.now(timezone.utc) + timedelta(days=7)
        if scheduled_start > max_advance:
            raise BusinessRuleViolation("Trips can only be planned up to 7 days in advance")

        trip = Trip(
            site_id=site_id,
            driver_id=driver_id,
            vehicle_number=vehicle_number,
            vehicle_capacity=vehicle_capacity,
            route_details=route_details,
            scheduled_start=scheduled_start,
            estimated_duration_minutes=estimated_duration_minutes,
            driver_rate_per_hour=driver_rate_per_hour,
            status="planned",
        )

        self.db.add(trip)
        self.db.flush()
        return trip

    def get_trip(self, trip_id: str) -> Trip:
        trip = (
            self.db.query(Trip)
            .options(joinedload(Trip.workers))
            .filter(Trip.id == trip_id)
            .first()
        )
        if not trip:
            raise NotFound("Trip not found")
        return trip

    def update_trip(
        self,
        trip_id: str,
        vehicle_number: str | None = None,
        vehicle_capacity: int | None = None,
        route_details: str | None = None,
        scheduled_start: datetime | None = None,
        estimated_duration_minutes: int | None = None,
        driver_id: str | None = None,
        driver_rate_per_hour: float | None = None,
    ) -> Trip:
        trip = self.get_trip(trip_id)
        if trip.status != "planned":
            raise BusinessRuleViolation("Only planned trips can be updated")

        if vehicle_number is not None:
            trip.vehicle_number = vehicle_number
        if vehicle_capacity is not None:
            trip.vehicle_capacity = vehicle_capacity
        if route_details is not None:
            trip.route_details = route_details
        if scheduled_start is not None:
            max_advance = datetime.now(timezone.utc) + timedelta(days=7)
            if scheduled_start > max_advance:
                raise BusinessRuleViolation("Trips can only be planned up to 7 days in advance")
            trip.scheduled_start = scheduled_start
        if estimated_duration_minutes is not None:
            trip.estimated_duration_minutes = estimated_duration_minutes
        if driver_id is not None:
            trip.driver_id = driver_id
        if driver_rate_per_hour is not None:
            trip.driver_rate_per_hour = driver_rate_per_hour

        self.db.flush()
        return trip

    def list_trips(
        self,
        site_id: str | None = None,
        driver_id: str | None = None,
        status: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Trip]:
        q = self.db.query(Trip).options(joinedload(Trip.workers))
        if site_id:
            q = q.filter(Trip.site_id == site_id)
        if driver_id:
            q = q.filter(Trip.driver_id == driver_id)
        if status:
            q = q.filter(Trip.status == status)

        return q.order_by(Trip.scheduled_start.desc()).offset(skip).limit(limit).all()

    def start_trip(self, trip_id: str) -> Trip:
        trip = self.get_trip(trip_id)
        if trip.status != "planned":
            raise BusinessRuleViolation("Trip must be in planned status to start")

        trip.status = "active"
        trip.actual_start = datetime.now(timezone.utc)
        self.db.flush()
        return trip

    def assign_workers(
        self, trip_id: str, assignments: list[dict]
    ) -> list[TripWorker]:
        trip = self.get_trip(trip_id)
        if trip.status != "planned":
            raise BusinessRuleViolation("Workers can only be assigned to planned trips")

        existing_count = (
            self.db.query(TripWorker)
            .filter(TripWorker.trip_id == trip_id)
            .count()
        )
        new_count = len(assignments)
        if existing_count + new_count > trip.vehicle_capacity:
            raise BusinessRuleViolation(
                f"Vehicle capacity is {trip.vehicle_capacity}. "
                f"Cannot assign {new_count} more workers."
            )

        created = []
        for a in assignments:
            worker = self.db.query(Worker).filter(Worker.id == a["worker_id"]).first()
            if not worker:
                raise NotFound(f"Worker {a['worker_id']} not found")

            tw = TripWorker(
                trip_id=trip_id,
                worker_id=a["worker_id"],
                pickup_point=a["pickup_point"],
                scheduled_pickup_time=a["scheduled_pickup_time"],
                status="assigned",
            )
            self.db.add(tw)
            created.append(tw)

        self.db.flush()
        return created

    def board_worker(
        self,
        trip_id: str,
        worker_id: str,
        boarded_at: datetime | None = None,
        boarding_lat: str | None = None,
        boarding_lon: str | None = None,
    ) -> TripWorker:
        trip = self.get_trip(trip_id)
        if trip.status not in ("active", "planned"):
            raise BusinessRuleViolation("Workers can only board active or planned trips")

        tw = (
            self.db.query(TripWorker)
            .filter(
                TripWorker.trip_id == trip_id,
                TripWorker.worker_id == worker_id,
            )
            .first()
        )
        if not tw:
            raise NotFound("Worker not assigned to this trip")
        if tw.status == "boarded":
            raise BusinessRuleViolation("Worker has already boarded")
        if tw.status == "missed":
            raise BusinessRuleViolation("Worker was already marked as missed")

        tw.status = "boarded"
        tw.boarded_at = boarded_at or datetime.now(timezone.utc)
        tw.boarding_lat = boarding_lat
        tw.boarding_lon = boarding_lon

        self.db.flush()
        return tw

    def mark_missed(self, trip_id: str, worker_id: str) -> TripWorker:
        trip = self.get_trip(trip_id)

        tw = (
            self.db.query(TripWorker)
            .filter(
                TripWorker.trip_id == trip_id,
                TripWorker.worker_id == worker_id,
            )
            .first()
        )
        if not tw:
            raise NotFound("Worker not assigned to this trip")
        if tw.status == "boarded":
            raise BusinessRuleViolation("Worker has already boarded")
        if tw.status == "missed":
            raise BusinessRuleViolation("Worker is already marked as missed")

        tw.status = "missed"
        self.db.flush()
        return tw

    def complete_trip(
        self,
        trip_id: str,
        distance_km: float = 0.0,
        actual_end: datetime | None = None,
    ) -> Trip:
        trip = self.get_trip(trip_id)
        if trip.status != "active":
            raise BusinessRuleViolation("Only active trips can be completed")

        trip.status = "completed"
        trip.actual_end = actual_end or datetime.now(timezone.utc)
        trip.distance_km = distance_km

        if trip.actual_start and trip.actual_end:
            duration_hours = (trip.actual_end - trip.actual_start).total_seconds() / 3600
        else:
            duration_hours = 0

        trip.vehicle_cost = trip.vehicle_cost or 0.0
        trip.driver_rate_per_hour = trip.driver_rate_per_hour or 0.0
        trip.total_cost = trip.vehicle_cost + (trip.driver_rate_per_hour * duration_hours)

        self.db.flush()
        return trip

    def cancel_trip(self, trip_id: str) -> Trip:
        trip = self.get_trip(trip_id)
        if trip.status not in ("planned", "active"):
            raise BusinessRuleViolation("Only planned or active trips can be cancelled")

        trip.status = "cancelled"
        self.db.flush()
        return trip

    def get_boarding_summary(self, trip_id: str) -> dict:
        trip = self.get_trip(trip_id)
        workers = (
            self.db.query(TripWorker)
            .filter(TripWorker.trip_id == trip_id)
            .all()
        )

        total_assigned = len(workers)
        boarded = sum(1 for w in workers if w.status == "boarded")
        missed = sum(1 for w in workers if w.status == "missed")
        pending = sum(1 for w in workers if w.status == "assigned")

        return {
            "total_assigned": total_assigned,
            "boarded": boarded,
            "missed": missed,
            "pending": pending,
        }
