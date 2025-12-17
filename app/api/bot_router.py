
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from PyPDF2 import PdfReader
from starlette import status

from app.api.model.chat_request import ChatRequest
from app.api.model.chat_response import ChatResponse

from app.api.dependencies import get_chat_service, get_ingestion_service
from app.api.model.sitemap_request import SitemapUrlRequest
from app.application.chat_service import ChatService
from app.application.ingestion_service import IngestionService

router = APIRouter(prefix="/api")

@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    chat_service: ChatService = Depends(get_chat_service)
):
    try:
        answer = chat_service.ask(request.question)
        return ChatResponse(answer=answer)
    except Exception as e:
        return ChatResponse(error=str(e))

@router.post("/ingest/rules")
async def ingest_rules(
    game_name: str = Form(...),
    team_id: str = Form("0"),
    file: UploadFile = File(...),
    ingest_service: IngestionService = Depends(get_ingestion_service),

):
    try:
        if file.filename.endswith(".txt"):
            content_bytes = await file.read()
            text = content_bytes.decode("utf-8").strip()
        elif file.filename.endswith(".pdf"):
            reader = PdfReader(file.file)
            text = "\n".join(page.extract_text() for page in reader.pages if page.extract_text())
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type. Only .txt and .pdf are allowed.")

        if not text:
            raise HTTPException(status_code=400, detail="Uploaded file is empty")

        total_chunks = ingest_service.ingest_rules_from_text(game_name, text, team_id)

        return {"game_name": game_name, "chunks_stored": total_chunks}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")


@router.post("/ingest/sitemap", status_code=status.HTTP_200_OK)
async def ingest_sitemap(request: SitemapUrlRequest,
    ingest_service: IngestionService = Depends(get_ingestion_service)
                         ):
    try:
        count = ingest_service.ingest_sitemap_data(request.url, request.is_url, request.team_id)
        return {
            "status": "success",
            "message": f"Successfully ingested {count} navigation items into 'PLATFORM_HELPDESK'"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))





