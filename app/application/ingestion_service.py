import re
from typing import List
from app.domain.repositories import IRulesRepository
from app.infrastructure.utils.embeddings import embed

class IngestionService:
    def __init__(self, repo: IRulesRepository):
        self.repo = repo

    def chunk_text(
        self,
        text: str,
        max_tokens: int = 180,
        overlap_sentences: int = 1
    ) -> List[str]:

        text = text.replace("\r\n", "\n").strip()

        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        chunks = []

        for para in paragraphs:

            word_count = len(para.split())

            if word_count <= max_tokens:
                chunks.append(para)
                continue

            sentences = self._split_into_sentences(para)

            current = []
            current_len = 0

            for sent in sentences:
                sent_tokens = len(sent.split())

                if current_len + sent_tokens > max_tokens:
                    chunks.append(" ".join(current))

                    current = current[-overlap_sentences:] if overlap_sentences > 0 else []
                    current_len = sum(len(s.split()) for s in current)

                current.append(sent)
                current_len += sent_tokens

            if current:
                chunks.append(" ".join(current))

        return chunks

    def _split_into_sentences(self, text: str) -> List[str]:
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]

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
