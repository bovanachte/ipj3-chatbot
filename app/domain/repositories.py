from abc import ABC, abstractmethod

class IRulesRepository(ABC):

    @abstractmethod
    def query_similar_rules(self, question: str, game_name: str) -> str:
        pass

    @abstractmethod
    def save_rule_chunk(self, game_name: str, index: int, text: str, embedding):
        pass

    @abstractmethod
    def save_nav_chunk(self, team_id: str, index: int, text: str, embedding):
        pass

    @abstractmethod
    def get_all_games(self):
        pass

