import logging
import os
from typing import List, Optional
from typing import List

from app.api.model.chat_models import ChatMessage
from app.application.recommendation_service import RecommendationService
from app.domain.models import ChatIntent
from app.domain.domain_service.game_detector import GameDetector
from app.infrastructure.utils.llm import generate_llm_answer
from app.domain.interfaces import IRulesRepository, INavRepository, IIntentDetector
from config.settings import settings


class ChatService:

    def __init__(
            self,
            rules_repo: IRulesRepository,
            detector: GameDetector,
            intent_detector: IIntentDetector,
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

    def ask(
            self,
            question: str,
            team_id: str,
            game_name: str | None = None,
            page_url: str | None = None,
            history: Optional[List[ChatMessage]] = None,
            player_id: str | None = None,
    ) -> str:

        result = self.intent_detector.detect(question)
        if history is None:
            history = []

        result = self.intent_detector.detect(question)

        if result.intent == ChatIntent.NAVIGATION and result.confidence > settings.NEEDED_CONFIDENCE:
            return self._handle_navigation(question, team_id)

        elif result.intent == ChatIntent.GAME_RECOMMENDATION and result.confidence > settings.NEEDED_CONFIDENCE and player_id:
            return self._handle_recommendation(player_id)

        return self._handle_rules(
            question=question,
            team_id=team_id,
            game_name=game_name,
            page_url=page_url,
            history=history
        )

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

    def _handle_rules(
            self,
            question: str,
            team_id: str,
            game_name: str | None = None,
            page_url: str | None = None,
            history: List[ChatMessage] | None = None
    ) -> str:
        if not game_name:
            games = self.rules_repo.get_games_for_team(team_id)
            if not games:
                return "No games have been uploaded for your team yet."
            game_name = self.detector.detect_game(question, games)
            if game_name == "no_game_found":
                return "I can't tell from your question what game you meant, could you specify?"


        context = self.rules_repo.query_similar_rules(team_id, question, game_name)

        if not context.strip():
            return f"I couldn't find any rules for **{game_name}** relevant to your question."

        cached = self.rules_repo.get_cached_response(
            team_id=team_id,
            question=question,
            game_name=game_name,
            context=context,
            model=settings.OLLAMA_MODEL,
        )
        if cached is not None:
            print("RESPONSE CACHE HIT")
            return cached

        history = "\n".join(
            f"{msg.role}: {msg.content}" for msg in history
        )

        prompt = f"""
        You are a friendly and concise board game rules assistant.

        Your task:
        - Answer the user's question in a natural, conversational way.
        - Use the provided rules as your **source of truth**.
        - Do NOT invent rules or mechanics that are not in the rules below.
        - If the rules do not contain enough information, say so clearly.

        Style guidelines:
        - Keep answers short and clear (chat-friendly).
        - Use simple sentences.
        - You may rephrase or summarize rules to sound natural.
        - Do not mention "the rules say" or "according to the rules".

        Context:
        - Page URL: {page_url or "unknown"}

        Chat history (for context only):
        {history}

        User question:
        {question}

        Relevant rules:
        {context}
        """

        answer = generate_llm_answer(prompt)

        self.rules_repo.save_response(
            team_id=team_id,
            question=question,
            game_name=game_name,
            context=context,
            model=settings.OLLAMA_MODEL,
            response=answer,
        )

        return answer

    def _handle_navigation(self, question, team_id):
        nav_context = self.nav_repo.query_similar_nav(question, team_id)

        if not nav_context:
            return "I couldn't find that page on our website."

        prompt = f"""
        Role: Website Navigation Assistant.

        Context (Available Pages):
        {nav_context}

        Task: 
        Answer the user's question in full sentences using the Context.

        Question: "{question}"
        """


        answer = generate_llm_answer(prompt)

        self.logger.debug(f"Searching navigation with this prompt \n: {prompt} and this answer: \n {answer}")

        return answer
