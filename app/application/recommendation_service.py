import os
import requests

class RecommendationService:
    def __init__(self):
        self.base_url = os.getenv(
            "RECOMMENDATION_API_URL",
            "http://localhost:8002"
        ).rstrip("/")

    def recommend(self, user_id: str) -> list[str]:
        url = f"{self.base_url}/api/recommend/{user_id}"

        resp = requests.get(
            url,
            timeout=10,
        )

        resp.raise_for_status()

        data = resp.json()
        return data.get("recommendations", [])
