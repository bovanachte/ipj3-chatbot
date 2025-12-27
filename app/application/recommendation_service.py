import os
import requests

from config.settings import settings


class RecommendationService:

    def recommend(self, user_id: str) -> list[str]:
        url = f"{settings.RECOMMENDATION_API_URL}/api/recommend/{user_id}"

        resp = requests.get(
            url,
            timeout=10,
        )

        resp.raise_for_status()

        data = resp.json()
        return data.get("recommendations", [])
