import requests

def embed(text: str):
    response = requests.post(
        "http://localhost:11434/api/embeddings",
        json={"model": "mxbai-embed-large", "prompt": text}
    )
    response.raise_for_status()

    if response.status_code != 200:
        raise RuntimeError(f"Embedding API failed: {response.text}")

    data = response.json()

    if "embedding" not in data:
        raise ValueError(f"Missing embedding field: {data}")

    return data["embedding"]
