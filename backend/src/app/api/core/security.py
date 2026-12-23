from datetime import datetime, UTC, timedelta
import secrets, hashlib
import jwt
from typing import Any
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from app.api.core.config import settings



password_hash = PasswordHash((Argon2Hasher(),))

def get_password_hash(password: str) -> str:
    return password_hash.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


ALGORITHM = "HS256"
PASSWORD_RESET_TOKEN_TYPE = "password_reset"
ACCESS_TOKEN_TYPE = "access"

def create_access_token(subject: str| Any, expires_delta: timedelta | None = None) -> str:
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    expires = datetime.now(UTC) + expires_delta
    to_encode = {"exp": expires, "sub": str(subject), "type": ACCESS_TOKEN_TYPE}
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
    
def generate_password_reset_token(email: str) -> str: # ฟังก์ชันนี้จะสร้าง token สำหรับการรีเซ็ตรหัสผ่านของผู้ใช้ โดยใช้ email ของผู้ใช้เป็นข้อมูลหลักในการสร้าง token และกำหนดเวลาหมดอายุของ token
    expires = datetime.now(UTC) + timedelta(hours=settings.EMAIL_RESET_TOKEN_EXPIRE_HOURS)
    to_encode = {"exp": expires, "sub": email, "type": PASSWORD_RESET_TOKEN_TYPE}
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_password_reset_token(token: str) -> str | None: #ตรงนี้คือการตรวจสอบ token จาก email ที่ส่งไปให้ผู้ใช้ ว่า token นั้นถูกต้องหรือไม่ และยังไม่หมดอายุ
    try:
        decoded_token = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        return None
    if decoded_token.get("type") != PASSWORD_RESET_TOKEN_TYPE:
        return None
    if not isinstance(decoded_token.get("sub"), str):
        return None
    return decoded_token.get("sub")

# refresh token
def generate_refresh_token() -> str:
    return secrets.token_urlsafe(32)

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()