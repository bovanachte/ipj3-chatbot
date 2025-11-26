from app.repositories.rules_repository import RulesRepository
from app.utils.llm import generate_llm_answer

class ChatService:

    def __init__(self):
        self.repo = RulesRepository()

    def ask(self, question: str) -> str:
        context = self.repo.query_similar_rules(question)

        prompt = f"""
        You are a board game rules assistant.
        User question: {question}

        Relevant rules:
        {context}

        Answer ONLY using the provided rules.
        """

        return generate_llm_answer(prompt)
