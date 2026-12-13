from fastapi import APIRouter, HTTPException, status
from pydantic import EmailStr
import logging

from app.api.deps import SessionDep
from app.curd import get_user_by_email, update_user_password
from app.api.core.security import generate_password_reset_token, verify_password_reset_token
from app.api.core.utils import generate_reset_password_email, send_email
from app.schemas.schema_token import Message
from app.schemas.schema_user import NewPassword

router = APIRouter(
    tags=["reset-password"]
)
logger = logging.getLogger(__name__)

@router.post("/password-recovery/{email}",response_model=Message)
def recover_password(session:SessionDep, email:EmailStr) -> Message:
    user = get_user_by_email(session, email)

    if user and user.is_active:
        token = generate_password_reset_token(user.email)
        email_data = generate_reset_password_email(email=user.email, token=token)
        try:
            send_email(
                email_to=user.email,
                subject=email_data.subject,
                html_content=email_data.html_content,
            )
        except Exception:
            logger.exception("Failed to send password recovery email to user id=%s", user.id)
    return Message(message="If that email is registered, we sent a password recovery link")

@router.post("/reset-password", response_model=Message)
def reset_password(session:SessionDep, body: NewPassword) -> Message:
    email = verify_password_reset_token(token=body.token)
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired token"
        )
    user = get_user_by_email(session, email = email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    update_user_password(session, user, body.new_password)
    return Message(message="Password reset successful")