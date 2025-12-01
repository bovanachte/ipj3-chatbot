from app.domain.repositories import IRulesRepository
from app.infrastructure.utils.embeddings import embed
from app.infrastructure.rules_repository import RulesRepository

class IngestionService:
    def __init__(self, rules_repository: IRulesRepository):
        self.repo = rules_repository

    def chunk_text(self, text: str, size=500, overlap=50):
        text = text.strip()
        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + size
            chunk = text[start:end]

            chunks.append(chunk.strip())

            start = end - overlap if end - overlap > start else end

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
