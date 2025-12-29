import json
import re
from app.infrastructure.utils.llm import generate_llm_answer
from app.domain.chat_intent import ChatIntent

class IntentDetector:

    def _extract_json(self, text: str) -> str:
        if not text:
            return ""

        text = re.sub(r"```(?:json)?", "", text, flags=re.IGNORECASE)
        text = text.replace("```", "")
        print(text.strip())
        return text.strip()

    def detect(self, question: str) -> tuple[ChatIntent, float]: #ToDo deze in een valueObject steken?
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
            data = json.loads(clean)

            intent = ChatIntent(data.get("intent", "unknown"))
            confidence = float(data.get("confidence", 0.0))
            return intent, confidence

        except Exception:
            print("IntentDetector invalid output:", repr(result))
            return ChatIntent.UNKNOWN, 0.0