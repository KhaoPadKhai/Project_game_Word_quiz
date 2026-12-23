from uuid_utils.compat import uuid7
import uuid
from sqlmodel import SQLModel, Field, DateTime
from datetime import datetime
from app.models.model_user import get_datetime_utc

class Stage(SQLModel, table=True):
    __tablename__ = "stage"
    id: uuid.UUID = Field(default_factory=uuid7, primary_key=True)
    title:str  = Field( nullable= False,max_length=64, )
    description: str | None = Field(default=None)
    order_index:int = Field( nullable=False , unique=True)
    difficulty: str = Field(default="easy", nullable=False)
    is_published: bool = Field(default=False, nullable=False)
    created_at : datetime = Field(default_factory=get_datetime_utc, sa_type=DateTime(timezone=True), nullable=False)



