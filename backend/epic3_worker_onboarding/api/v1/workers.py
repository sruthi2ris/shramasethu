from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.deps import get_current_user
from epic1_core_data_models.models.user import User

from epic3_worker_onboarding.schemas.worker import (
    WorkerOnboardRequest, WorkerResponse, BlacklistRequest,
    SkillUpgradeRequest, BulkOnboardRequest, WorkerLinkRequest,
    BlacklistDisputeRequest, BlacklistStatusResponse,
)
from epic3_worker_onboarding.services.worker import WorkerOnboardingService

router = APIRouter()


@router.post("", response_model=WorkerResponse)
def onboard(body: WorkerOnboardRequest, db: Session = Depends(get_db),
            current_user: User = Depends(get_current_user)):
    svc = WorkerOnboardingService(db)
    worker = svc.onboard(
        full_name=body.full_name,
        contractor_id=body.contractor_id,
        site_id=body.site_id,
        phone=body.phone,
        aadhaar_xml=body.aadhaar_xml,
        aadhaar_qr_data=body.aadhaar_qr_data,
        face_photo_base64=body.face_photo_base64,
        dob=body.dob,
        gender=body.gender,
        skill_grade=body.skill_grade,
        skill_certifications=body.skill_certifications,
        address=body.address,
        state=body.state,
        agreed_rate=body.agreed_rate,
    )
    db.commit()
    return worker


@router.post("/bulk")
def bulk_onboard(body: BulkOnboardRequest, db: Session = Depends(get_db),
                 current_user: User = Depends(get_current_user)):
    svc = WorkerOnboardingService(db)
    results = []
    for w in body.workers:
        try:
            worker = svc.onboard(
                full_name=w.full_name,
                contractor_id=w.contractor_id,
                site_id=w.site_id,
                phone=w.phone,
                aadhaar_xml=w.aadhaar_xml,
                face_photo_base64=w.face_photo_base64,
                skill_grade=w.skill_grade,
                agreed_rate=w.agreed_rate,
            )
            db.flush()
            results.append({"worker_id": worker.id, "status": "created"})
        except Exception as e:
            results.append({"worker_id": None, "status": "failed", "reason": str(e)})
    db.commit()
    return {"results": results}


@router.get("/{worker_id}", response_model=WorkerResponse)
def get_worker(worker_id: str, db: Session = Depends(get_db),
               current_user: User = Depends(get_current_user)):
    svc = WorkerOnboardingService(db)
    return svc.get_worker(worker_id)


@router.post("/blacklist")
def blacklist(body: BlacklistRequest, db: Session = Depends(get_db),
              current_user: User = Depends(get_current_user)):
    svc = WorkerOnboardingService(db)
    worker = svc.blacklist(body.worker_id, body.employer_id, body.reason)
    db.commit()
    return {"message": "Worker blacklisted", "worker_id": worker.id}


@router.post("/upgrade-skill")
def upgrade_skill(body: SkillUpgradeRequest, db: Session = Depends(get_db),
                  current_user: User = Depends(get_current_user)):
    svc = WorkerOnboardingService(db)
    worker = svc.upgrade_skill(body.worker_id, body.new_grade)
    db.commit()
    return {"message": "Skill grade upgraded", "worker_id": worker.id, "grade": worker.skill_grade}


@router.get("", response_model=list[WorkerResponse])
def list_workers(
    contractor_id: str | None = Query(None),
    site_id: str | None = Query(None),
    search: str | None = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = WorkerOnboardingService(db)
    if search:
        return svc.search(search)
    if contractor_id:
        return svc.list_by_contractor(contractor_id, skip, limit)
    if site_id:
        return svc.list_by_site(site_id, skip, limit)
    return svc.list_by_contractor(current_user.id, skip, limit)


@router.post("/{worker_id}/dispute-blacklist")
def dispute_blacklist(
    worker_id: str,
    body: BlacklistDisputeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = WorkerOnboardingService(db)
    grievance = svc.dispute_blacklist(worker_id, body.reason)
    db.commit()
    return {
        "message": "Blacklist dispute filed",
        "tracking_id": grievance.tracking_id,
        "grievance_id": grievance.id,
    }


@router.get("/{worker_id}/blacklist-status", response_model=BlacklistStatusResponse)
def blacklist_status(worker_id: str, db: Session = Depends(get_db),
                     current_user: User = Depends(get_current_user)):
    svc = WorkerOnboardingService(db)
    worker = svc.get_worker(worker_id)
    is_blacklisted = worker.status == "blacklisted"
    return BlacklistStatusResponse(
        worker_id=worker_id,
        is_blacklisted=is_blacklisted,
        reason="Worker is blacklisted" if is_blacklisted else None,
        can_dispute=is_blacklisted,
        dispute_tracking_id=None,
    )


@router.post("/link")
def link_worker(body: WorkerLinkRequest, db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    svc = WorkerOnboardingService(db)
    worker = svc.get_worker(body.worker_id)
    svc._link_existing(worker, body.contractor_id, body.site_id, body.agreed_rate)
    db.commit()
    return {"message": "Worker linked to contractor/site"}
