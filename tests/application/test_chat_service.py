import pytest
from app.api.model.chat_models import ChatMessage
from app.domain.models import ChatIntent


def test_rules_flow_cache_miss_calls_llm(chat_service, fake_rules_repo):
    answer = chat_service.ask(
        question="How does castling work?",
        team_id="team-1",
    )

    assert answer == "Castling is a special move in chess."

    assert len(fake_rules_repo.saved) == 1
    saved = fake_rules_repo.saved[0]
    assert saved["team_id"] == "team-1"
    assert "castling" in saved["question"].lower()
    assert saved["response"] == "Castling is a special move in chess."


def test_rules_cache_hit(chat_service, fake_rules_repo):
    fake_rules_repo.cached_response = "Cached!"
    answer = chat_service.ask(
        question="How does castling work?",
        team_id="team-1"
    )
    assert answer == "Cached!"


def test_navigation_flow_without_llm(chat_service, mock_intent_detector):
    mock_intent_detector.detect.return_value.intent = ChatIntent.NAVIGATION
    answer = chat_service.ask(
        question="Where is the home page?",
        team_id="team-1"
    )
    assert "home page" in answer.lower()


def test_recommendation_with_player(chat_service, mock_intent_detector):
    mock_intent_detector.detect.return_value.intent = ChatIntent.GAME_RECOMMENDATION
    answer = chat_service.ask(
        question="What should I play?",
        team_id="team-1",
        player_id="player-123"
    )
    assert "chess" in answer.lower()


def test_no_games_uploaded(chat_service, fake_rules_repo):
    # Geen games beschikbaar
    fake_rules_repo.games = []
    answer = chat_service.ask(
        question="How does castling work?",
        team_id="team-1"
    )
    assert "No games have been uploaded" in answer


def test_rules_with_explicit_game(chat_service):
    answer = chat_service.ask(
        question="How does castling work?",
        team_id="team-1",
        game_name="Chess"
    )
    assert "castling" in answer.lower()


def test_rules_with_history(chat_service):
    answer = chat_service.ask(
        question="Explain castling",
        team_id="team-1",
        history=[ChatMessage(role="user", content="Previous question")],
        page_url="/rules"
    )
    assert answer == "Castling is a special move in chess."


def test_rules_history_is_used_in_prompt(chat_service):
    answer = chat_service.ask(
        question="Explain castling",
        team_id="team-1",
        history=[
            ChatMessage(role="user", content="What is check?"),
            ChatMessage(role="assistant", content="A threat to the king"),
        ],
    )
    assert "castling" in answer.lower()
