import os
import requests

from app.domain.repositories import IRulesRepository
from app.infrastructure.utils.cache_utils import normalize, sha256
from app.infrastructure.postgres.models import EmbeddingCacheModel

def embed(text: str, repo: IRulesRepository):
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    model = os.getenv("OLLAMA_EMBED_MODEL", "mxbai-embed-large")

    normalized = normalize(text)
    query_hash = sha256(normalized + model)

    cached = repo.get_cached_embedding(query_hash)

    if cached is not None:
        return cached

    response = requests.post(
        f"{base_url}/api/embeddings",
        json={"model": model, "prompt": text},
        timeout=120,
    )
    response.raise_for_status()

    data = response.json()

    if "embedding" not in data:
        raise ValueError(f"Missing embedding field: {data}")

    embedding = data["embedding"]

    repo.save_embedding(
        query_hash=query_hash,
        query_text=normalized,
        embedding=embedding,
        model=model,
    )

    return embedding