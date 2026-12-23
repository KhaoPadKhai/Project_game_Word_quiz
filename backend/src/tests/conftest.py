from app.api.core.config import settings
import pytest
from sqlalchemy.pool import StaticPool
from app.models.model_user import User
from app.models.model_refresh_token import RefreshToken
from sqlmodel import SQLModel, create_engine, Session
from app.api.deps import get_db
from app.main import app
from fastapi.testclient import TestClient

@pytest.fixture()
def session():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
@pytest.fixture()
def client(session :Session):
    def get_session_override():
        yield session
    app.dependency_overrides[get_db] = get_session_override
    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()
