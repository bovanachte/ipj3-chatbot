import os
from urllib.parse import quote_plus
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

#ToDo deze klasse aanpassen gelijk AI_Speler
load_dotenv()

user = os.getenv("POSTGRES_USER", "user")
password = os.getenv("POSTGRES_PASSWORD", "password")
db_name = os.getenv("POSTGRES_DB", "postgres")
port = os.getenv("POSTGRES_PORT", "5432")

host = os.getenv("POSTGRES_HOST", "localhost")

encoded_password = quote_plus(password)
DATABASE_URL = f"postgresql://{user}:{encoded_password}@{host}:{port}/{db_name}"


engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()