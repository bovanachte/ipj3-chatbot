import pytest
from unittest.mock import MagicMock, create_autospec, patch

from sqlalchemy.orm import Session

from app.application.chat_service import ChatService
from app.domain.models import ChatIntent
from app.infrastructure.repositories import RulesRepository, NavRepository


class FakeNavRepo:
    def __init__(self):
        self.saved = []

    def save_nav_chunk(self, team_id, index, text, embedding):
        self.saved.append({
            "team_id": team_id,
            "index": index,
            "text": text,
            "embedding": embedding,
        })

    def query_similar_nav(self, question, team_id, top_k=3):
        return f"Home page for {team_id}"


class FakeRulesRepo:
    def __init__(self):
        self.saved = []
        self.deleted = False
        self.committed = False
        self.rolled_back = False
        self.games = ["Chess"]
        self.cached_response = None

    def get_games_for_team(self, team_id):
        return self.games

    def get_cached_response(self, **kwargs):
        return self.cached_response

    def save_response(self, **kwargs):
        self.saved.append(kwargs)

    def delete_rules_for_game(self, team_id, game_name):
        self.deleted = True

    def save_rule_chunk(self, **kwargs):
        self.saved.append(kwargs)

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True

    def query_similar_rules(self, team_id, question, game_name, top_k=3):
        return f"Relevant rules for {question}"



class FakeScraper:
    def fetch_and_parse(self, url):
        return [
            type("NavItem", (), {
                "title": "Home",
                "location": "/home",
                "description": "Homepage",
                "requires_auth": False,
                "is_template": False
            })()
        ]


@pytest.fixture
def mock_db_session():
    session = create_autospec(Session, instance=True, spec_set=True)
    session.add = MagicMock()
    session.commit = MagicMock()
    session.query.return_value.filter.return_value.first.return_value = None
    return session

@pytest.fixture
def rules_repo(mock_db_session):
    return RulesRepository(mock_db_session)

@pytest.fixture
def nav_repo(mock_db_session):
    return NavRepository(mock_db_session)

@pytest.fixture
def fake_nav_repo():
    return FakeNavRepo()

@pytest.fixture
def fake_rules_repo():
    return FakeRulesRepo()

@pytest.fixture
def fake_scraper():
    return FakeScraper()


@pytest.fixture
def mock_game_detector():
    detector = MagicMock()
    detector.detect_game.return_value = "Chess"
    return detector


@pytest.fixture
def mock_intent_detector():
    detector = MagicMock()
    detector.detect.return_value = MagicMock(
        intent=ChatIntent.GAME_RULES,
        confidence=1.0
    )
    return detector


@pytest.fixture
def mock_recommender():
    recommender = MagicMock()
    recommender.recommend.return_value = ["Chess", "Checkers"]
    return recommender


@pytest.fixture
def chat_service(
    fake_rules_repo,
    fake_nav_repo,
    mock_game_detector,
    mock_intent_detector,
    mock_recommender
):
    return ChatService(
        rules_repo=fake_rules_repo,
        detector=mock_game_detector,
        intent_detector=mock_intent_detector,
        recommender=mock_recommender,
        nav_repo=fake_nav_repo,
    )

@pytest.fixture(autouse=True)
def mock_llm():
    with patch("app.application.chat_service.generate_llm_answer") as mock:
        def fake_llm(prompt):
            if "castling" in prompt.lower():
                return "Castling is a special move in chess."
            if "home page" in prompt.lower():
                return "You can find the home page at /home."
            if "recommendation" in prompt.lower():
                return "You should play Chess."
            return "Mocked LLM answer"
        mock.side_effect = fake_llm
        yield mock
