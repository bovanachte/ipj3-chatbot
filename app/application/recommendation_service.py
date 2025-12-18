import os
import requests

class RecommendationService:
    def __init__(self):
        self.base_url = os.getenv(
            "RECOMMENDER_BASE_URL",
            "http://localhost:8002"
        ).rstrip("/")

    def recommend(self, player_id: str) -> list[dict]:
        resp = requests.get(
            f"{self.base_url}/recommend",
            params={"player_id": player_id},
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json().get("recommendations", [])
