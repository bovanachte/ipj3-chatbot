from pydantic import BaseModel

class ChatRequest(BaseModel):
    team_id: int
    question: str
    player_id: str | None = None