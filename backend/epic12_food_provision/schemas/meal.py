from datetime import datetime
from pydantic import BaseModel, Field


class MealPlanCreateRequest(BaseModel):
    site_id: str = Field(...)
    meal_date: datetime = Field(...)
    meal_type: str = Field(...)
    planned_veg: int = Field(default=0)
    planned_nonveg: int = Field(default=0)
    meal_time: datetime | None = Field(default=None)
    vendor_name: str | None = Field(default=None)
    vendor_contact: str | None = Field(default=None)


class MealPreferenceRequest(BaseModel):
    worker_id: str = Field(...)
    preference: str = Field(...)


class MealDeliveryRequest(BaseModel):
    delivered_veg: int = Field(default=0)
    delivered_nonveg: int = Field(default=0)
    photo_url: str | None = Field(default=None)
    notes: str | None = Field(default=None)


class MealReceiptRequest(BaseModel):
    worker_id: str = Field(...)
    received: bool = Field(default=True)


class MealPlanResponse(BaseModel):
    id: str
    site_id: str
    meal_date: datetime
    meal_type: str
    planned_veg: int
    planned_nonveg: int
    confirmed_veg: int
    confirmed_nonveg: int
    meal_time: datetime | None
    vendor_name: str | None
    vendor_contact: str | None
    status: str
    locked_at: datetime | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MealPreferenceResponse(BaseModel):
    id: str
    meal_plan_id: str
    worker_id: str
    preference: str
    confirmed_at: datetime | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MealDeliveryResponse(BaseModel):
    id: str
    meal_plan_id: str
    delivered_veg: int
    delivered_nonveg: int
    photo_url: str | None
    delivered_at: datetime | None
    notes: str | None
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MealReceiptResponse(BaseModel):
    id: str
    meal_plan_id: str
    worker_id: str
    received: bool
    confirmed_at: datetime | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MealReconciliationResponse(BaseModel):
    planned_veg: int
    planned_nonveg: int
    confirmed_veg: int
    confirmed_nonveg: int
    delivered_veg: int
    delivered_nonveg: int
    confirmed_receipts: int
    non_receipts: int
    discrepancy_flag: bool
