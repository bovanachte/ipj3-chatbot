import hashlib

def normalize(text: str) -> str:
    return " ".join(text.lower().strip().split())

def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def _build_cache_key(
    team_id: str,
    question: str,
    game_name: str | None,
    context: str,
    model: str,
) -> str:
    return sha256(
        str(team_id)
        + normalize(question)
        + (game_name or "")
        + sha256(context)
        + model
    )

