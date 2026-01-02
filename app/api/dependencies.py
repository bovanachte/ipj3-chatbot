from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.recommendation_service import RecommendationService
from app.infrastructure.utils.intent_detector import LlmIntentDetector
from app.infrastructure.postgres.database import get_db
from app.infrastructure.recommendation_provider import HttpRecommendationProvider
from app.application.chat_service import ChatService
from app.domain.domain_service.game_detector import GameDetector
from app.application.ingestion_service import IngestionService
from app.infrastructure.repositories import NavRepository, RulesRepository
from app.infrastructure.utils.scraper import SitemapScraper


def get_chat_service(db: Session = Depends(get_db)) -> ChatService:
    rules_repo = RulesRepository(db)
    nav_repo = NavRepository(db)
    detector = GameDetector()
    intent_detector = LlmIntentDetector()

    recommendation_provider = HttpRecommendationProvider()
    recommender = RecommendationService(recommendation_provider)

    return ChatService(
        rules_repo=rules_repo,
        nav_repo=nav_repo,
        detector=detector,
        intent_detector=intent_detector,
        recommender=recommender,
    )


def get_ingestion_service(db: Session = Depends(get_db)) -> IngestionService:
    rules_repo = RulesRepository(db)
    nav_repo = NavRepository(db)

    scraper = SitemapScraper()
    return IngestionService(rules_repo=rules_repo, nav_repo=nav_repo, scraper=scraper)