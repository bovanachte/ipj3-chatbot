import psycopg2
import textwrap
import subprocess
import json
import os
import requests

DB = "postgresql://user:password@localhost:5434/chatbot"
GAME_NAME = "connect4"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_PATH = os.path.join(BASE_DIR, "..", "rules", "connect4.txt")

with open(FILE_PATH, "r", encoding="utf-8") as f:
    text = f.read()

def chunk_text(text, size=500):
    paragraphs = text.split("\n\n")
    chunks = []
    current = ""

    for p in paragraphs:
        if len(current) + len(p) < size:
            current += p + "\n\n"
        else:
            chunks.append(current.strip())
            current = p + "\n\n"

    if current:
        chunks.append(current.strip())

    return chunks

chunks = chunk_text(text)

print(f"Created {len(chunks)} chunks.")


def embed(text):
    response = requests.post(
        "http://localhost:11434/api/embeddings",
        json={
            "model": "mxbai-embed-large",
            "prompt": text
        }
    )
    data = response.json()
    return data["embedding"]

conn = psycopg2.connect(DB)
cur = conn.cursor()

for i, chunk in enumerate(chunks):
    embedding = embed(chunk)

    cur.execute("""
        INSERT INTO game_rules (game_name, chunk_index, content, embedding)
        VALUES (%s, %s, %s, %s)
    """, (GAME_NAME, i, chunk, embedding))

conn.commit()
cur.close()
conn.close()

print("Done! Rules stored with embeddings.")
