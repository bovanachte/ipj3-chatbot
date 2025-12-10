import re
from typing import List, Optional

import spacy
from spacy.language import Language

from app.domain.repositories import IRulesRepository
from app.infrastructure.utils.embeddings import embed

_SPACY_MODEL: Optional[Language] = None

def _get_spacy_model(name: str = "en_core_web_md") -> Language:
    global _SPACY_MODEL
    if _SPACY_MODEL is None:
        _SPACY_MODEL = spacy.load(name, disable=["ner", "textcat"])
    return _SPACY_MODEL

class IngestionService:
    def __init__(self, repo: IRulesRepository, spacy_model: str = "en_core_web_md"):
        self.repo = repo
        self.nlp = _get_spacy_model(spacy_model)

    def semantic_chunk(
        self,
        text: str,
        max_tokens: int = 180,
        min_tokens: int = 40,
        sim_break_threshold: float = 0.30,
        overlap_sentences: int = 1
    ) -> List[str]:
        text = self._normalize(text)
        sections = self._split_into_sections(text)

        final_chunks: List[str] = []
        for section in sections:
            paragraphs = self._split_into_paragraphs(section)
            for para in paragraphs:
                if self._token_count_doc(self.nlp(para)) <= max_tokens:
                    final_chunks.append(para)
                    continue

                sent_chunks = self._semantic_sentence_chunk(
                    para,
                    max_tokens=max_tokens,
                    sim_break_threshold=sim_break_threshold,
                    overlap_sentences=overlap_sentences
                )
                final_chunks.extend(sent_chunks)

        final_chunks = self._merge_small_chunks(final_chunks, min_tokens)
        return final_chunks

    def _normalize(self, text: str) -> str:
        text = text.replace("\r\n", "\n")
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def _normalize_lines(self, text: str) -> List[str]:
        text = text.replace("\r\n", "\n")
        lines = [ln.rstrip() for ln in text.split("\n")]
        return lines

    def _is_main_heading(self, line: str, next_line: Optional[str]) -> bool:
        if not line or line.strip() == "":
            return False

        stripped = line.strip()

        if re.match(r'^\d+\.\s+', stripped):
            return True

        words = stripped.split()
        if stripped.isupper() and len(words) >= 1:
            return True

        if next_line is not None and next_line.strip() == "" and re.match(r'^[A-Z][a-z0-9\(\)\-\' ]+$', stripped):
            if stripped.endswith(":"):
                return False
            if len(words) <= 6:
                return True

        return False

    def _split_into_sections(self, text: str) -> List[str]:
        lines = self._normalize_lines(text)
        heading_indices = []

        for i, ln in enumerate(lines):
            next_ln = lines[i + 1] if i + 1 < len(lines) else None
            if self._is_main_heading(ln, next_ln):
                heading_indices.append(i)

        if not heading_indices:
            return [text.strip()]

        sections: List[str] = []
        for idx_pos, start_idx in enumerate(heading_indices):
            heading_line = lines[start_idx].strip()

            end_idx = heading_indices[idx_pos + 1] if idx_pos + 1 < len(heading_indices) else len(lines)

            body_lines = lines[start_idx + 1:end_idx]
            while body_lines and body_lines[0].strip() == "":
                body_lines.pop(0)
            while body_lines and body_lines[-1].strip() == "":
                body_lines.pop()

            body = "\n".join(body_lines).strip()
            if body:
                sections.append(f"{heading_line}\n{body}")

        return sections

    def _split_into_paragraphs(self, section: str) -> List[str]:
        paragraphs = [p.strip() for p in section.split("\n\n") if p.strip()]
        return paragraphs

    def _semantic_sentence_chunk(
            self,
            paragraph: str,
            max_tokens: int,
            sim_break_threshold: float,
            overlap_sentences: int
    ) -> List[str]:
        doc = self.nlp(paragraph)
        sentences = list(doc.sents)

        if not sentences:
            sentences = [self.nlp(s) for s in re.split(r'(?<=[.!?])\s+', paragraph) if s.strip()]

        sent_tokens = [self._token_count_doc(s) for s in sentences]
        sent_vec_norms = [s.vector_norm for s in sentences]

        chunks: List[str] = []
        current_sents = []
        current_tokens = 0

        for i, sent in enumerate(sentences):
            tok_count = sent_tokens[i]

            if current_sents and (current_tokens + tok_count > max_tokens):
                chunks.append(" ".join([s.text.strip() for s in current_sents]))
                current_sents = current_sents[-overlap_sentences:] if overlap_sentences > 0 else []
                current_tokens = sum(self._token_count_doc(s) for s in current_sents)

            if current_sents:
                if sent_vec_norms[i] and sent_vec_norms[i - 1]:
                    sim = sent.similarity(sentences[i - 1])
                    if sim < sim_break_threshold:
                        chunks.append(" ".join([s.text.strip() for s in current_sents]))
                        current_sents = []
                        current_tokens = 0
                else:
                    if sent.text.strip()[0].isupper() and len(current_sents) > 1 and tok_count < 6:
                        chunks.append(" ".join([s.text.strip() for s in current_sents]))
                        current_sents = []
                        current_tokens = 0

            current_sents.append(sent)
            current_tokens += tok_count

        if current_sents:
            chunks.append(" ".join([s.text.strip() for s in current_sents]))

        return chunks

    def _merge_small_chunks(self, chunks: List[str], min_tokens: int) -> List[str]:
        merged: List[str] = []
        buffer = ""

        for c in chunks:
            if self._token_count_text(c) < min_tokens:
                buffer = (buffer + " " + c).strip()
            else:
                if buffer:
                    merged.append(buffer)
                    buffer = ""
                merged.append(c)
        if buffer:
            if merged:
                merged[-1] = merged[-1] + " " + buffer
            else:
                merged.append(buffer)
        cleaned = []
        for m in merged:
            s = re.sub(r"\s+", " ", m).strip()
            if s and (not cleaned or s != cleaned[-1]):
                cleaned.append(s)
        return cleaned

    def _token_count_doc(self, doc_or_span) -> int:
        return len([t for t in doc_or_span if not t.is_space])

    def _token_count_text(self, text: str) -> int:
        return len(self.nlp(text))

    def ingest_rules_from_text(self, game_name: str, text: str):
        chunks = self.semantic_chunk(text)

        total = 0
        for i, chunk in enumerate(chunks):
            if not chunk.strip():
                continue
            vector = embed(chunk)
            self.repo.save_rule_chunk(game_name, i, chunk, vector)
            total += 1
        return total
