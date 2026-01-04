# tests/repositories/test_rules_repository.py
import pytest
from unittest.mock import MagicMock

def test_save_embedding_calls_commit(rules_repo):
    rules_repo.save_embedding(
        query_hash="hash123",
        query_text="test question",
        embedding=[0.1, 0.2, 0.3],
        model="mymodel"
    )
    assert rules_repo.db.add.called
    assert rules_repo.db.commit.called

def test_get_cached_embedding_none(rules_repo):
    result = rules_repo.get_cached_embedding("nonexistent_hash")
    assert result is None

def test_save_and_get_response(rules_repo):
    rules_repo.save_response(
        team_id="team-1",
        question="What are the rules?",
        game_name="Chess",
        context="some context",
        model="model-x",
        response="Move pawns forward"
    )

    mock_cached = MagicMock()
    mock_cached.response = "Move pawns forward"
    rules_repo.db.query.return_value.filter.return_value.first.return_value = mock_cached

    cached = rules_repo.get_cached_response(
        team_id="team-1",
        question="What are the rules?",
        game_name="Chess",
        context="some context",
        model="model-x"
    )
    assert cached == "Move pawns forward"
