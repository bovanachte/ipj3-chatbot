from pydantic import BaseModel

class ChatRequest(BaseModel):
    question: str
    player_id: str | None = None