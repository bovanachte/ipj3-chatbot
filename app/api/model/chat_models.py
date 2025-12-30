from pydantic import BaseModel
from typing import List

class ChatContext(BaseModel):
    team_id: str
    game_name: str | None = None
    page_url: str | None = None

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    question: str
    player_id: str | None = None
    context: ChatContext
    history: List[ChatMessage] = []

class ChatResponse(BaseModel):
    answer: str | None = None
    error: str | None = None