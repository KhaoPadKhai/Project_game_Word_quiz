from uuid_utils.compat import uuid7
from datetime import datetime
import uuid
from sqlalchemy import DateTime
from sqlmodel import SQLModel, Field

from app.models.model_user import get_datetime_utc

class RefreshToken(SQLModel, table=True):
    __tablename__ = "refresh_token"
    id: uuid.UUID = Field(default_factory=uuid7, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", nullable=False, index=True, ondelete="CASCADE")
    token_hash : str = Field(nullable=False, unique=True, index=True, max_length=64)
    family_id: uuid.UUID = Field(default_factory=uuid7, nullable=False, index=True)
    is_revoked: bool = Field(default=False, nullable=False)
    expires_at: datetime = Field(sa_type=DateTime(timezone=True), nullable=False)
    created_at: datetime = Field(default_factory=get_datetime_utc, sa_type=DateTime(timezone=True), nullable=False)