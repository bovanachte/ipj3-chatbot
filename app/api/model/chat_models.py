from pydantic import BaseModel, Field, ConfigDict, HttpUrl
from typing import List

class ChatContext(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    team_id: str = Field(alias="teamId", min_length=1)
    game_name: str | None = Field(default=None, alias="gameName")
    page_url: HttpUrl | None = Field(default=None, alias="pageUrl")

class ChatMessage(BaseModel):
    role: str
    content: str = Field(min_length=1)

class ChatRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    question: str = Field(min_length=1)
    player_id: str | None = Field(default=None, alias="playerId")
    context: ChatContext
    history: List[ChatMessage] = Field(default_factory=list)

class ChatResponse(BaseModel):
    answer: str | None = None
    error: str | None = None

