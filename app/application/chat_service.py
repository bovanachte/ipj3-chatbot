from app.application.recommendation_service import RecommendationService
from app.domain.chat_intent import ChatIntent
from app.domain.repositories import IRulesRepository
from app.domain.domain_service.game_detector import GameDetector
from app.infrastructure.utils.llm import generate_llm_answer
from app.domain.domain_service.intent_detector import IntentDetector


class ChatService:

    def __init__(
            self,
            repo: IRulesRepository,
            detector: GameDetector,
            intent_detector: IntentDetector,
            recommender: RecommendationService,
    ):
        self.repo = repo
        self.detector = detector
        self.intent_detector = intent_detector
        self.recommender = recommender

    def ask(self, question: str, player_id: str | None = None) -> str:

        intent, confidence = self.intent_detector.detect(question)

        if intent == ChatIntent.GAME_RECOMMENDATION and confidence > 0.7 and player_id:
            return self._handle_recommendation(player_id)

        return self._handle_rules(question)

    def _handle_recommendation(self, player_id: str) -> str:
        recs = self.recommender.recommend(player_id)
        if not recs:
            return "Sorry, I couldn't find any recommendations for you at the moment."

        context = "\n".join(f"- {r['game_name']}" for r in recs)
        prompt = f"""
    You are a game recommendation assistant.

    The following recommendations were generated for the user:
    {context}

    Explain them clearly and concisely to the user.
    """
        return generate_llm_answer(prompt)

    def _handle_rules(self, question: str) -> str:
        games = self.repo.get_all_games()
        game_name = self.detector.detect_game(question, games)

        if game_name == "no_game_found":
            context = "I can't tell from your question what game you meant, could you specify?"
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
