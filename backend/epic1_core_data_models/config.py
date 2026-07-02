from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Workforce Platform"
    DEBUG: bool = False

    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "password"
    DB_NAME: str = "dailywage"
    DATABASE_URL: str | None = None
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    @property
    def db_url(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        from urllib.parse import quote_plus as _quote_plus
        encoded_password = _quote_plus(self.DB_PASSWORD)
        return f"mysql+pymysql://{self.DB_USER}:{encoded_password}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    ESIC_WAGE_CEILING: float = 21000.0
    EPS_WAGE_CEILING: float = 15000.0
    EPF_EMPLOYEE_RATE: float = 0.12
    EPF_EMPLOYER_RATE: float = 0.0367
    EPS_EMPLOYER_RATE: float = 0.0833
    EPF_ADMIN_RATE: float = 0.005
    EDLI_ADMIN_RATE: float = 0.005
    ESI_EMPLOYEE_RATE: float = 0.0075
    ESI_EMPLOYER_RATE: float = 0.0325
    TDS_194C_THRESHOLD: float = 30000.0
    TDS_SECTION_206AA_RATE: float = 0.20
    TDS_EXEMPTION_LIMIT: float = 250000.0
    TDS_194C_RATE_INDIVIDUAL: float = 0.01
    TDS_194C_RATE_OTHER: float = 0.02
    GST_RCM_RATE: float = 0.18

    STANDARD_HOURS_PER_DAY: int = 8
    OT_MULTIPLIER: float = 2.0
    OVERTIME_DAILY_THRESHOLD_FACTORY: int = 9
    OVERTIME_DAILY_THRESHOLD_BOCW: int = 8
    OVERTIME_WEEKLY_CAP: int = 48
    DAILY_REST_HOURS: float = 11.0
    MIN_BREAK_MINUTES: int = 30
    BREAK_TRIGGER_HOURS: int = 5
    SPREAD_HOURS_LIMIT: float = 10.5
    SPREAD_HOURS_HARD_LIMIT: float = 12.0

    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = "noreply@dailywageplatform.com"
    SMTP_FROM_NAME: str = "DailyWage Platform"
    SMTP_USE_TLS: bool = True

    FRONTEND_URL: str = "http://localhost:5173"

    UPI_DISBURSEMENT_ENABLED: bool = True

    AUDIT_RETENTION_YEARS: int = 7

    class Config:
        env_file = ".env"


settings = Settings()
