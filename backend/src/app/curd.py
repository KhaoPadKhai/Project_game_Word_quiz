from datetime import UTC, datetime, timedelta

from sqlmodel import Session, select
from app.models.model_user import User
from app.schemas.schema_user import UserRegister
from app.api.core.security import get_password_hash, verify_password, generate_refresh_token, hash_token
from app.api.core.config import settings
from app.models.model_refresh_token import RefreshToken
from uuid_utils.compat import uuid7
import uuid


def get_user_by_email(session: Session, email: str) -> User | None:
    statement = select(User).where(User.email == email.lower()) # ถ้า user กรอกเป็นตัวพิมพ์ใหญ่มา จะเปลี่ยนเป็นตัวพิมพ์เล็กก่อนค้นหาในฐานข้อมูล
    session_user = session.exec(statement).first()
    return session_user

def create_user(session: Session, user_create: UserRegister) -> User:
    user_db = User.model_validate(user_create, update ={
        "email": user_create.email.lower(),
        "hashed_password": get_password_hash(user_create.password),
    })
    session.add(user_db)
    session.commit()
    session.refresh(user_db)
    return user_db

DUMMY_HASH = get_password_hash("dummy_password")

def authenticate(session: Session, email: str, password: str) -> User | None:
    user = get_user_by_email(session, email)
    if not user:
        verify_password(password, DUMMY_HASH) # กันการโจมตีแบบ timing attack โดยการตรวจสอบรหัสผ่านแม้ว่าผู้ใช้จะไม่มีอยู่จริง
        return None
   # verified = verify_password(password, user.hashed_password)
    if not user.hashed_password:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

def update_user_password(session: Session, user: User, new_password: str) -> User:
    user.hashed_password = get_password_hash(new_password)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

def create_refresh_token(session: Session, user_id: uuid.UUID, family_id: uuid.UUID | None = None) -> tuple[RefreshToken, str]:
    raw_token = generate_refresh_token()
    hashed_token = hash_token(raw_token)
    expires_at = datetime.now(UTC) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    if family_id is None:
        family_id = uuid7()
    db_token = RefreshToken(
        user_id=user_id,
        token_hash=hashed_token,
        expires_at=expires_at,
        family_id=family_id
    )
    session.add(db_token)
    session.commit()
    session.refresh(db_token)
    return db_token, raw_token

def get_refresh_token(session: Session, raw_token: str) -> RefreshToken | None:
    hashed_token = hash_token(raw_token)
    statement = select(RefreshToken).where(RefreshToken.token_hash == hashed_token)
    db_token = session.exec(statement).first()
    return db_token

def revoke_refresh_token(session: Session, db_token: RefreshToken) -> None:
    db_token.is_revoked = True
    session.add(db_token)
    session.commit()
def revoke_token_family(session: Session, family_id: uuid.UUID) -> None:
    statement = select(RefreshToken).where(RefreshToken.family_id == family_id, RefreshToken.is_revoked == False)
    tokens = session.exec(statement).all()
    for token in tokens:
        token.is_revoked = True
        session.add(token)
    session.commit()
