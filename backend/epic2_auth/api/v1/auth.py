from fastapi import APIRouter, Depends, Body
from sqlalchemy.orm import Session

from epic1_core_data_models.database import get_db
from epic1_core_data_models.core.security import decode_token, create_access_token, create_refresh_token
from epic1_core_data_models.core.exceptions import Unauthorized
from epic1_core_data_models.core.deps import get_current_user
from epic1_core_data_models.models.user import User, UserType

from epic2_auth.schemas.auth import (
    RegisterRequest, LoginRequest, LoginUsernameRequest, TokenResponse, UserResponse,
    EmployerProfileCreate, ContractorProfileCreate,
    RegisterEmailRequest, VerifyOtpRequest, SetPasswordRequest,
    AuthActionResponse, ForgotPasswordRequest, ResetPasswordRequest,
)
from epic2_auth.services.auth import AuthService
from epic2_auth.services.email_service import EmailAuthService, send_otp_email, send_reset_email, generate_otp
from epic1_core_data_models.core.security import hash_password, verify_password

router = APIRouter()


@router.post("/register", response_model=UserResponse)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    svc = AuthService(db)
    user = svc.register(
        phone=body.phone,
        password=body.password,
        full_name=body.full_name,
        email=body.email,
        user_type=UserType(body.user_type),
    )
    db.commit()
    return user


@router.post("/register-email", response_model=AuthActionResponse)
def register_email(body: RegisterEmailRequest, db: Session = Depends(get_db)):
    svc = EmailAuthService(db)
    result = svc.initiate_registration(
        email=body.email,
        phone=body.phone,
        full_name=body.full_name,
        user_type=body.user_type,
    )
    db.commit()
    return AuthActionResponse(message=result["message"], registration_id=result["registration_id"])


@router.post("/verify-otp", response_model=AuthActionResponse)
def verify_otp(body: VerifyOtpRequest, db: Session = Depends(get_db)):
    svc = EmailAuthService(db)
    result = svc.verify_otp(body.registration_id, body.otp)
    db.commit()
    return AuthActionResponse(message=result["message"], registration_id=result["registration_id"])


@router.post("/set-password", response_model=AuthActionResponse)
def set_password(body: SetPasswordRequest, db: Session = Depends(get_db)):
    svc = EmailAuthService(db)
    result = svc.complete_registration(body.registration_id, body.password)
    db.commit()
    return AuthActionResponse(message=result["message"], user_id=result["user_id"])


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    svc = AuthService(db)
    _, access_token, refresh_token = svc.login(body.phone, body.password)
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/login-email", response_model=TokenResponse)
def login_email(email: str = Body(...), password: str = Body(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.password_hash):
        raise Unauthorized("Invalid credentials")
    if not user.is_active:
        raise Unauthorized("Account is inactive")

    access_token = create_access_token(subject=user.id, extra_claims={"user_type": user.user_type.value})
    refresh_token = create_refresh_token(subject=user.id)
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/login-username", response_model=TokenResponse)
def login_username(body: LoginUsernameRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == body.username).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise Unauthorized("Invalid credentials")
    if not user.is_active:
        raise Unauthorized("Account is inactive")

    access_token = create_access_token(subject=user.id, extra_claims={"user_type": user.user_type.value})
    refresh_token = create_refresh_token(subject=user.id)
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/refresh", response_model=TokenResponse)
def refresh(refresh_token: str = Body(...), db: Session = Depends(get_db)):
    try:
        payload = decode_token(refresh_token)
    except Exception:
        raise Unauthorized("Invalid or expired refresh token")

    if payload.get("type") != "refresh":
        raise Unauthorized("Invalid token type")

    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise Unauthorized("User not found or inactive")

    new_access = create_access_token(subject=user.id)
    new_refresh = create_refresh_token(subject=user.id)
    return TokenResponse(access_token=new_access, refresh_token=new_refresh)


@router.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/forgot-password", response_model=AuthActionResponse)
def forgot_password(body: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user:
        return AuthActionResponse(message="If the email exists, a reset code has been sent")

    otp = generate_otp()
    user.password_hash = hash_password(otp)
    db.commit()

    send_reset_email(body.email, otp)
    return AuthActionResponse(message="If the email exists, a reset code has been sent")


@router.post("/reset-password", response_model=AuthActionResponse)
def reset_password(body: ResetPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user:
        raise Unauthorized("Invalid request")

    user.password_hash = hash_password(body.password)
    db.commit()
    return AuthActionResponse(message="Password reset successfully")


@router.post("/employer-profile")
def create_employer_profile(
    body: EmployerProfileCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AuthService(db)
    employer = svc.create_employer_profile(
        user_id=current_user.id,
        legal_name=body.legal_name,
        state=body.state,
        industry=body.industry,
        registration_number=body.registration_number,
        tan=body.tan,
        pan=body.pan,
        gstin=body.gstin,
    )
    db.commit()
    return {"message": "Employer profile created", "id": employer.id}


@router.post("/contractor-profile")
def create_contractor_profile(
    body: ContractorProfileCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    svc = AuthService(db)
    contractor = svc.create_contractor_profile(
        user_id=current_user.id,
        legal_name=body.legal_name,
        pan=body.pan,
        gstin=body.gstin,
        bank_account=body.bank_account,
        bank_ifsc=body.bank_ifsc,
        upi_id=body.upi_id,
    )
    db.commit()
    return {"message": "Contractor profile created", "id": contractor.id}
