from abc import ABC, abstractmethod

class IScraper(ABC):

    @abstractmethod
    def fetch_and_parse(self, url: str):
        pass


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


class INavRepository(ABC):
    @abstractmethod
    def save_nav_chunk(self, team_id: str, index: int, text: str, embedding):
        pass

    @abstractmethod
    def query_similar_nav(self, question: str, team_id: str, top_k: int = 3) -> str:
        pass
