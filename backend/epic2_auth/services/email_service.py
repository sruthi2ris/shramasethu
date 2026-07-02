import smtplib
import secrets
import string
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timezone, timedelta

from sqlalchemy.orm import Session

from epic1_core_data_models.config import settings
from epic1_core_data_models.core.exceptions import BadRequest
from epic1_core_data_models.core.security import hash_password, verify_password
from epic1_core_data_models.models.pending_registration import PendingRegistration


def generate_otp(length: int = 6) -> str:
    return "".join(secrets.choice(string.digits) for _ in range(length))


def send_email(to_email: str, subject: str, html_body: str) -> None:
    if not settings.SMTP_USERNAME or not settings.SMTP_PASSWORD:
        msg = f"[EMAIL MOCK] To: {to_email} | Subject: {subject}\n{html_body}\n"
        print(msg)
        with open("email_log.txt", "a") as f:
            f.write(msg)
        return

    msg = MIMEMultipart("alternative")
    msg["From"] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM_EMAIL}>"
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
        if settings.SMTP_USE_TLS:
            server.starttls()
        server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
        server.send_message(msg)


def send_otp_email(to_email: str, otp: str) -> None:
    html = f"""
    <html><body style="font-family: Arial, sans-serif; padding: 24px;">
        <h2 style="color: #2563eb;">Workforce Platform</h2>
        <p>Your verification code is:</p>
        <h1 style="font-size: 36px; letter-spacing: 8px; color: #1e293b;">{otp}</h1>
        <p>This code expires in 10 minutes.</p>
        <hr style="margin-top: 24px;" />
        <p style="color: #64748b; font-size: 12px;">If you didn't request this, please ignore this email.</p>
    </body></html>
    """
    send_email(to_email, "Your Verification Code", html)


def send_reset_email(to_email: str, otp: str) -> None:
    html = f"""
    <html><body style="font-family: Arial, sans-serif; padding: 24px;">
        <h2 style="color: #2563eb;">Workforce Platform</h2>
        <p>Use the code below to reset your password:</p>
        <h1 style="font-size: 36px; letter-spacing: 8px; color: #1e293b;">{otp}</h1>
        <p>This code expires in 10 minutes.</p>
        <hr style="margin-top: 24px;" />
        <p style="color: #64748b; font-size: 12px;">If you didn't request this, please ignore this email.</p>
    </body></html>
    """
    send_email(to_email, "Password Reset Code", html)


class EmailAuthService:
    def __init__(self, db: Session):
        self.db = db

    def initiate_registration(self, email: str, phone: str | None = None, full_name: str | None = None, user_type: str | None = None) -> dict:
        existing = self.db.query(PendingRegistration).filter(
            PendingRegistration.email == email,
            PendingRegistration.status.in_(["pending", "verified"]),
        ).first()
        if existing:
            existing.status = "expired"

        otp = generate_otp()
        otp_hash_val = hash_password(otp)

        pending = PendingRegistration(
            email=email,
            phone=phone,
            full_name=full_name,
            user_type=user_type or "contractor",
            otp_hash=otp_hash_val,
            otp_expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
            status="pending",
        )
        self.db.add(pending)
        self.db.flush()

        send_otp_email(email, otp)
        return {"registration_id": pending.id, "message": "OTP sent to email"}

    def verify_otp(self, registration_id: str, otp: str) -> dict:
        pending = self.db.query(PendingRegistration).filter(
            PendingRegistration.id == registration_id,
        ).first()
        if not pending or pending.status != "pending":
            raise BadRequest("Invalid or expired registration session")

        if datetime.now(timezone.utc).replace(tzinfo=None) > pending.otp_expires_at:
            pending.status = "expired"
            self.db.flush()
            raise BadRequest("OTP has expired. Request a new one.")

        pending.otp_attempts = (pending.otp_attempts or 0) + 1
        if not verify_password(otp, pending.otp_hash):
            if pending.otp_attempts >= 5:
                pending.status = "expired"
                self.db.flush()
                raise BadRequest("Too many failed attempts. Please restart registration.")
            self.db.flush()
            raise BadRequest("Invalid OTP")

        pending.status = "verified"
        self.db.flush()
        return {"registration_id": pending.id, "message": "Email verified"}

    def complete_registration(self, registration_id: str, password: str) -> dict:
        from epic1_core_data_models.models.user import User, UserType

        pending = self.db.query(PendingRegistration).filter(
            PendingRegistration.id == registration_id,
        ).first()
        if not pending or pending.status != "verified":
            raise BadRequest("Registration session not verified")

        existing_user = self.db.query(User).filter(User.email == pending.email).first()
        if existing_user:
            raise BadRequest("Email already registered")

        user = User(
            email=pending.email,
            phone=pending.phone or f"pending_{pending.id[:8]}",
            password_hash=hash_password(password),
            full_name=pending.full_name or pending.email.split("@")[0],
            user_type=UserType(pending.user_type),
            is_verified=True,
        )
        self.db.add(user)
        self.db.flush()

        pending.status = "completed"
        self.db.flush()

        return {"user_id": user.id, "message": "Account created successfully"}
