from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    phone: str = Field(..., pattern=r"^\+?[1-9]\d{9,14}$")
    password: str = Field(..., min_length=6)
    full_name: str = Field(..., min_length=1, max_length=255)
    email: str | None = Field(None, max_length=255)
    user_type: str = Field(...)


class LoginRequest(BaseModel):
    phone: str = Field(..., pattern=r"^\+?[1-9]\d{9,14}$")
    password: str = Field(..., min_length=1)


class LoginUsernameRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: str
    phone: str
    email: str | None
    full_name: str
    user_type: str
    is_active: bool
    is_verified: bool

    class Config:
        from_attributes = True


class EmployerProfileCreate(BaseModel):
    legal_name: str = Field(..., max_length=255)
    state: str = Field(...)
    industry: str = Field(...)
    registration_number: str | None = None
    tan: str | None = None
    pan: str | None = None
    gstin: str | None = None


class ContractorProfileCreate(BaseModel):
    legal_name: str = Field(..., max_length=255)
    pan: str | None = None
    gstin: str | None = None
    bank_account: str | None = None
    bank_ifsc: str | None = None
    upi_id: str | None = None


class RegisterEmailRequest(BaseModel):
    email: str = Field(..., max_length=255)
    phone: str | None = Field(None, max_length=20)
    full_name: str | None = Field(None, max_length=255)
    user_type: str | None = Field(None, max_length=20)


class VerifyOtpRequest(BaseModel):
    registration_id: str = Field(...)
    otp: str = Field(..., min_length=6, max_length=6)


class SetPasswordRequest(BaseModel):
    registration_id: str = Field(...)
    password: str = Field(..., min_length=6)


class AuthActionResponse(BaseModel):
    message: str
    registration_id: str | None = None
    user_id: str | None = None


class ForgotPasswordRequest(BaseModel):
    email: str = Field(..., max_length=255)


class ResetPasswordRequest(BaseModel):
    email: str = Field(..., max_length=255)
    otp: str = Field(..., min_length=6, max_length=6)
    password: str = Field(..., min_length=6)
