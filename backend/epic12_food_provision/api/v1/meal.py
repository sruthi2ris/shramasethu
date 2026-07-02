from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.deps import get_current_user
from epic1_core_data_models.models.user import User

from epic12_food_provision.schemas.meal import (
    MealPlanCreateRequest, MealPreferenceRequest,
    MealDeliveryRequest, MealReceiptRequest,
    MealPlanResponse, MealPreferenceResponse,
    MealDeliveryResponse, MealReceiptResponse,
    MealReconciliationResponse,
)
from epic12_food_provision.services.meal import MealService

router = APIRouter()


@router.post("", response_model=MealPlanResponse)
def create_meal_plan(
    body: MealPlanCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = MealService(db)
    plan = svc.create_plan(
        site_id=body.site_id,
        meal_date=body.meal_date,
        meal_type=body.meal_type,
        planned_veg=body.planned_veg or 0,
        planned_nonveg=body.planned_nonveg or 0,
        meal_time=body.meal_time,
        vendor_name=body.vendor_name,
        vendor_contact=body.vendor_contact,
    )
    db.commit()
    return plan


@router.get("", response_model=list[MealPlanResponse])
def list_meal_plans(
    site_id: str | None = Query(None),
    status: str | None = Query(None),
    skip: int = Query(0),
    limit: int = Query(100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = MealService(db)
    return svc.list_plans(
        site_id=site_id,
        status=status,
        skip=skip,
        limit=limit,
    )


@router.get("/{plan_id}", response_model=MealPlanResponse)
def get_meal_plan(
    plan_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = MealService(db)
    return svc.get_plan(plan_id)


@router.post("/{plan_id}/preferences", response_model=MealPreferenceResponse)
def set_preference(
    plan_id: str,
    body: MealPreferenceRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = MealService(db)
    pref = svc.set_preferences(
        meal_plan_id=plan_id,
        worker_id=body.worker_id,
        preference=body.preference,
    )
    db.commit()
    return pref


@router.post("/{plan_id}/confirm", response_model=MealPlanResponse)
def confirm_preferences(
    plan_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = MealService(db)
    plan = svc.confirm_preferences(plan_id)
    db.commit()
    return plan


@router.post("/{plan_id}/delivery", response_model=MealDeliveryResponse)
def record_delivery(
    plan_id: str,
    body: MealDeliveryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = MealService(db)
    delivery = svc.record_delivery(
        meal_plan_id=plan_id,
        delivered_veg=body.delivered_veg or 0,
        delivered_nonveg=body.delivered_nonveg or 0,
        photo_url=body.photo_url,
        notes=body.notes,
    )
    db.commit()
    return delivery


@router.post("/{plan_id}/receipts", response_model=MealReceiptResponse)
def confirm_receipt(
    plan_id: str,
    body: MealReceiptRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = MealService(db)
    receipt = svc.confirm_receipt(
        meal_plan_id=plan_id,
        worker_id=body.worker_id,
        received=body.received,
    )
    db.commit()
    return receipt


@router.get("/{plan_id}/reconciliation", response_model=MealReconciliationResponse)
def get_reconciliation(
    plan_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = MealService(db)
    return svc.get_reconciliation(plan_id)
