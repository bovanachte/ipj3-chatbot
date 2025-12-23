from sqlalchemy import select, distinct
from sqlalchemy.orm import Session

from app.domain.repositories import IRulesRepository
from app.infrastructure.postgres.models import GameRuleModel, EmbeddingCacheModel, ResponseCacheModel
from app.infrastructure.utils.cache_utils import sha256, normalize
from app.infrastructure.utils.embeddings import embed

class RulesRepository(IRulesRepository):

    def __init__(self, db: Session):
        self.db = db

    def query_similar_rules(self, question: str, game_name: str, top_k: int = 3) -> str:
        q_embed = embed(question, self)

        stmt = (
            select(GameRuleModel.content)
            .where(GameRuleModel.game_name == game_name)
            .order_by(GameRuleModel.embedding.op("<=>")(q_embed))
            .limit(top_k)
        )

        results = self.db.execute(stmt).scalars().all()

        print(f"DEBUG: Retrieved {len(results)} chunks for '{question}'")
        for i, content in enumerate(results):
            print(f"Chunk {i}:")
            print(f"Preview: {content[:100]}...")
            print("-" * 50)

        return "\n\n".join(results)

    def save_rule_chunk(self, game_name: str, index: int, text: str, embedding):
        obj = GameRuleModel(
            game_name=game_name,
            chunk_index=index,
            content=text,
            embedding=embedding
        )
        self.db.add(obj)
        self.db.commit()

    def get_all_games(self) -> list[str]:
        stmt = select(distinct(GameRuleModel.game_name))
        results = self.db.execute(stmt).scalars().all()
        return results

    def get_cached_embedding(self, query_hash: str):
        cached = (
            self.db.query(EmbeddingCacheModel)
            .filter(EmbeddingCacheModel.query_hash == query_hash)
            .first()
        )
        return cached.embedding if cached else None

    def save_embedding(
            self,
            query_hash: str,
            query_text: str,
            embedding,
            model: str,
    ) -> None:
        self.db.add(
            EmbeddingCacheModel(
                query_hash=query_hash,
                query_text=query_text,
                embedding=embedding,
                model=model,
            )
        )
        self.db.commit()

    def get_cached_response(
            self,
            question: str,
            game_name: str | None,
            context: str,
            model: str,
    ) -> str | None:
        cache_key = sha256(
            normalize(question)
            + (game_name or "")
            + sha256(context)
            + model
        )

        cached = (
            self.db.query(ResponseCacheModel)
            .filter(ResponseCacheModel.cache_key == cache_key)
            .first()
        )

        return cached.response if cached else None

    def save_response(
            self,
            question: str,
            game_name: str | None,
            context: str,
            model: str,
            response: str,
    ) -> None:
        cache_key = sha256(
            normalize(question)
            + (game_name or "")
            + sha256(context)
            + model
        )

        self.db.add(
            ResponseCacheModel(
                cache_key=cache_key,
                question=question,
                game_name=game_name,
                context_hash=sha256(context),
                response=response,
                model=model,
            )
        )
        self.db.commit()