import os
from app.utils.embeddings import embed
from app.infrastructure.rules_repository import RulesRepository

class IngestionService:
    def __init__(self):
        self.repo = RulesRepository()

    def chunk_text(self, text: str, size=500):
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        chunks = []
        current = ""

        for p in paragraphs:
            if len(current) + len(p) < size:
                current += p + "\n\n"
            else:
                chunks.append(current.strip())
                current = p + "\n\n"

        if current.strip():
            chunks.append(current.strip())

        return chunks

    def ingest_rules(self, game_name: str, filepath: str):
        with open(filepath, "r", encoding="utf-8") as f:
            full_text = f.read()

        chunks = self.chunk_text(full_text)

        for i, chunk in enumerate(chunks):
            vector = embed(chunk)
            self.repo.save_rule_chunk(game_name, i, chunk, vector)

        return len(chunks)

    def ingest_rules_from_text(self, game_name: str, text: str):
        chunks = self.chunk_text(text)
        total = 0

        for i, chunk in enumerate(chunks):
            if not chunk.strip():
                continue
            vector = embed(chunk)
            self.repo.save_rule_chunk(game_name, i, chunk, vector)
            total += 1

        return total
