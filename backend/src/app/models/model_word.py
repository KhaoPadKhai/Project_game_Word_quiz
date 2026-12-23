from uuid_utils.compat import uuid7
import uuid
from sqlmodel import SQLModel, Field
from datetime import datetime
from sqlalchemy import UniqueConstraint



class Word(SQLModel, table = True):
    __tablename__ = "word" 
    __table_args__ = (UniqueConstraint("stage_id", "order_index", name="uq_word_stage_order"),)
    id : uuid.UUID = Field(default_factory=uuid7, primary_key=True)
    stage_id : uuid.UUID = Field(foreign_key="stage.id", ondelete="CASCADE", index=True , nullable=False)
    english_word: str = Field(nullable=False)
    thai_meaning: str = Field(nullable=False)
    order_index : int = Field(nullable=False)

