from sqlmodel import SQLModel, Field
import uuid
from typing import Literal


class WordCreate(SQLModel):
  
    english_word : str
    thai_meaning : str
    order_index: int = Field(ge=1, le=15)
    

class WordUpdate(SQLModel):

    english_word : str | None = None
    thai_meaning : str | None = None
    order_index: int | None = Field(default=None, ge=1, le=15)

class WordPublic(SQLModel):
    id : uuid.UUID
    stage_id : uuid.UUID
    english_word : str
    thai_meaning : str
    order_index: int