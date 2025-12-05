import psycopg2
from app.infrastructure.utils.embeddings import embed

DB = "postgresql://user:password@localhost:5434/chatbot"

class RulesRepository:

    def query_similar_rules(self, question: str, game_name: str) -> str:
        conn = psycopg2.connect(DB)
        cur = conn.cursor()

        q_embed = embed(question)

        cur.execute("""
            SELECT content
            FROM game_rules
            WHERE game_name = %s
            ORDER BY embedding <=> %s::vector;
        """, (game_name, q_embed))

        chunks = [row[0] for row in cur.fetchall()]

        cur.close()
        conn.close()

        return "\n\n".join(chunks)

    def save_rule_chunk(self, game_name: str, index: int, text: str, embedding):
        conn = psycopg2.connect(DB)
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO game_rules (game_name, chunk_index, content, embedding)
            VALUES (%s, %s, %s, %s)
        """, (game_name, index, text, embedding))

        conn.commit()
        cur.close()
        conn.close()

    def get_all_games(self) -> list[str]:
        conn = psycopg2.connect(DB)
        cur = conn.cursor()

        cur.execute("""
                    SELECT game_name
                    FROM game_rules
                    """)

        rows = cur.fetchall()
        game_names = [r[0] for r in rows]

        cur.close()
        conn.close()

        return game_names


