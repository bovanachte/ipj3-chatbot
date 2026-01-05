import pytest
from app.api.model.chat_models import ChatMessage

pytestmark = pytest.mark.integration


def test_chat_service_rules_flow_integration(chat_service):
    answer = chat_service.ask(
        question="How does castling work?",
        team_id="team-1",
        game_name="Chess",
    )

    assert isinstance(answer, str)
    assert answer


def test_chat_service_history_does_not_crash(chat_service):
    answer = chat_service.ask(
        question="Explain castling",
        team_id="team-1",
        game_name="Chess",
        history=[
            ChatMessage(role="user", content="What is check?"),
            ChatMessage(role="assistant", content="Threat to king"),
        ],
    )

    assert isinstance(answer, str)
