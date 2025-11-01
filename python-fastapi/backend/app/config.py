"""Configuration management for all environments."""
from pydantic_settings import BaseSettings
from pydantic import Field, AliasChoices
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings."""

    # App
    app_name: str = "DevKit FastAPI"
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=False, env="DEBUG")
    port: int = Field(default=8000, env="PORT")

    # Database
    database_url: str = Field(..., env="DATABASE_URL")
    database_pool_size: int = Field(default=10, env="DATABASE_POOL_SIZE")
    database_max_overflow: int = Field(default=20, env="DATABASE_MAX_OVERFLOW")
    database_echo: bool = Field(default=False, env="DATABASE_ECHO")

    # Redis
    redis_url: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    redis_max_connections: int = Field(default=50, env="REDIS_MAX_CONNECTIONS")

    # JWT
    jwt_secret: str = Field(..., env="JWT_SECRET")
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    jwt_access_token_expire_minutes: int = Field(default=15, env="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")
    jwt_refresh_token_expire_days: int = Field(default=7, env="JWT_REFRESH_TOKEN_EXPIRE_DAYS")

    # OAuth2 - Google
    google_client_id: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "OAUTH_GOOGLE_CLIENT_ID",
            "oauth_google_client_id",
            "GOOGLE_CLIENT_ID",
            "google_client_id",
        ),
    )
    google_client_secret: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "OAUTH_GOOGLE_CLIENT_SECRET",
            "oauth_google_client_secret",
            "GOOGLE_CLIENT_SECRET",
            "google_client_secret",
        ),
    )
    google_redirect_uri: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "OAUTH_GOOGLE_CALLBACK_URL",
            "oauth_google_callback_url",
            "GOOGLE_REDIRECT_URI",
            "google_redirect_uri",
        ),
    )

    # OAuth2 - GitHub
    github_client_id: Optional[str] = Field(default=None, env="GITHUB_CLIENT_ID")
    github_client_secret: Optional[str] = Field(default=None, env="GITHUB_CLIENT_SECRET")
    github_redirect_uri: Optional[str] = Field(default=None, env="GITHUB_REDIRECT_URI")

    # OAuth2 - Apple
    apple_client_id: Optional[str] = Field(default=None, env="APPLE_CLIENT_ID")
    apple_client_secret: Optional[str] = Field(default=None, env="APPLE_CLIENT_SECRET")
    apple_redirect_uri: Optional[str] = Field(default=None, env="APPLE_REDIRECT_URI")

    # OAuth2 - Microsoft
    microsoft_client_id: Optional[str] = Field(default=None, env="MICROSOFT_CLIENT_ID")
    microsoft_client_secret: Optional[str] = Field(default=None, env="MICROSOFT_CLIENT_SECRET")
    microsoft_redirect_uri: Optional[str] = Field(default=None, env="MICROSOFT_REDIRECT_URI")

    # OAuth2 - Twitter
    twitter_client_id: Optional[str] = Field(default=None, env="TWITTER_CLIENT_ID")
    twitter_client_secret: Optional[str] = Field(default=None, env="TWITTER_CLIENT_SECRET")
    twitter_redirect_uri: Optional[str] = Field(default=None, env="TWITTER_REDIRECT_URI")

    # Payments - Stripe
    stripe_secret_key: Optional[str] = Field(default=None, env="STRIPE_SECRET_KEY")
    stripe_publishable_key: Optional[str] = Field(default=None, env="STRIPE_PUBLISHABLE_KEY")
    stripe_webhook_secret: Optional[str] = Field(default=None, env="STRIPE_WEBHOOK_SECRET")

    # Payments - PayPal
    paypal_client_id: Optional[str] = Field(default=None, env="PAYPAL_CLIENT_ID")
    paypal_client_secret: Optional[str] = Field(default=None, env="PAYPAL_CLIENT_SECRET")

    # Email / SMTP
    smtp_host: str = Field(default="localhost", env="SMTP_HOST")
    smtp_port: int = Field(default=1025, env="SMTP_PORT")
    smtp_user: Optional[str] = Field(default=None, env="SMTP_USER")
    smtp_password: Optional[str] = Field(default=None, env="SMTP_PASSWORD")
    smtp_from: str = Field(default="noreply@devkit.local", env="SMTP_FROM")
    smtp_tls: bool = Field(default=False, env="SMTP_TLS")
    smtp_ssl: bool = Field(default=False, env="SMTP_SSL")

    # Observability
    jaeger_endpoint: str = Field(
        default="http://localhost:14268/api/traces",
        env="JAEGER_ENDPOINT"
    )
    log_level: str = Field(default="INFO", env="LOG_LEVEL")

    # Security
    account_lockout_attempts: int = Field(default=5, env="ACCOUNT_LOCKOUT_ATTEMPTS")
    account_lockout_duration_minutes: int = Field(
        default=30,
        env="ACCOUNT_LOCKOUT_DURATION_MINUTES"
    )
    rate_limit_requests: int = Field(default=100, env="RATE_LIMIT_REQUESTS")
    rate_limit_window: int = Field(default=60, env="RATE_LIMIT_WINDOW")

    # Verification & Reset Tokens
    verification_token_expire_hours: int = Field(
        default=24,
        env="VERIFICATION_TOKEN_EXPIRE_HOURS"
    )
    password_reset_token_expire_hours: int = Field(
        default=1,
        env="PASSWORD_RESET_TOKEN_EXPIRE_HOURS"
    )

    # Feature Flags
    unleash_url: Optional[str] = Field(default=None, env="UNLEASH_URL")
    unleash_api_token: Optional[str] = Field(default=None, env="UNLEASH_API_TOKEN")
    unleash_app_name: str = Field(default="devkit", env="UNLEASH_APP_NAME")
    unleash_environment: str = Field(default="development", env="UNLEASH_ENVIRONMENT")

    # Frontend
    frontend_url: str = Field(default="http://localhost:3000", env="FRONTEND_URL")

    # CORS
    cors_origins: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"],
        env="CORS_ORIGINS"
    )

    # GST Configuration
    gstn_sandbox_base_url: str = Field(
        default="https://einv-apisandbox.nic.in",
        env="GSTN_SANDBOX_BASE_URL"
    )
    gstn_client_id: Optional[str] = Field(default=None, env="GSTN_CLIENT_ID")
    gstn_client_secret: Optional[str] = Field(default=None, env="GSTN_CLIENT_SECRET")
    gstn_username: Optional[str] = Field(default=None, env="GSTN_USERNAME")
    gstn_password: Optional[str] = Field(default=None, env="GSTN_PASSWORD")
    gstn_api_timeout: int = Field(default=30, env="GSTN_API_TIMEOUT")

    # OCR Configuration
    tesseract_path: Optional[str] = Field(default="/usr/bin/tesseract", env="TESSERACT_PATH")
    ocr_confidence_threshold: int = Field(default=60, env="OCR_CONFIDENCE_THRESHOLD")
    ocr_language: str = Field(default="eng+hin", env="OCR_LANGUAGE")

    # File Upload
    max_upload_size_mb: int = Field(default=10, env="MAX_UPLOAD_SIZE_MB")
    allowed_image_types: list[str] = Field(
        default=["jpg", "jpeg", "png", "pdf"],
        env="ALLOWED_IMAGE_TYPES"
    )
    bulk_import_max_rows: int = Field(default=1000, env="BULK_IMPORT_MAX_ROWS")
    upload_storage_path: str = Field(default="./uploads", env="UPLOAD_STORAGE_PATH")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.environment == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development."""
        return self.environment == "development"

    @property
    def is_test(self) -> bool:
        """Check if running in test."""
        return self.environment == "test"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Global settings instance
settings = get_settings()

