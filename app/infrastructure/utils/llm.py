import os
import requests

from config.settings import settings


def generate_llm_answer(prompt: str) -> str:
    try:
        resp = requests.post(
            f"{settings.OLLAMA_BASE_URL}/api/generate",
            json={"model": settings.OLLAMA_MODEL, "prompt": prompt, "stream": False},
            timeout=120,
        )
    except requests.RequestException as e:
        raise RuntimeError(f"Could not reach Ollama at {settings.OLLAMA_BASE_URL}: {e}") from e

    if not resp.ok:
        # Belangrijk: NIET terugvallen naar CLI, maar duidelijke fout geven
        raise RuntimeError(
            f"Ollama error {resp.status_code} from {settings.OLLAMA_BASE_URL}/api/generate: {resp.text}"
        )

    data = resp.json()
    return (data.get("response") or "").strip()