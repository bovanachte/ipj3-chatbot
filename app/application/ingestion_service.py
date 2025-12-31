import re
import numpy as np
from typing import List, Optional
from numpy.linalg import norm

import spacy
from spacy.language import Language

from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.infrastructure.utils.embeddings import embed
from app.domain.interfaces import IScraper, INavRepository, IRulesRepository

_SPACY_MODEL: Optional[Language] = None


def _get_spacy_model(name: str = "en_core_web_md") -> Language:
    global _SPACY_MODEL
    if _SPACY_MODEL is None:
        _SPACY_MODEL = spacy.load(name, disable=["ner", "textcat"])
    return _SPACY_MODEL


class IngestionService:
    def __init__(self, rules_repo: IRulesRepository, nav_repo: INavRepository, scraper: IScraper,
                 spacy_model: str = "en_core_web_md"):
        self.rules_repo = rules_repo
        self.nlp = _get_spacy_model(spacy_model)
        self.nav_repo = nav_repo
        self.scraper = scraper

    def ingest_sitemap_data(self, url: str, team_id: str):
        nav_items = self.scraper.fetch_and_parse(url)

        for i, item in enumerate(nav_items):

            rag_text = self._format_nav_item(item)

            vector = embed(rag_text, repo=self.nav_repo)

            self.nav_repo.save_nav_chunk(
                team_id=team_id,
                index=i,
                text=rag_text,
                embedding=vector
            )

    def semantic_chunk(
            self,
            text: str,
            max_tokens: int = 180,
            min_tokens: int = 40,
            breakpoint_percentile_threshold: float = 0.95,
            sentence_window: int = 2
    ) -> List[str]:
        text = self._normalize(text)
        sentences = self._split_into_sentences(text)
        if not sentences:
            return []

        sentence_groups = self._create_sentence_windows(sentences, window=sentence_window)
        group_embeddings = [embed(" ".join(group), repo=self.rules_repo) for group in sentence_groups]

        similarities = self._calculate_cosine_similarities(group_embeddings)
        if similarities:
            break_threshold = np.percentile(similarities, breakpoint_percentile_threshold * 100)
            breakpoints = [i + 1 for i, sim in enumerate(similarities) if sim < break_threshold]
        else:
            breakpoints = []

        raw_chunks = self._form_chunks_from_breakpoints(sentences, breakpoints)

        final_chunks = self._refine_chunks_by_token_size(raw_chunks, max_tokens, min_tokens)
        return final_chunks

    def ingest_rules_from_text(self, team_id: str, game_name: str, text: str) -> int:
        chunks = self.semantic_chunk(text)

        try:
            self.rules_repo.delete_rules_for_game(team_id, game_name)

            total = 0
            for i, chunk in enumerate(chunks):
                if not chunk.strip():
                    continue

                vector = embed(chunk, self.rules_repo)
                self.rules_repo.save_rule_chunk(
                    team_id=team_id,
                    game_name=game_name,
                    index=i,
                    text=chunk,
                    embedding=vector,
                )
                total += 1

            self.rules_repo.commit()
            return total

        except Exception:
            self.rules_repo.rollback()
            raise

    def _split_into_sentences(self, text: str) -> List[str]:
        doc = self.nlp(text)
        return [sent.text.strip() for sent in doc.sents if sent.text.strip()]

    def _create_sentence_windows(self, sentences: List[str], window: int = 2) -> List[List[str]]:
        groups = []
        for i in range(len(sentences) - window + 1):
            groups.append(sentences[i:i + window])
        if len(sentences) < window:
            groups = [sentences]
        return groups

    def _calculate_cosine_similarities(self, embeddings: List) -> List[float]:
        similarities = []
        for i in range(len(embeddings) - 1):
            vec_a = np.array(embeddings[i])
            vec_b = np.array(embeddings[i + 1])
            cos_sim = np.dot(vec_a, vec_b) / (norm(vec_a) * norm(vec_b))
            similarities.append(cos_sim)
        return similarities

    def _form_chunks_from_breakpoints(self, sentences: List[str], breakpoints: List[int]) -> List[str]:
        chunks = []
        start = 0
        for bp in breakpoints:
            chunk_sentences = sentences[start:bp]
            if chunk_sentences:
                chunks.append(" ".join(chunk_sentences))
            start = bp
        if start < len(sentences):
            chunks.append(" ".join(sentences[start:]))
        return chunks

    def _refine_chunks_by_token_size(self, chunks: List[str], max_tokens: int, min_tokens: int) -> List[str]:
        refined = []
        for chunk in chunks:
            token_count = self._token_count_text(chunk)
            if token_count <= max_tokens:
                refined.append(chunk)
            else:
                sub_chunks = self._split_large_chunk(chunk, max_tokens)
                refined.extend(sub_chunks)

        merged = self._merge_small_chunks(refined, min_tokens)
        return merged

    def _split_large_chunk(self, chunk: str, max_tokens: int) -> List[str]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=max_tokens,
            chunk_overlap=int(max_tokens * 0.1),
            length_function=self._token_count_text,
            separators=["\n\n", "\n", ". ", "? ", "! ", " ", ""]
        )
        return splitter.split_text(chunk)

    def _normalize(self, text: str) -> str:
        text = text.replace("\r\n", "\n")
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def _token_count_text(self, text: str) -> int:
        doc = self.nlp(text)
        return len([t for t in doc if not t.is_space])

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

    def _format_nav_item(self, item) -> str:
        auth_text = "Login required" if item.requires_auth else "Publicly accessible"

        location_text = item.location
        type_info = "STATIC PAGE"
        extra_desc = ""

        if item.is_template:
            type_info = "OVERVIEW PAGE"

            # We strippen alles vanaf "/:" of "/{"
            if "/:" in location_text:
                location_text = location_text.split("/:")[0]
            elif "/{" in location_text:
                location_text = location_text.split("/{")[0]

            extra_desc = " (This is the overview page for these items)"

        return (
            f"Title: {item.title}\n"
            f"Location: {location_text}\n" 
            f"Type: {type_info}\n"
            f"Description: {item.description}{extra_desc}\n"
            f"Access: {auth_text}\n"
        )
