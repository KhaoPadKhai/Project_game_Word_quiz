

from sqlmodel import Session
from app.api.core.config import settings
from app import curd
from app.api.core.security import get_password_hash
from app.api.core.connect_db import engine
from app.models.model_user import User

def init_db(session: Session) -> None:
    user = curd.get_user_by_email(session, settings.FIRST_SUPERUSER)
    if not user:
            user_in = User(
         email = settings.FIRST_SUPERUSER.lower(),
         hashed_password = get_password_hash(settings.FIRST_SUPERUSER_PASSWORD), 
         is_superuser = True,
         is_active = True, )
            
            session.add(user_in)
            session.commit()

def main():
    with Session(engine) as session:
        init_db(session)

if __name__ == "__main__":
    main()
  