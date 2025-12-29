
import logging

from app.application.recommendation_service import RecommendationService
from app.domain.chat_intent import ChatIntent
from app.domain.domain_service.game_detector import GameDetector
from app.infrastructure.utils.llm import generate_llm_answer
from app.domain.interfaces import IRulesRepository, INavRepository

from app.domain.domain_service.intent_detector import IntentDetector
from config.settings import settings


class ChatService:

    def __init__(
            self,
            rules_repo: IRulesRepository,
            detector: GameDetector,
            intent_detector: IntentDetector,
            recommender: RecommendationService,
            nav_repo: INavRepository
    ):
        self.rules_repo = rules_repo
        self.detector = detector
        self.intent_detector = intent_detector
        self.recommender = recommender
        self.nav_repo = nav_repo
        self.logger = logging.getLogger(__name__)
        if not self.logger.hasHandlers():
            logging.basicConfig(
                level=settings.LOG_LEVEL,
                format="%(asctime)s | %(levelname)s | %(message)s"
            )

    def ask(self, question: str, player_id: str | None = None, team_id: str = "0") -> str:

        intent, confidence = self.intent_detector.detect(question)

        if intent == ChatIntent.GAME_RECOMMENDATION and confidence > 0.7 and player_id:
            return self._handle_recommendation(player_id)
        elif intent == ChatIntent.NAVIGATION and confidence > 0.7:
            return self._handle_navigation(question, team_id)

        return self._handle_rules(question)

    def _handle_recommendation(self, player_id: str) -> str:
        recs = self.recommender.recommend(player_id)

        if not recs:
            return "Sorry, I couldn't find any recommendations right now."

        context = "\n".join(f"- {name}" for name in recs)

        prompt = f"""
    You are a game recommendation assistant.

    The following games are recommended:
    {context}

    Explain them clearly and concisely.
    """
        return generate_llm_answer(prompt)

    def _handle_rules(self, question: str) -> str:
        games = self.rules_repo.get_all_games()
        game_name = self.detector.detect_game(question, games)

        if game_name == "no_game_found":
            context = "I can't tell from your question what game you meant, could you specify?"
        else:
            context = self.rules_repo.query_similar_rules(question, game_name)

        cached = self.rules_repo.get_cached_response(
            question=question,
            game_name=game_name,
            context=context,
            model=settings.OLLAMA_MODEL,
        )
        if cached is not None:
            print("RESPONSE CACHE HIT")
            return cached

        prompt = f"""
    You are a board game rules assistant.
    User question: {question}

    Relevant rules:
    {context}

    Answer ONLY using the provided rules.
    """

        answer = generate_llm_answer(prompt)

        self.rules_repo.save_response(
            question=question,
            game_name=game_name,
            context=context,
            model=settings.OLLAMA_MODEL,
            response=answer,
        )

        return answer

    def _handle_navigation(self, question, team_id):
        self.logger.debug(f"Searching navigation for team_id: {team_id}")
        nav_context = self.nav_repo.query_similar_nav(question, team_id)

        if not nav_context:
            self.logger.warning("No navigation context found in database.")
            return "I couldn't find that page on our website."

        self.logger.debug(f"Retrieved Navigation Context:\n{nav_context}")

        prompt = f"""
        Role: Support Bot that answers in English. 
        Task: Answer using the Context, in full sentences.

        Rules:
        1. If Type is 'STATIC PAGE': Provide the URL.
        2. If Type is 'DYNAMIC TEMPLATE': Do NOT provide the URL. Guide to its overview page instead.

        Context:
        {nav_context}

        Question: "{question}"
        """

        return generate_llm_answer(prompt)
