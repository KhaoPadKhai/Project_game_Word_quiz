import warnings
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Any, Literal, Self, Annotated
from pydantic import EmailStr, HttpUrl, field_validator, model_validator, computed_field, BeforeValidator, AnyUrl

ENV_FILE = next((p / ".env" for p in Path(__file__).resolve().parents if (p / ".env").exists()), None)

def parse_cors(v: Any) -> list[str] | str:
    if isinstance(v, str) and not v.startswith("["):
        return [i.strip() for i in v.split(",") if i.strip()]
    elif isinstance(v, list | str):
        return v
    raise ValueError(v)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_ignore_empty=True,
        extra="ignore"
    )
    PROJECT_NAME: str
    SECRET_KEY: str

    #Admin
    FIRST_SUPERUSER: EmailStr
    FIRST_SUPERUSER_PASSWORD: str
  


    # refreash token 
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    REFRESH_TOKEN_COOKIE_NAME: str = "refresh_token"
    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: Literal["lax", "strict", "none"] = "lax"
    
# ขั้นที่ 2 
    API_V1_STR: str = "/api/v1"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 20
    EMAIL_RESET_TOKEN_EXPIRE_HOURS: int = 1
    FRONTEND_HOST: str = "http://localhost:5173"
    FASTAPI_ENV: Literal["development"] | None = None

    SENTRY_DSN: HttpUrl | None = None# คืออะไรติดไว้ก่อน
    # ขั้นที่ 3 ตรวจสอบว่า url เป็นแบบไหน ใช่ "postgres://", "postgresql://" ถ้าใช่ จะเปลี่ยนเป็น postgresql+psycopg:// แทน
    DATABASE_URL: str = "sqlite:///./app.db" # PostgresDsn
    
    
    # ขั้นที่ 5 set default email
    EMAILS_FROM_EMAIL: EmailStr | None = None
    EMAILS_FROM_NAME: str | None = None

    

    BACKEND_CORS_ORIGINS: Annotated[
        list[AnyUrl] | str, BeforeValidator(parse_cors)
    ] = []
    @computed_field
    @property
    def all_cors_origins(self) -> list[str]:
        return [str(origin).rstrip("/") for origin in self.BACKEND_CORS_ORIGINS] + [
            self.FRONTEND_HOST.rstrip("/")
        ]
    
    @field_validator("DATABASE_URL", mode= "before") 
    @classmethod
    def _use_psycopg_driver(cls, value: str ) -> str: # มาเปลี่ยนเป็น PostgresDsn และที่ใช้ cls เพราะเป็นการทำก่อนจะมี ค่า คือการเตรียมค่า
        database_url = str(value)
        for scheme in ("postgres://", "postgresql://"):
            if database_url.startswith(scheme):
                return database_url.replace(scheme, "postgresql+psycopg://", 1)
        return database_url
    @model_validator(mode="after") #@model_validator คือ ใช้หลายฟิวล์ มาเปลี่ยนค่าหรือทำอะไรสักอย่าง
    def set_default_email(self) -> Self:
        if not self.EMAILS_FROM_NAME:
            self.EMAILS_FROM_NAME = self.PROJECT_NAME
        return self
        
    # ขั้นที่ 6     
    SMTP_TLS: bool = True
    SMTP_SSL: bool = False
    SMTP_PORT: int = 587 
    SMTP_HOST: str | None = None # SMTP server // email
    SMTP_USER: str | None = None # SMTP server // email
    SMTP_PASSWORD: str | None = None 

    
    @computed_field
    @property
    def emails_enabled(self) -> bool:
        return bool(self.SMTP_HOST and self.EMAILS_FROM_EMAIL)
    
    def _check_default_secret(self, var_name:str, value:str | None ) -> None:
        if value == "deaw":
            message = (
                f'The value of {var_name} is "deaw", '
                "for security, please change it, at least for deployments.")
            if self.FASTAPI_ENV == "development":
                    warnings.warn(message, stacklevel=1)
            else:
                raise ValueError(message)
    @model_validator(mode="after")
    def _enforce_non_default_secrets(self) -> Self:
        self._check_default_secret("SECRET_KEY", self.SECRET_KEY)
        self._check_default_secret("FIRST_SUPERUSER_PASSWORD", self.FIRST_SUPERUSER_PASSWORD)
        return self
    
    
    
settings = Settings()
    