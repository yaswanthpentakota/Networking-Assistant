import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.main import app
from backend.database import Base, get_db
from backend import models, nlp_service

# Use an in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

# Mock NLP services so we don't load huge models during testing
def mock_extract_themes(text):
    return ["Mocked Theme 1", "Mocked Theme 2"]

def mock_generate_starters(desc, interests, themes):
    return ["Mocked Starter 1?", "Mocked Starter 2?"]

def mock_fact_check(query):
    return "Mocked Wikipedia summary."

nlp_service.extract_themes = mock_extract_themes
nlp_service.generate_starters = mock_generate_starters
nlp_service.fact_check = mock_fact_check

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to Personalized Networking Assistant API"}

def test_factcheck():
    response = client.get("/api/factcheck?query=blockchain")
    assert response.status_code == 200
    assert "summary" in response.json()
    assert response.json()["summary"] == "Mocked Wikipedia summary."

def test_generate_and_history():
    # Test generation
    gen_payload = {
        "event_description": "Test Event",
        "interests": "Testing"
    }
    response = client.post("/api/generate", json=gen_payload)
    assert response.status_code == 200
    data = response.json()
    assert "themes" in data
    assert "starters" in data
    assert "history_id" in data
    history_id = data["history_id"]
    
    # Test feedback
    feed_payload = {
        "history_id": history_id,
        "is_useful": True
    }
    response2 = client.post("/api/feedback", json=feed_payload)
    assert response2.status_code == 200
    assert response2.json()["is_useful"] is True

    # Test history retrieval
    response3 = client.get("/api/history")
    assert response3.status_code == 200
    hist = response3.json()
    assert len(hist) > 0
    item = hist[0] # most recent
    assert item["event_description"] == "Test Event"
    assert item["is_useful"] is True
