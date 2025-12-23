from sqlalchemy import select, distinct
from sqlalchemy.orm import Session

from app.infrastructure.postgres.models import GameRuleModel, NavModel
from app.infrastructure.utils.embeddings import embed
from app.domain.interfaces import IRulesRepository, INavRepository


class RulesRepository(IRulesRepository):

    def __init__(self, db: Session):
        self.db = db

    def query_similar_rules(self, question: str, game_name: str, top_k: int = 3) -> str:
        q_embed = embed(question)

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

    def save_rule_chunk(self, game_name: str, index: int, text: str, embedding, team_id:str):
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



class NavRepository(INavRepository):

    def __init__(self, db: Session):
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
            select(NavModel.content).where(NavModel.team_id == team_id)     # Filteren op team_id!!
            .order_by(NavModel.embedding.op("<=>")(q_embed))    # Sorteer op Cosine Distance (<=> operator van pgvector)
            .limit(top_k)
        )

        results = self.db.execute(stmt).scalars().all()

        return "\n\n".join(results)