
import os
from urllib.parse import quote_plus
from dotenv import load_dotenv


class Settings:
    load_dotenv()
    LOG_LEVEL = os.getenv("LOG_LEVEL", "DEBUG")

    # Database
    POSTGRES_USER = os.getenv("POSTGRES_USER", "user")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "password")
    POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
    POSTGRES_DB = os.getenv("POSTGRES_DB", "postgres")
    DATABASE_URL = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

    # Microservices
    RECOMMENDATION_API_URL = os.getenv("RECOMMENDATION_API_URL", "http://localhost:8002")

    ROOT_PATH = os.getenv("ROOT_PATH", "")

    # Ollama
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "mxbai-embed-large")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma3:1b")

    NEEDED_CONFIDENCE = 0.5


settings = Settings()