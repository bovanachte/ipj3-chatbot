from app.domain.repositories import IRulesRepository
from app.domain.domain_service.game_detector import GameDetector
from app.infrastructure.utils.llm import generate_llm_answer

class ChatService:

    def __init__(self, rules_repo: IRulesRepository):
        self.repo = rules_repo
        self.detector = GameDetector()

    def ask(self, question: str) -> str:
        game_name = self.detector.detect_game(question)

        if game_name == "no_game_found":
            context = "There was no Specific game asked, ask the user to specify what game they meant"
        else:
            context = self.repo.query_similar_rules(question, game_name)

        prompt = f"""
        You are a board game rules assistant.
        User question: {question}

        Relevant rules:
        {context}

        Answer ONLY using the provided rules.
        """

        return generate_llm_answer(prompt)
