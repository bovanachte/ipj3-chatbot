import pytest
from unittest.mock import patch

from app.application.ingestion_service import IngestionService


def test_ingest_sitemap_saves_navigation_chunks(
    fake_nav_repo,
    fake_rules_repo,
    fake_scraper
):
    service = IngestionService(
        rules_repo=fake_rules_repo,
        nav_repo=fake_nav_repo,
        scraper=fake_scraper
    )

    with patch("app.application.ingestion_service.embed", return_value=[0.1, 0.2, 0.3]):
        service.ingest_sitemap_data(
            url="https://example.com/sitemap.xml",
            team_id="team-1"
        )

    assert len(fake_nav_repo.saved) == 1

    saved = fake_nav_repo.saved[0]

    assert saved["team_id"] == "team-1"
    assert saved["index"] == 0
    assert "Title: Home" in saved["text"]
    assert saved["embedding"] == [0.1, 0.2, 0.3]

def test_semantic_chunk_returns_chunks(
    fake_nav_repo,
    fake_rules_repo,
    fake_scraper
):
    service = IngestionService(
        rules_repo=fake_rules_repo,
        nav_repo=fake_nav_repo,
        scraper=fake_scraper
    )

    text = (
        "This is the first sentence. "
        "This is the second sentence. "
        "This is the third sentence. "
        "This is the fourth sentence."
    )

    with patch("app.application.ingestion_service.embed", return_value=[1.0, 0.0, 0.0]):
        chunks = service.semantic_chunk(text)

    assert isinstance(chunks, list)
    assert len(chunks) >= 1
    assert all(isinstance(c, str) for c in chunks)

def test_ingest_rules_from_text_saves_and_commits(
    fake_nav_repo,
    fake_rules_repo,
    fake_scraper
):
    service = IngestionService(
        rules_repo=fake_rules_repo,
        nav_repo=fake_nav_repo,
        scraper=fake_scraper
    )

    text = (
        "Rule one applies here. "
        "Rule two applies here. "
        "Rule three applies here."
    )

    with patch("app.application.ingestion_service.embed", return_value=[0.5, 0.5, 0.5]):
        total = service.ingest_rules_from_text(
            team_id="team-1",
            game_name="chess",
            text=text
        )

    assert fake_rules_repo.deleted is True
    assert fake_rules_repo.committed is True
    assert fake_rules_repo.rolled_back is False

    assert total == len(fake_rules_repo.saved)
    assert total > 0

    saved = fake_rules_repo.saved[0]
    assert saved["team_id"] == "team-1"
    assert saved["game_name"] == "chess"
    assert isinstance(saved["embedding"], list)

def test_ingest_rules_from_text_rolls_back_on_exception(
    fake_nav_repo,
    fake_rules_repo,
    fake_scraper
):
    service = IngestionService(
        rules_repo=fake_rules_repo,
        nav_repo=fake_nav_repo,
        scraper=fake_scraper
    )

    def explode(*args, **kwargs):
        raise RuntimeError("DB failure")

    fake_rules_repo.save_rule_chunk = explode

    with patch("app.application.ingestion_service.embed", return_value=[0.1, 0.1, 0.1]):
        with pytest.raises(RuntimeError):
            service.ingest_rules_from_text(
                team_id="team-1",
                game_name="chess",
                text="Some rule text."
            )

    assert fake_rules_repo.deleted is True
    assert fake_rules_repo.rolled_back is True
    assert fake_rules_repo.committed is False

def test_format_nav_item_public_static(
    fake_nav_repo,
    fake_rules_repo,
    fake_scraper
):
    service = IngestionService(
        rules_repo=fake_rules_repo,
        nav_repo=fake_nav_repo,
        scraper=fake_scraper
    )

    item = fake_scraper.fetch_and_parse("x")[0]

    text = service._format_nav_item(item)

    assert "Title: Home" in text
    assert "Publicly accessible" in text
    assert "STATIC PAGE" in text
