

from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends, HTTPException, status, APIRouter, Request, Response
from datetime import timedelta, datetime, UTC
from typing import Annotated 


from app.schemas.schema_token import TokenBase
from app.schemas.schema_user import UserPublic
from app.models.model_user import User
from app.api.deps import SessionDep
from app.api.core import security
from app.api.core.config import settings
from app import curd


def _set_refresh_cookie(response: Response, raw_token: str) -> None:
    response.set_cookie(
        key=settings.REFRESH_TOKEN_COOKIE_NAME,
        value=raw_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        path=settings.API_V1_STR
    )
  
def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        key=settings.REFRESH_TOKEN_COOKIE_NAME,
        path=settings.API_V1_STR
    )

router = APIRouter(
    prefix="/login",
    tags=["login"],
)

@router.post("/access-token", response_model=TokenBase)
def login_access_token(session: SessionDep, response: Response, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]) -> TokenBase:
    user = curd.authenticate(session, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user",
        )
    db_token ,raw_refresh = curd.create_refresh_token(session, user.id)
    _set_refresh_cookie(response, raw_refresh)
    token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)   
   
    return TokenBase(access_token=security.create_access_token(user.id, expires_delta=token_expires)
                    
    )
@router.post("/refresh", response_model=TokenBase)
def refresh_access_token(session: SessionDep, request: Request, response: Response) -> TokenBase:
    raw_refresh = request.cookies.get(settings.REFRESH_TOKEN_COOKIE_NAME)
    if not raw_refresh:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing refresh token cookie",
            headers={"WWW-Authenticate": "Bearer"},
        )
    db_token = curd.get_refresh_token(session, raw_refresh)
    if not db_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if db_token.is_revoked == True:
        curd.revoke_token_family(session, db_token.family_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token revoked",
            headers={"WWW-Authenticate": "Bearer"},
        )
    expires_at = db_token.expires_at
    if expires_at.tzinfo is None :
        expires_at = expires_at.replace(tzinfo=UTC)
        
    if expires_at < datetime.now(UTC):
        curd.revoke_refresh_token(session, db_token)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = session.get(User, db_token.user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive user",
            headers={"WWW-Authenticate": "Bearer"},
        )
    curd.revoke_refresh_token(session, db_token)
    new_db_token, new_raw_refresh = curd.create_refresh_token(session, user.id, family_id=db_token.family_id)
    _set_refresh_cookie(response, new_raw_refresh)
    token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return TokenBase(
        access_token=security.create_access_token(user.id, expires_delta=token_expires)
    )