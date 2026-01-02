import json
import re

from pydantic import BaseModel, Field, ValidationError

from app.domain.interfaces import IIntentDetector
from app.infrastructure.utils.llm import generate_llm_answer
from app.domain.chat_intent import ChatIntent

class IntentResponse(BaseModel):
    intent: ChatIntent
    confidence: float = Field(ge=0.0, le=1.0)


class LlmIntentDetector(IIntentDetector):

    def _extract_json(self, text: str) -> str:
        if not text:
            return ""

        # Verwijder de markdown code blocks
        text = re.sub(r"```(?:json)?", "", text, flags=re.IGNORECASE)
        text = text.replace("```", "")

        return text.strip()

    def detect(self, question: str) -> tuple[ChatIntent, float]:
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

        if not result or not result.strip():
            return ChatIntent.UNKNOWN, 0.0

        try:
            clean = self._extract_json(result)

            # Hier gebruiken we Pydantic voor validatie!
            validated_data = IntentResponse.model_validate_json(clean)

            return validated_data.intent, validated_data.confidence

        except (json.JSONDecodeError, ValidationError) as e:
            return ChatIntent.UNKNOWN, 0.0