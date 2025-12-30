
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from PyPDF2 import PdfReader
from requests import Response
from starlette import status

from app.api.model.chat_models import ChatRequest, ChatResponse

from app.api.dependencies import get_chat_service, get_ingestion_service
from app.api.model.sitemap_request import SitemapUrlRequest
from app.application.chat_service import ChatService
from app.application.ingestion_service import IngestionService
import traceback

router = APIRouter(prefix="/api")

@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    chat_service: ChatService = Depends(get_chat_service)
):
    try:
        answer = chat_service.ask(
            question=request.question,
            team_id=request.context.team_id,
            game_name=request.context.game_name,
            page_url=request.context.page_url,
            history=request.history
        )
        return ChatResponse(answer=answer)
    except Exception as e:
        return ChatResponse(error=str(e))

@router.post("/ingest/rules")
async def ingest_rules(
    team_id: str = Form(...),
    game_name: str = Form(...),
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

        total_chunks = ingest_service.ingest_rules_from_text(team_id, game_name, text)

        return {"team_id": team_id,"game_name": game_name, "chunks_stored": total_chunks}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")


@router.post("/ingest/sitemap", status_code=200)
async def ingest_sitemap(request: SitemapUrlRequest,
    ingest_service: IngestionService = Depends(get_ingestion_service)
                         ):
    # --- DEBUG REGEL ---
    print(f"DEBUG: Ik ga deze URL scrapen: '{request.url}'", flush=True)
    # -------------------
    try:
        ingest_service.ingest_sitemap_data(request.url, request.team_id)
        return Response()

    except Exception as e:
        print(f"ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
