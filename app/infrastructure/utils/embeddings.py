import os
import requests


def embed(text: str):
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    model = os.getenv("OLLAMA_EMBED_MODEL", "mxbai-embed-large")

    response = requests.post(
        f"{base_url}/api/embeddings",
        json={"model": model, "prompt": text},
        timeout=120,
    )
    response.raise_for_status()

    data = response.json()

    if "embedding" not in data:
        raise ValueError(f"Missing embedding field: {data}")

    return data["embedding"]
