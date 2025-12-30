
import os

from app.application.recommendation_service import RecommendationService
from app.domain.chat_intent import ChatIntent
from app.domain.domain_service.game_detector import GameDetector
from app.infrastructure.utils.llm import generate_llm_answer
from app.domain.interfaces import IRulesRepository

from app.domain.domain_service.intent_detector import IntentDetector
from config.settings import settings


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

    def ask(self, question: str, team_id: int, player_id: str | None = None) -> str:

        intent, confidence = self.intent_detector.detect(question)

        if intent == ChatIntent.GAME_RECOMMENDATION and confidence > 0.7 and player_id:
            return self._handle_recommendation(player_id)

        return self._handle_rules(question, team_id)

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

    def _handle_rules(self, question: str, team_id: int) -> str:
        games = self.repo.get_games_for_team(team_id)
        if not games:
            return "No games have been uploaded for your team yet"
        game_name = self.detector.detect_game(question, games)

        if game_name == "no_game_found":
            return "I can't tell from your question what game you meant, could you specify?"
        else:
            context = self.repo.query_similar_rules(team_id, question, game_name)

        cached = self.repo.get_cached_response(
            team_id=team_id,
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

        self.repo.save_response(
            team_id=team_id,
            question=question,
            game_name=game_name,
            context=context,
            model=settings.OLLAMA_MODEL,
            response=answer,
        )

        return answer
