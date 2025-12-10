from sqlalchemy import select, distinct
from sqlalchemy.orm import Session

from app.domain.repositories import IRulesRepository
from app.infrastructure.postgres.models import GameRuleModel
from app.infrastructure.utils.embeddings import embed

class RulesRepository(IRulesRepository):

    def __init__(self, db: Session):
        self.db = db

    def query_similar_rules(self, question: str, game_name: str, top_k: int = 5) -> str:
        q_embed = embed(question)

        stmt = (
            select(GameRuleModel.content)
            .where(GameRuleModel.game_name == game_name)
            .order_by(GameRuleModel.embedding.op("<=>")(q_embed))
            .limit(top_k)
        )

        results = self.db.execute(stmt).scalars().all()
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


