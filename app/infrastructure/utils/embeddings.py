import os
import requests

from app.domain.interfaces import IRulesRepository, INavRepository
from app.infrastructure.repositories import BaseRepository
from app.infrastructure.utils.cache_utils import normalize, sha256
from app.infrastructure.postgres.models import EmbeddingCacheModel
from config.settings import settings


def embed(text: str, repo: BaseRepository):

    normalized = normalize(text)
    query_hash = sha256(normalized + settings.OLLAMA_EMBED_MODEL)

    cached = repo.get_cached_embedding(query_hash)

    if cached is not None:
        return cached

    response = requests.post(
        f"{settings.OLLAMA_BASE_URL}/api/embeddings",
        json={"model": settings.OLLAMA_EMBED_MODEL, "prompt": text},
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
        model=settings.OLLAMA_EMBED_MODEL,
    )

    return embedding