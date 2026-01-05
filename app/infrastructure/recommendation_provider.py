import requests

from app.application.interfaces.recommendation_provider import IRecommendationProvider
from config.settings import settings



class HttpRecommendationProvider(IRecommendationProvider):

    def recommend(self, user_id: str) -> list[str]:
        url = f"{settings.RECOMMENDATION_API_URL}/api/recommend/{user_id}"

        resp = requests.get(url, timeout=10)
        resp.raise_for_status()

        data = resp.json()
        return data.get("content_based_recommendations", [])
