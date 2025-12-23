
from app.domain.domain_service.game_detector import GameDetector
from app.infrastructure.utils.llm import generate_llm_answer
from app.domain.interfaces import IRulesRepository


class ChatService:

    def __init__(self, repo: IRulesRepository, detector: GameDetector):
        self.repo = repo
        self.detector = detector

    def ask(self, question: str) -> str:
        games = self.repo.get_all_games()
        game_name = self.detector.detect_game(question, games)

        if game_name == "no_game_found":
            context = "There was no Specific game asked, only reply with this 'I can't tell from your question what game you meant, could you specify?'"
        else:
            context = self.repo.query_similar_rules(question, game_name)

        prompt = f"""
        You are a board game rules assistant.
        User question: {question}

        Relevant rules:
        {context}

        Answer ONLY using the provided rules.
        """

        print(prompt)

        return generate_llm_answer(prompt)
