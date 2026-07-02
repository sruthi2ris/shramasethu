from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from epic1_core_data_models.config import settings
from epic2_auth.api.v1.auth import router as auth_router
from epic3_worker_onboarding.api.v1.workers import router as workers_router
from epic4_attendance.api.v1.attendance import router as attendance_router
from epic5_payroll.api.v1.payroll import router as payroll_router
from epic6_compliance.api.v1.compliance import router as compliance_router
from epic7_grievance.api.v1.grievance import router as grievance_router
from epic8_incident.api.v1.incident import router as incident_router
from epic9_transportation.api.v1.transportation import router as transportation_router
from epic10_audit.api.v1.audit import router as audit_router
from epic11_analytics.api.v1.analytics import router as analytics_router
from epic12_food_provision.api.v1.meal import router as meal_router
from epic13_health_checkup.api.v1.health import router as health_router
from epic14_advance_loan.api.v1.advance import router as advance_router
from epic15_union_cba.api.v1.union import router as union_router

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    docs_url="/docs",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(workers_router, prefix="/api/v1/workers", tags=["Workers"])
app.include_router(attendance_router, prefix="/api/v1/attendance", tags=["Attendance"])
app.include_router(payroll_router, prefix="/api/v1/payroll", tags=["Payroll"])
app.include_router(compliance_router, prefix="/api/v1/compliance", tags=["Compliance"])
app.include_router(grievance_router, prefix="/api/v1/grievances", tags=["Grievance"])
app.include_router(incident_router, prefix="/api/v1/incidents", tags=["Incident"])
app.include_router(transportation_router, prefix="/api/v1/transportation", tags=["Transportation"])
app.include_router(audit_router, prefix="/api/v1/audit", tags=["Audit"])
app.include_router(analytics_router, prefix="/api/v1/analytics", tags=["Analytics"])
app.include_router(meal_router, prefix="/api/v1/meal-plans", tags=["Food Provision"])
app.include_router(health_router, prefix="/api/v1", tags=["Health Checkup"])
app.include_router(advance_router, prefix="/api/v1", tags=["Advance & Loan"])
app.include_router(union_router, prefix="/api/v1", tags=["Union & CBA"])



@app.get("/")
def root():
    return {"message": "Shram Sethu API is running"}

@app.get("/health")
def health():
    return {"status": "ok"}
