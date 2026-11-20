from fastapi import APIRouter
from pydantic import EmailStr
import logging

from app.api.deps import SessionDep
from app.curd import get_user_by_email
from app.api.core.security import generate_password_reset_token
from app.api.core.utils import generate_reset_password_email, send_email
from app.schemas.schema_token import Message

router = APIRouter(
    tags=["reset-password"]
)
logger = logging.getLogger(__name__)

@router.post("/password-recovery/{email}",response_model=Message)
def recover_password(session:SessionDep, email:EmailStr) ->Message:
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

    return Message(message="If that email exists, a password recovery email has been sent.")
