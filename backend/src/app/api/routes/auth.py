
from typing import Any
from app.api.core.security import verify_password
from typing_extensions import Annotated
from fastapi import Depends, HTTPException, status, APIRouter, Request, Response
from app.schemas.schema_user import UserPublic, UserRegister, UserUpdateMe, UserUpdatePassword

from app import curd
from app.api.deps import Current_userDep, SessionDep
from app.schemas.schema_token import Message
from app.api.core.config import settings
from app.api.routes.login import _set_refresh_cookie, _clear_refresh_cookie


router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)

@router.post("/create-user", response_model=UserPublic)
def create_user(session: SessionDep, user_create: UserRegister):
    user = curd.get_user_by_email(session, 
                                  email= user_create.email)
    if user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,detail="Email already registered")
    user = curd.create_user(session, user_create)
    return user
        
@router.get("/me", response_model=UserPublic)
def read_users_me(current_user: Current_userDep) -> Any:
    return current_user

@router.post("/logout", response_model=Message)
def logout(request: Request, response: Response, session: SessionDep) -> Message:
    raw_refresh = request.cookies.get(settings.REFRESH_TOKEN_COOKIE_NAME)
    if raw_refresh:
        db_token = curd.get_refresh_token(session, raw_refresh)
        if db_token and not db_token.is_revoked:
            curd.revoke_refresh_token(session, db_token)
    _clear_refresh_cookie(response)
    return Message(message="Logged out successfully")

@router.patch("/update-me", response_model=UserPublic)
def update_me(session: SessionDep, user_Current: Current_userDep, user_update: UserUpdateMe) -> Any:
    update_user = user_update.model_dump(exclude_unset=True)
    if "email" in update_user:
        if update_user["email"] == None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email cannot be None"
            )
        update_user["email"] = update_user["email"].lower()
        existing = curd.get_user_by_email(session, update_user["email"])
        if existing and existing.id != user_Current.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
    user_Current.sqlmodel_update(update_user)
    session.add(user_Current)
    session.commit()
    session.refresh(user_Current)
    return user_Current

@router.patch("/update-password", response_model=UserPublic)
def update_password(session: SessionDep, user_Current: Current_userDep, new_password: UserUpdatePassword) -> Any:
    verify = verify_password(new_password.current_password, user_Current.hashed_password)
    if not verify:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    if new_password.current_password == new_password.new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password cannot be the same as the current password"
        )
    user_Current = curd.update_user_password(session, user_Current, new_password.new_password)
    return user_Current
    