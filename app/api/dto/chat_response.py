from pydantic import BaseModel
class ChatResponse(BaseModel):
    answer: str | None = None
    error: str | None = None