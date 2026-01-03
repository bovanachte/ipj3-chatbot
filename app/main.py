from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import text
from app.api.bot_router import router as bot_router
from app.infrastructure.postgres.database import engine, Base
from app.infrastructure.postgres.models import GameRuleModel, NavModel
from config.settings import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))

    Base.metadata.create_all(bind=engine)

    yield



app = FastAPI(lifespan=lifespan, root_path=settings.ROOT_PATH)
app.include_router(bot_router)