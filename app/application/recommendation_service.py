from app.application.interfaces.recommendation_provider import IRecommendationProvider


class RecommendationService:
    def __init__(self, provider: IRecommendationProvider) -> None:
        self._provider = provider

    def recommend(self, user_id: str) -> list[str]:
        return self._provider.recommend(user_id)
