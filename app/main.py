from fastapi import FastAPI
from app.api.bot_router import router as bot_router

app = FastAPI()
app.include_router(bot_router)
