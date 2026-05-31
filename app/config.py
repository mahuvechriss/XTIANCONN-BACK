from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    SECRET_KEY: str = "dev-secret-change-me"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days
    ALGORITHM: str = "HS256"
    DATABASE_URL: str = "sqlite:///./xtian.db"

    ADMIN_PHONE: str = "+255700000000"
    ADMIN_PIN: str = "482913"

    PAYMENT_PROVIDER: str = "sandbox"
    SELCOM_API_KEY: str = ""
    SELCOM_API_SECRET: str = ""
    ZENOPAY_API_KEY: str = ""


settings = Settings()
