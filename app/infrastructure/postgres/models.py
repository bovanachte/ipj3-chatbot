from sqlalchemy import Column, Integer, String, Text, Index, TIMESTAMP, func
from pgvector.sqlalchemy import Vector
from app.infrastructure.postgres.database import Base

class GameRuleModel(Base):
    __tablename__ = "game_rules"

    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, index=True, nullable=False)
    game_name = Column(String, index=True, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(1024), nullable=False)

    __table_args__ = (
        Index("ix_game_rules_game_chunk", "team_id", "game_name", "chunk_index", unique=False),
    )

class NavModel(Base):
    __tablename__ = "site_navigation"

    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(String, index=True, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(1024), nullable=False) # Deze dimensie (1024) matcht met ons gekozen embedding model (mxbai-embed-large)

class EmbeddingCacheModel(Base):
    __tablename__ = "embedding_cache"

    query_hash = Column(String, primary_key=True)
    query_text = Column(Text, nullable=False)
    embedding = Column(Vector(1024), nullable=False)
    model = Column(String, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())


class ResponseCacheModel(Base):
    __tablename__ = "response_cache"

    cache_key = Column(String, primary_key=True)
    team_id = Column(Integer, index=True, nullable=False)
    question = Column(Text, nullable=False)
    game_name = Column(String, nullable=True)
    context_hash = Column(String, nullable=False)
    response = Column(Text, nullable=False)
    model = Column(String, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())