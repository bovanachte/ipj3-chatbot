from sqlalchemy import select, distinct, delete
from sqlalchemy.orm import Session

from app.infrastructure.postgres.models import GameRuleModel, EmbeddingCacheModel, ResponseCacheModel, NavModel
from app.infrastructure.utils.cache_utils import sha256, normalize, _build_cache_key
from app.infrastructure.utils.embeddings import embed
from app.domain.interfaces import IRulesRepository, INavRepository

class BaseRepository:
    def __init__(self, db: Session):
        self.db = db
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
            team_id: str,
            question: str,
            game_name: str | None,
            context: str,
            model: str,
    ) -> str | None:
        cache_key = _build_cache_key(
            team_id=team_id,
            question=question,
            game_name=game_name,
            context=context,
            model=model,
        )

        cached = (
            self.db.query(ResponseCacheModel)
            .filter(
                ResponseCacheModel.cache_key == cache_key,
                ResponseCacheModel.team_id == team_id,
            )
            .first()
        )

        return cached.response if cached else None

    def save_response(
            self,
            team_id: str,
            question: str,
            game_name: str | None,
            context: str,
            model: str,
            response: str,
    ) -> None:
        cache_key = _build_cache_key(
            team_id=team_id,
            question=question,
            game_name=game_name,
            context=context,
            model=model,
        )

        self.db.add(
            ResponseCacheModel(
                cache_key=cache_key,
                team_id=team_id,
                question=question,
                game_name=game_name,
                context_hash=sha256(context),
                response=response,
                model=model,
            )
        )
        self.db.commit()


class RulesRepository(BaseRepository, IRulesRepository):

    def __init__(self, db: Session):
        super().__init__(db)
        self.db = db

    def query_similar_rules(self, team_id: str, question: str, game_name: str, top_k: int = 3) -> str:
        q_embed = embed(question, self)

        stmt = (
            select(GameRuleModel.content)
            .where(
                GameRuleModel.team_id == team_id,
                GameRuleModel.game_name == game_name,
            )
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

    def save_rule_chunk(self, team_id: str, game_name: str, index: int, text: str, embedding):
        obj = GameRuleModel(
            team_id=team_id,
            game_name=game_name,
            chunk_index=index,
            content=text,
            embedding=embedding
        )
        self.db.add(obj)
        self.db.commit()

    def delete_rules_for_game(self, team_id: str, game_name: str):
        stmt = (
            delete(GameRuleModel)
            .where(
                GameRuleModel.team_id == team_id,
                GameRuleModel.game_name == game_name,
            )
        )
        self.db.execute(stmt)

    def get_games_for_team(self, team_id: str) -> list[str]:
        stmt = (
            select(distinct(GameRuleModel.game_name))
            .where(GameRuleModel.team_id == team_id)
        )
        return self.db.execute(stmt).scalars().all()

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()

class NavRepository(BaseRepository, INavRepository):

    def __init__(self, db: Session):
        super().__init__(db)
        self.db = db

    def save_nav_chunk(self, team_id: str, index: int, text: str, embedding: list):

        obj = NavModel(
            team_id=team_id,
            chunk_index=index,
            content=text,
            embedding=embedding
        )
        self.db.add(obj)
        self.db.commit()

    def query_similar_nav(self, question: str, team_id: str, top_k: int = 3) -> str:
        q_embed = embed(question)

        stmt = (
            select(NavModel.content).where(NavModel.team_id == team_id)
            .order_by(NavModel.embedding.op("<=>")(q_embed))
            .limit(top_k)
        )

        results = self.db.execute(stmt).scalars().all()

        return "\n\n".join(results)