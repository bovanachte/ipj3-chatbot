import traceback

from fastapi import FastAPI
import psycopg2
import subprocess
import json
import requests
from pydantic import BaseModel

app = FastAPI()
DB = "postgresql://user:password@localhost:5434/chatbot"


class ChatRequest(BaseModel):
    question: str


def embed(text: str):
    try:
        response = requests.post(
            "http://localhost:11434/api/embeddings",
            json={
                "model": "mxbai-embed-large",
                "prompt": text
            }
        )
        response.raise_for_status()
        data = response.json()

        if "embedding" not in data:
            raise ValueError(f"No 'embedding' key in response: {data}")

        return data["embedding"]

    except requests.RequestException as e:
        raise RuntimeError(f"Failed to get embedding from Ollama API: {e}")


def query_rules(question):
    conn = psycopg2.connect(DB)
    cur = conn.cursor()

    q_embed = embed(question)

    cur.execute("""
                SELECT content
                FROM game_rules
                WHERE game_name = 'connect4'
                ORDER BY embedding <=> %s::vector
                    LIMIT 5;
                """, (q_embed,))

    results = [r[0] for r in cur.fetchall()]

    cur.close()
    conn.close()

    return "\n\n".join(results)


@app.post("/chat")
async def chat(payload: ChatRequest):
    try:
        question = payload.question

        context = query_rules(question)

        prompt = f"""
        You are a board game rules assistant.
        User question: {question}

        Relevant rules:
        {context}

        Answer ONLY using the provided rules.
            """

        print("Prompt: " + prompt)

        # Call the LLM
        result = subprocess.run(
            ["ollama", "run", "gemma"],
            input=prompt.encode(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

        print("Return code:", result.returncode)
        print("STDOUT:", result.stdout.decode())
        print("STDERR:", result.stderr.decode())

        if result.returncode != 0:
            error_msg = result.stderr.decode()
            return {"error": f"Ollama call failed:\n{error_msg}"}

        answer = result.stdout.decode().strip()
        return {"answer": answer}

    except Exception as e:
        traceback.print_exc()
        return {"error": str(e)}
