import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.core.database import Base, get_db

# Create test sqlite db
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

def test_read_main(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "AI Intelligent Ticket Automation REST Server Active"}

def test_register_and_login(client):
    # Test signup
    reg_response = client.post(
        "/api/v1/auth/register",
        json={"email": "tester@example.com", "full_name": "Test User", "password": "securepassword", "role": "Employee"}
    )
    assert reg_response.status_code == 201
    assert reg_response.json()["email"] == "tester@example.com"
    
    # Test signin
    login_response = client.post(
        "/api/v1/auth/login",
        data={"username": "tester@example.com", "password": "securepassword"}
    )
    assert login_response.status_code == 200
    assert "access_token" in login_response.json()
