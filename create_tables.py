from sqlalchemy import text

from app.infrastructure.postgres.database import engine, Base
from app.infrastructure.postgres import models  # registreert GameRuleModel


def main() -> None:
    # Zorg dat pgvector bestaat in deze database
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))

    # Maak tabellen aan
    Base.metadata.create_all(bind=engine)
    print("Extensions + tables created (if they did not exist).")


if __name__ == "__main__":
    main()