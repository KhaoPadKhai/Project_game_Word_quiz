from sqlmodel import SQLModel, Field
import uuid
from typing import Literal
from datetime import datetime

class StageCreate(SQLModel):

    title: str
    description: str | None = None
    difficulty : Literal["easy", "medium", "hard"] = Field(default="easy")
    order_index:int = Field(ge=1)
  

class StageUpdate(SQLModel):
    
    title:str | None = None
    description: str | None = None
    order_index: int | None = Field(default=None, ge=1)
    difficulty : Literal["easy", "medium", "hard"] | None = None
    is_published: bool  | None = None
    

class StagePublic(SQLModel):
    id : uuid.UUID
    title:str
    description: str | None
    order_index: int
    difficulty: str
    is_published: bool
    created_at: datetime
