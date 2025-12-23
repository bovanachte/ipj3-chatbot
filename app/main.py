from fastapi import FastAPI
from app.api.bot_router import router as bot_router
from app.infrastructure.postgres.database import engine, Base
from app.infrastructure.postgres.models import GameRuleModel, NavModel

Base.metadata.create_all(bind=engine)
app = FastAPI()
app.include_router(bot_router)
