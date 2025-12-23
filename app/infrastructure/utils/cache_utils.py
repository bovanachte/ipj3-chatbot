import hashlib

def normalize(text: str) -> str:
    return " ".join(text.lower().strip().split())

def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
