import os
import requests


def generate_llm_answer(prompt: str) -> str:
    """
    Uses Ollama via HTTP (recommended, works with Docker).
    Env:
      - OLLAMA_BASE_URL (default http://localhost:11434)
      - OLLAMA_MODEL (default gemma3:1b)
    """
    model = os.getenv("OLLAMA_MODEL", "gemma3:1b")
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")

    try:
        resp = requests.post(
            f"{base_url}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=120,
        )
    except requests.RequestException as e:
        raise RuntimeError(f"Could not reach Ollama at {base_url}: {e}") from e

    if not resp.ok:
        # Belangrijk: NIET terugvallen naar CLI, maar duidelijke fout geven
        raise RuntimeError(
            f"Ollama error {resp.status_code} from {base_url}/api/generate: {resp.text}"
        )

    data = resp.json()
    return (data.get("response") or "").strip()