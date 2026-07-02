from sqlalchemy.orm import Session

from epic1_core_data_models.core.security import hash_password, verify_password, create_access_token, create_refresh_token
from epic1_core_data_models.core.exceptions import Unauthorized, Conflict, NotFound
from epic1_core_data_models.models.user import User, UserType
from epic1_core_data_models.models.employer import PrincipalEmployer
from epic1_core_data_models.models.contractor import Contractor


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def register(
        self,
        phone: str,
        password: str,
        full_name: str,
        user_type: UserType,
        email: str | None = None,
    ) -> User:
        existing = self.db.query(User).filter(User.phone == phone).first()
        if existing:
            raise Conflict("Phone number already registered")

        user = User(
            phone=phone,
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            user_type=user_type,
        )
        self.db.add(user)
        self.db.flush()
        return user

    def login(self, phone: str, password: str) -> tuple[User, str, str]:
        user = self.db.query(User).filter(User.phone == phone).first()
        if not user or not verify_password(password, user.password_hash):
            raise Unauthorized("Invalid credentials")
        if not user.is_active:
            raise Unauthorized("Account is inactive")

        access_token = create_access_token(subject=user.id, extra_claims={"user_type": user.user_type.value})
        refresh_token = create_refresh_token(subject=user.id)
        return user, access_token, refresh_token

    def get_user_by_id(self, user_id: str) -> User:
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFound("User not found")
        return user

    def create_employer_profile(
        self, user_id: str, legal_name: str, state: str, industry: str, **kwargs
    ) -> PrincipalEmployer:
        existing = self.db.query(PrincipalEmployer).filter(
            PrincipalEmployer.user_id == user_id
        ).first()
        if existing:
            raise Conflict("Employer profile already exists")

        employer = PrincipalEmployer(
            user_id=user_id,
            legal_name=legal_name,
            state=state,
            industry=industry,
            **kwargs,
        )
        self.db.add(employer)
        self.db.flush()
        return employer

    def create_contractor_profile(
        self, user_id: str, legal_name: str, **kwargs
    ) -> Contractor:
        existing = self.db.query(Contractor).filter(
            Contractor.user_id == user_id
        ).first()
        if existing:
            raise Conflict("Contractor profile already exists")

        contractor = Contractor(
            user_id=user_id,
            legal_name=legal_name,
            **kwargs,
        )
        self.db.add(contractor)
        self.db.flush()
        return contractor

    def assign_site_staff(self, user_id: str, site_id: str, role: str) -> None:
        from epic1_core_data_models.models.site import SiteStaff

        staff = SiteStaff(
            user_id=user_id,
            site_id=site_id,
            role=role,
            can_approve_overtime=True,
            can_manage_shifts=True,
        )
        self.db.add(staff)
        self.db.flush()
