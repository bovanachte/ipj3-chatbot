from fastapi import APIRouter
from app.domain.models import ChatRequest, ChatResponse
from app.services.chat_service import ChatService
from app.services.ingestion_service import IngestionService

router = APIRouter(prefix="/bot")
chat_service = ChatService()
ingest_service = IngestionService()

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        answer = chat_service.ask(request.question)
        return ChatResponse(answer=answer)
    except Exception as e:
        return ChatResponse(error=str(e))


@router.post("/ingest/{game_name}")
async def ingest_rules(game_name: str):
    path = f"./rules/{game_name}.txt"
    total = ingest_service.ingest_rules(game_name, path)
    return {"chunks_stored": total}
