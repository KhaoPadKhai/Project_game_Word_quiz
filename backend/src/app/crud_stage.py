from sqlmodel import Session,select
from app.models.model_stage import Stage
from app.schemas.schema_stage import StageCreate, StageUpdate
from app.schemas.schema_word import WordCreate, WordUpdate
from app.models.model_word import Word
import uuid


def create_stage(session: Session, stage_in: StageCreate) -> Stage:
    stage_db = Stage.model_validate(stage_in)
    session.add(stage_db)
    session.commit()
    session.refresh(stage_db)
    return stage_db

def get_stage_by_id(session: Session, stage_id:uuid.UUID ) -> Stage | None:
    stage = session.get(Stage,stage_id)
    return stage

def get_stage_by_order(session:Session, order_index:int ) -> Stage | None :
    statement = select(Stage).where(Stage.order_index == order_index)
    real_index = session.exec(statement).first()
    return real_index

def get_stages(session: Session, published_only: bool = False) -> list[Stage]:
    statement = select(Stage)
    if published_only:
        statement = select(Stage).where(Stage.is_published == True)
    statement = statement.order_by(Stage.order_index)
    return list(session.exec(statement).all())
def update_stage(session: Session, db_stage: Stage, stage_in: StageUpdate) -> Stage:
    stage_data = stage_in.model_dump(exclude_unset=True)
    db_stage.sqlmodel_update(stage_data)
    session.add(db_stage)
    session.commit()
    session.refresh(db_stage)
    return db_stage

def delete_stage(session: Session, db_stage: Stage) -> None:
    session.delete(db_stage)
    session.commit()

# word

def create_word(session: Session, stage_id: uuid.UUID, word_in: WordCreate) -> Word:
    word_db = Word.model_validate(word_in, update={"stage_id": stage_id})
    session.add(word_db)
    session.commit()
    session.refresh(word_db)
    return word_db

def get_words_by_stage(session: Session, stage_id: uuid.UUID) -> list[Word]:
    word =  select(Word).where(Word.stage_id == stage_id).order_by(Word.order_index)
    return list(session.exec(word).all())

def get_word_by_id(session: Session, word_id: uuid.UUID) -> Word | None :
    word_get = session.get(Word, word_id)
    return word_get

def get_word_by_stage_and_order(session: Session, stage_id: uuid.UUID, order_index: int) -> Word | None :
    statement = select(Word).where(Word.stage_id == stage_id, Word.order_index == order_index)
    word_index = session.exec(statement).first()
    return word_index

def update_word(session: Session, db_word: Word, word_in: WordUpdate) -> Word:
        word_data = word_in.model_dump(exclude_unset=True)
        db_word.sqlmodel_update(word_data)
        session.add(db_word)
        session.commit()
        session.refresh(db_word)
        return db_word
    
def delete_word(session: Session, db_word: Word) -> None:
    session.delete(db_word)
    session.commit()
   
    
  

  