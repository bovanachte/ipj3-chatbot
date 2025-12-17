from abc import ABC, abstractmethod

class IRulesRepository(ABC):

    @abstractmethod
    def query_similar_rules(self, question: str, game_name: str) -> str:
        pass

    @abstractmethod
    def save_rule_chunk(self, game_name: str, index: int, text: str, embedding, team_id:str):
        pass

    @abstractmethod
    def get_all_games(self):
        pass