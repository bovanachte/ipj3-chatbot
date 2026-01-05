import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.bot_router import router

pytestmark = pytest.mark.integration


@pytest.fixture(scope="session")
def api_app():
    app = FastAPI()
    app.include_router(router)
    return app


@pytest.fixture
def client(api_app):
    return TestClient(api_app)


def test_chat_endpoint_happy_path(client):
    payload = {
        "question": "How does castling work?",
        "context": {
            "team_id": "team-1",
            "game_name": "Chess",
            "page_url": None
        },
        "history": [],
        "player_id": None
    }

    resp = client.post("/api/chat", json=payload)

    assert resp.status_code == 200
    body = resp.json()
    assert "answer" in body


def test_chat_endpoint_missing_team_id_validation(client):
    payload = {
        "question": "How does castling work?",
        "context": {},
        "history": [],
        "player_id": None
    }

    resp = client.post("/api/chat", json=payload)
    assert resp.status_code == 422
