from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.deps import get_current_user
from epic1_core_data_models.models.user import User

from epic6_compliance.schemas.compliance import (
    FilingGenerateRequest, FilingSubmitRequest, FilingResponse,
    FlagCreateRequest, FlagResolveRequest, FlagResponse,
    ComplianceCheckResponse,
)
from epic6_compliance.services.compliance import ComplianceService

router = APIRouter()


@router.post("/filings/generate", response_model=FilingResponse)
def generate_filing(
    body: FilingGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = ComplianceService(db)
    filing = svc.generate_filing(
        employer_id=body.employer_id,
        filing_type=body.filing_type,
        period_month=body.period_month,
        period_year=body.period_year,
    )
    db.commit()
    return filing


@router.post("/filings/submit", response_model=FilingResponse)
def submit_filing(
    body: FilingSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = ComplianceService(db)
    filing = svc.submit_filing(
        filing_id=body.filing_id,
        reference_number=body.reference_number,
    )
    db.commit()
    return filing


@router.get("/filings/{filing_id}", response_model=FilingResponse)
def get_filing(
    filing_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = ComplianceService(db)
    return svc.get_filing(filing_id)


@router.get("/filings", response_model=list[FilingResponse])
def list_filings(
    employer_id: str | None = Query(None),
    filing_type: str | None = Query(None),
    status: str | None = Query(None),
    period_month: int | None = Query(None),
    period_year: int | None = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = ComplianceService(db)
    return svc.list_filings(employer_id, filing_type, status, period_month, period_year, skip, limit)


@router.post("/flags", response_model=FlagResponse)
def create_flag(
    body: FlagCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = ComplianceService(db)
    flag = svc.create_flag(
        employer_id=body.employer_id,
        contractor_id=body.contractor_id,
        site_id=body.site_id,
        flag_type=body.flag_type,
        severity=body.severity,
        description=body.description,
    )
    db.commit()
    return flag


@router.post("/flags/resolve", response_model=FlagResponse)
def resolve_flag(
    body: FlagResolveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = ComplianceService(db)
    flag = svc.resolve_flag(
        flag_id=body.flag_id,
        resolved_by=current_user.id,
        resolution_notes=body.resolution_notes,
    )
    db.commit()
    return flag


@router.get("/flags", response_model=list[FlagResponse])
def list_flags(
    employer_id: str | None = Query(None),
    contractor_id: str | None = Query(None),
    site_id: str | None = Query(None),
    flag_type: str | None = Query(None),
    status: str | None = Query(None),
    severity: str | None = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = ComplianceService(db)
    return svc.list_flags(employer_id, contractor_id, site_id, flag_type, status, severity, skip, limit)


@router.get("/check/{employer_id}", response_model=ComplianceCheckResponse)
def compliance_check(
    employer_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = ComplianceService(db)
    return svc.check_employer(employer_id)


@router.post("/auto-detect/{employer_id}")
def auto_detect(
    employer_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = ComplianceService(db)
    flags = svc.auto_detect_flags(employer_id)
    db.commit()
    return {
        "employer_id": employer_id,
        "flags_created": len(flags),
        "flags": [
            {"id": f.id, "flag_type": f.flag_type, "severity": f.severity}
            for f in flags
        ],
    }
