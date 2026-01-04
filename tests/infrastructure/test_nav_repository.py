# tests/repositories/test_nav_repository.py
import pytest
from unittest.mock import MagicMock

def test_save_nav_chunk_calls_commit(nav_repo):
    nav_repo.save_nav_chunk(
        team_id="team-1",
        index=0,
        text="Homepage content",
        embedding=[0.1, 0.2]
    )
    assert nav_repo.db.add.called
    assert nav_repo.db.commit.called

def test_query_similar_nav_returns_text(nav_repo):
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = ["Homepage content"]
    nav_repo.db.execute = MagicMock(return_value=mock_result)

    result = nav_repo.query_similar_nav("Homepage", "team-1")
    assert "Homepage content" in result
