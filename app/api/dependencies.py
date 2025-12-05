from fastapi import Depends
from sqlalchemy.orm import Session

from app.infrastructure.postgres.database import get_db
from app.infrastructure.rules_repository import RulesRepository
from app.application.chat_service import ChatService
from app.domain.domain_service.game_detector import GameDetector
from app.application.ingestion_service import IngestionService

def get_chat_service(db: Session = Depends(get_db)) -> ChatService:
    repo = RulesRepository(db)
    detector = GameDetector()
    return ChatService(repo=repo, detector=detector)


def get_ingestion_service(db: Session = Depends(get_db)) -> IngestionService:
    repo = RulesRepository(db)
    return IngestionService(repo=repo)