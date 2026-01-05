# import sys
# import types
# import io
# import uuid
#
# import pytest
# from fastapi import FastAPI
# from fastapi.testclient import TestClient
# from unittest.mock import Mock
#
# # ============================================================
# # spacy hard mocken zodat app.application.ingestion_service kan importeren
# # ============================================================
#
# spacy_mock = types.ModuleType("spacy")
#
#
# def fake_load(name, disable=None):
#     return None
#
#
# spacy_mock.load = fake_load
#
# language_mod = types.ModuleType("spacy.language")
#
#
# class Language:
#     def __init__(self, *args, **kwargs):
#         pass
#
#
# language_mod.Language = Language
#
# pipeline_mod = types.ModuleType("spacy.pipeline")
# tokens_mod = types.ModuleType("spacy.tokens")
# schemas_mod = types.ModuleType("spacy.schemas")
#
# sys.modules["spacy"] = spacy_mock
# sys.modules["spacy.language"] = language_mod
# sys.modules["spacy.pipeline"] = pipeline_mod
# sys.modules["spacy.tokens"] = tokens_mod
# sys.modules["spacy.schemas"] = schemas_mod
#
# # ============================================================
# # Nu pas app imports
# # ============================================================
#
# from app.api.bot_router import router as bot_router
# from app.api.dependencies import get_chat_service, get_ingestion_service
# from app.application.chat_service import ChatService
# from app.application.ingestion_service import IngestionService
#
#
# # ---------- Globale fixtures ----------
#
# @pytest.fixture
# def chat_mock():
#     """Levert een ChatService mock, aanpasbaar per test."""
#     return Mock(spec=ChatService)
#
#
# @pytest.fixture
# def ingestion_mock():
#     """Levert een IngestionService mock, aanpasbaar per test."""
#     return Mock(spec=IngestionService)
#
#
# @pytest.fixture
# def client(chat_mock, ingestion_mock) -> TestClient:
#     """
#     Maakt per test een lichte FastAPI-app met alleen de bot_router.
#     """
#     app = FastAPI()
#     app.include_router(bot_router)
#
#     def override_chat():
#         return chat_mock
#
#     def override_ingestion():
#         return ingestion_mock
#
#     app.dependency_overrides[get_chat_service] = override_chat
#     app.dependency_overrides[get_ingestion_service] = override_ingestion
#
#     return TestClient(app)
#
#
# # ============================================================
# # /api/chat tests
# # ============================================================
#
# @pytest.mark.integration
# def test_chat_happy_path(client: TestClient, chat_mock: ChatService):
#     """
#     Happy: geldige ChatRequest -> 200 + antwoord.
#     """
#     chat_mock.ask.return_value = "This is a mocked chat answer."
#
#     payload = {
#         "question": "How do I win Catan?",
#         "playerId": str(uuid.uuid4()),
#         "context": {
#             "teamId": "team-123",
#             "gameName": "Catan",
#             "pageUrl": "https://example.com/catan/rules",
#         },
#         "history": [],
#     }
#
#     response = client.post("/api/chat", json=payload)
#
#     assert response.status_code == 200
#     data = response.json()
#     assert data["answer"] == "This is a mocked chat answer."
#
#
# @pytest.mark.integration
# def test_chat_missing_required_fields_returns_422(client: TestClient):
#     """
#     Sad: ontbrekende verplichte velden in ChatRequest -> 422.
#     """
#     payload = {
#         "question": "How do I win?",
#         # ontbreekt: playerId, context
#     }
#
#     response = client.post("/api/chat", json=payload)
#
#     assert response.status_code == 422
#
#
# @pytest.mark.integration
# def test_chat_backend_failure_returns_error_field(
#     client: TestClient, chat_mock: ChatService
# ):
#     """
#     Sad: ChatService.ask gooit exception -> ChatResponse(error=...) met status 200.
#     """
#     chat_mock.ask.side_effect = RuntimeError("LLM backend down")
#
#     payload = {
#         "question": "Any rules?",
#         "playerId": str(uuid.uuid4()),
#         "context": {
#             "teamId": "team-123",
#             "gameName": "Catan",
#             "pageUrl": None,
#         },
#         "history": [],
#     }
#
#     response = client.post("/api/chat", json=payload)
#
#     assert response.status_code == 200
#     data = response.json()
#     assert "error" in data
#     assert data["error"] != ""
#
#
# @pytest.mark.integration
# def test_chat_empty_history_and_minimal_context(
#     client: TestClient, chat_mock: ChatService
# ):
#     """
#     Edge: lege history, minimale context maar verder geldig.
#     """
#     chat_mock.ask.return_value = "Edge-case answer."
#
#     payload = {
#         "question": "What are the setup rules?",
#         "playerId": str(uuid.uuid4()),
#         "context": {
#             "teamId": "team-123",
#             "gameName": "Catan",
#             "pageUrl": None,
#         },
#         "history": [],
#     }
#
#     resp = client.post("/api/chat", json=payload)
#
#     assert resp.status_code == 200
#     data = resp.json()
#     assert data["answer"] == "Edge-case answer."
#
#
# @pytest.mark.integration
# def test_chat_very_long_question(client: TestClient, chat_mock: ChatService):
#     """
#     Edge: extreem lange vraagstring.
#     """
#     chat_mock.ask.return_value = "Edge-case answer."
#
#     long_question = "rule?" * 1000
#     payload = {
#         "question": long_question,
#         "playerId": str(uuid.uuid4()),
#         "context": {
#             "teamId": "team-123",
#             "gameName": "Catan",
#             "pageUrl": "https://example.com",
#         },
#         "history": [],
#     }
#
#     resp = client.post("/api/chat", json=payload)
#
#     assert resp.status_code in (200, 413)
#
#
# @pytest.mark.integration
# def test_chat_missing_game_name_in_context(
#     client: TestClient, chat_mock: ChatService
# ):
#     """
#     Edge: context zonder gameName -> game detection pad.
#     """
#     chat_mock.ask.return_value = "Edge-case answer."
#
#     payload = {
#         "question": "How do I win?",
#         "playerId": str(uuid.uuid4()),
#         "context": {
#             "teamId": "team-123",
#             "gameName": None,
#             "pageUrl": None,
#         },
#         "history": [],
#     }
#
#     resp = client.post("/api/chat", json=payload)
#
#     assert resp.status_code == 200
#
#
# # ============================================================
# # /api/ingest-rules tests
# # ============================================================
#
# @pytest.mark.integration
# def test_ingest_rules_happy_path_txt(
#     client: TestClient, ingestion_mock: IngestionService
# ):
#     """
#     Happy: geldige .txt upload -> 200 + json met chunks.
#     """
#     ingestion_mock.ingest_rules_from_text.return_value = 3
#
#     content = b"Some example rules for a board game."
#     files = {
#         "file": ("rules.txt", io.BytesIO(content), "text/plain"),
#     }
#     data = {
#         "teamId": "team-123",
#         "gameName": "Catan",
#     }
#
#     response = client.post("/api/ingest/rules", data=data, files=files)
#
#     assert response.status_code == 200
#     body = response.json()
#     assert body["teamId"] == "team-123"
#     assert body["gameName"] == "Catan"
#     assert body["chunksStored"] == 3
#
#
# @pytest.mark.integration
# def test_ingest_rules_unsupported_file_type_returns_400(client: TestClient):
#     """
#     Sad: upload van niet-ondersteund bestandstype (.docx) -> 400.
#     """
#     content = b"dummy binary"
#     files = {
#         "file": (
#             "rules.docx",
#             io.BytesIO(content),
#             "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
#         ),
#     }
#     data = {
#         "teamId": "team-123",
#         "gameName": "Catan",
#     }
#
#     response = client.post("/api/ingest/rules", data=data, files=files)
#
#     assert response.status_code == 400
#     body = response.json()
#     assert "Unsupported file type" in body["detail"]
#
#
# @pytest.mark.integration
# def test_ingest_rules_empty_file_returns_400(client: TestClient):
#     """
#     Sad: lege .txt upload -> 400 'Uploaded file is empty'.
#     """
#     content = b""
#     files = {
#         "file": ("rules.txt", io.BytesIO(content), "text/plain"),
#     }
#     data = {
#         "teamId": "team-123",
#         "gameName": "Catan",
#     }
#
#     response = client.post("/api/ingest/rules", data=data, files=files)
#
#     assert response.status_code == 400
#     body = response.json()
#     assert "Uploaded file is empty" in body["detail"]
#
#
# @pytest.mark.integration
# def test_ingest_rules_backend_failure_returns_500(
#     client: TestClient, ingestion_mock: IngestionService
# ):
#     """
#     Sad: IngestionService.ingest_rules_from_text gooit exception -> 500.
#     """
#     ingestion_mock.ingest_rules_from_text.side_effect = RuntimeError("Indexing failed")
#
#     content = b"Some rules content"
#     files = {
#         "file": ("rules.txt", io.BytesIO(content), "text/plain"),
#     }
#     data = {
#         "teamId": "team-123",
#         "gameName": "Catan",
#     }
#
#     response = client.post("/api/ingest/rules", data=data, files=files)
#
#     assert response.status_code == 500
#     body = response.json()
#     assert "Ingestion failed" in body["detail"]
#
#
# @pytest.mark.integration
# def test_ingest_rules_maximal_reasonable_txt_size(
#     client: TestClient, ingestion_mock: IngestionService
# ):
#     """
#     Edge: grote maar nog 'redelijke' .txt file (~80KB).
#     """
#     ingestion_mock.ingest_rules_from_text.return_value = 1
#
#     content = b"rule line\n" * 8000
#     files = {
#         "file": ("rules.txt", io.BytesIO(content), "text/plain"),
#     }
#     data = {
#         "teamId": "team-123",
#         "gameName": "Catan",
#     }
#
#     resp = client.post("/api/ingest/rules", data=data, files=files)
#
#     assert resp.status_code == 200
#     body = resp.json()
#     assert body["chunksStored"] == 1
#
#
# @pytest.mark.integration
# def test_ingest_rules_pdf_with_few_pages(
#     client: TestClient, ingestion_mock: IngestionService
# ):
#     """
#     Edge: kleine PDF; router probeert PdfReader, kan 200 of 500 geven.
#     """
#     ingestion_mock.ingest_rules_from_text.return_value = 1
#
#     content = b"%PDF-1.4\n%fake content"
#     files = {
#         "file": ("rules.pdf", io.BytesIO(content), "application/pdf"),
#     }
#     data = {
#         "teamId": "team-123",
#         "gameName": "Catan",
#     }
#
#     resp = client.post("/api/ingest/rules", data=data, files=files)
#
#     assert resp.status_code in (200, 500)
#
#
# @pytest.mark.integration
# def test_ingest_rules_minimal_non_empty_txt(
#     client: TestClient, ingestion_mock: IngestionService
# ):
#     """
#     Edge: file met alleen whitespace + 1 karakter.
#     """
#     ingestion_mock.ingest_rules_from_text.return_value = 1
#
#     content = b"  x "
#     files = {
#         "file": ("rules.txt", io.BytesIO(content), "text/plain"),
#     }
#     data = {
#         "teamId": "team-123",
#         "gameName": "Catan",
#     }
#
#     resp = client.post("/api/ingest/rules", data=data, files=files)
#
#     assert resp.status_code in (200, 500)
#
#
# # ============================================================
# # /api/ingest-sitemap tests
# # ============================================================
#
# @pytest.mark.integration
# def test_ingest_sitemap_happy_path(
#     client: TestClient, ingestion_mock: IngestionService
# ):
#     """
#     Happy: geldige sitemap URL -> 200.
#     """
#     ingestion_mock.ingest_sitemap_data.return_value = None
#
#     payload = {
#         "sitemapUrl": "https://example.com/sitemap.xml",
#         "teamId": "team-123",
#     }
#
#     response = client.post("/api/ingest/sitemap", json=payload)
#
#     assert response.status_code == 200
#
#
# @pytest.mark.integration
# def test_ingest_sitemap_backend_failure_returns_500(
#     client: TestClient, ingestion_mock: IngestionService
# ):
#     """
#     Sad: IngestionService.ingest_sitemap_data gooit exception -> 500.
#     """
#     ingestion_mock.ingest_sitemap_data.side_effect = RuntimeError("Scraper failed")
#
#     payload = {
#         "sitemapUrl": "https://example.com/sitemap.xml",
#         "teamId": "team-123",
#     }
#
#     response = client.post("/api/ingest/sitemap", json=payload)
#
#     assert response.status_code == 500
#     body = response.json()
#     assert "Scraper failed" in body["detail"]
#
#
# @pytest.mark.integration
# def test_ingest_sitemap_invalid_url_format(
#     client: TestClient, ingestion_mock: IngestionService
# ):
#     """
#     Edge: sitemapUrl geen geldige URL string.
#     """
#     ingestion_mock.ingest_sitemap_data.return_value = None
#
#     payload = {
#         "sitemapUrl": "not-a-url",
#         "teamId": "team-123",
#     }
#
#     resp = client.post("/api/ingest/sitemap", json=payload)
#
#     assert resp.status_code in (200, 422, 500)
#
#
# @pytest.mark.integration
# def test_ingest_sitemap_empty_url_string(
#     client: TestClient, ingestion_mock: IngestionService
# ):
#     """
#     Edge: lege sitemapUrl string.
#     """
#     ingestion_mock.ingest_sitemap_data.return_value = None
#
#     payload = {
#         "sitemapUrl": "",
#         "teamId": "team-123",
#     }
#
#     resp = client.post("/api/ingest/sitemap", json=payload)
#
#     assert resp.status_code in (422, 500)
