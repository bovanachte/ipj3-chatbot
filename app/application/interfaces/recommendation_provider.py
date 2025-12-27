from abc import ABC, abstractmethod


class IRecommendationProvider(ABC):

    @abstractmethod
    def recommend(self, user_id: str) -> list[str]:
        pass
