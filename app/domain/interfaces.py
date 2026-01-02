from abc import ABC, abstractmethod
from typing import Optional

from app.domain.models import IntentResult


class IScraper(ABC):

    @abstractmethod
    def fetch_and_parse(self, url: str):
        pass

class IIntentDetector(ABC):
    @abstractmethod
    def detect(self, question: str) -> IntentResult:
        pass

class IGameDetector(ABC):
    @abstractmethod
    def detect_game(self, question: str, games: list[str]) -> str:
        pass

class ICacheRepository(ABC):
    @abstractmethod
    def get_cached_embedding(self, query_hash: str):
        pass

    @abstractmethod
    def save_embedding(
            self,
            query_hash: str,
            query_text: str,
            embedding,
            model: str,
    ) -> None:
        pass

    @abstractmethod
    def get_cached_response(
            self,
            team_id: str,
            question: str,
            game_name: str | None,
            context: str,
            model: str,
    ) -> Optional[str]:
        pass

    @abstractmethod
    def save_response(
            self,
            team_id: str,
            question: str,
            game_name: str | None,
            context: str,
            model: str,
            response: str,
    ) -> None:
        pass


class IRulesRepository(ICacheRepository):

    @abstractmethod
    def query_similar_rules(self, team_id: str, question: str, game_name: str) -> str:
        pass

    @abstractmethod
    def save_rule_chunk(self, team_id: str, game_name: str, index: int, text: str, embedding):
        pass

    @abstractmethod
    def get_games_for_team(self, team_id: str) -> list[str]:
        pass

    @abstractmethod
    def delete_rules_for_game(self, team_id, game_name):
        pass

    @abstractmethod
    def commit(self) -> None:
        pass

    @abstractmethod
    def rollback(self) -> None:
        pass


class INavRepository(ICacheRepository):
    @abstractmethod
    def save_nav_chunk(self, team_id: str, index: int, text: str, embedding):
        pass

    @abstractmethod
    def query_similar_nav(self, question: str, team_id: str, top_k: int = 3) -> str:
        pass

