from abc import ABC, abstractmethod
from typing import Optional


class IRulesRepository(ABC):

    @abstractmethod
    def query_similar_rules(self, question: str, game_name: str) -> str:
        pass

    @abstractmethod
    def save_rule_chunk(self, game_name: str, index: int, text: str, embedding):
        pass

    @abstractmethod
    def get_all_games(self):
        pass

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
            question: str,
            game_name: str | None,
            context: str,
            model: str,
    ) -> Optional[str]:
        pass

    @abstractmethod
    def save_response(
            self,
            question: str,
            game_name: str | None,
            context: str,
            model: str,
            response: str,
    ) -> None:
        pass