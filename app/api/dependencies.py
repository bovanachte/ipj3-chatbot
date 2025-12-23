from fastapi import Depends
from sqlalchemy.orm import Session

from app.infrastructure.postgres.database import get_db
from app.application.chat_service import ChatService
from app.domain.domain_service.game_detector import GameDetector
from app.application.ingestion_service import IngestionService
from app.infrastructure.repositories import NavRepository, RulesRepository
from app.infrastructure.utils.scraper import SitemapScraper


def get_chat_service(db: Session = Depends(get_db)) -> ChatService:
    repo = RulesRepository(db)
    detector = GameDetector()
    return ChatService(repo=repo, detector=detector)


def get_ingestion_service(db: Session = Depends(get_db)) -> IngestionService:
    repo = RulesRepository(db)
    nav_repo = NavRepository(db)

    scraper = SitemapScraper()
    return IngestionService(repo=repo, nav_repo=nav_repo, scraper=scraper)