import json
import logging
import re
from pydantic import BaseModel, Field, ValidationError

from app.domain.interfaces import IIntentDetector
from app.domain.models import IntentResult, ChatIntent
from app.infrastructure.utils.llm import generate_llm_answer

logger = logging.getLogger(__name__)


class IntentResponseDto(BaseModel):     # Dit is een soort Anti-Corruption Layer om te zien of onze dto klopt
    intent: ChatIntent
    confidence: float = Field(ge=0.0, le=1.0)


class LlmIntentDetector(IIntentDetector):

    def detect(self, question: str) -> IntentResult:
        prompt = f"""
        Classify the intent and provide confidence (0.0–1.0).

        Intents:
        - 'navigation': User asks for a link, page, login, profile, lobby, or specific location or feature on the website.
        - 'game_rules': User asks how to play a game, rules, moves, or winning conditions.
        - 'game_recommendation': User asks for GAME suggestions.
        - 'unknown': None of the above.
    
        Respond ONLY in valid JSON (no markdown, no explanation):
        {{ "intent": "...", "confidence": 0.0 }}
    
        User message:
        \"\"\"{question}\"\"\"
        """

        result = generate_llm_answer(prompt)

        fallback = IntentResult(intent=ChatIntent.UNKNOWN, confidence=0.0)

        if not result or not result.strip():
            return fallback

        try:
            clean = self._extract_json(result)

            internal_dto = IntentResponseDto.model_validate_json(clean)

            return IntentResult(
                intent=internal_dto.intent,
                confidence=internal_dto.confidence
            )

        except (json.JSONDecodeError, ValidationError) as e:
            logger.warning(f"IntentDetector invalid output: {repr(result)}. Error: {e}")
            return fallback


    def _extract_json(self, text: str) -> str:
        if not text:
            return ""
        text = re.sub(r"```(?:json)?", "", text, flags=re.IGNORECASE)
        text = text.replace("```", "")
        logger.debug(f"Extracted JSON string: {text.strip()}")
        return text.strip()
