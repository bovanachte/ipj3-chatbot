import json
from app.infrastructure.utils.llm import generate_llm_answer
from app.domain.chat_intent import ChatIntent

class IntentDetector:

    def detect(self, question: str) -> tuple[ChatIntent, float]:
        prompt = f"""
    Classify the intent and provide confidence (0.0–1.0).

    Intents:
    - game_rules
    - game_recommendation
    - unknown

    Respond in JSON:
    {{ "intent": "...", "confidence": 0.0 }}

    User message:
    \"\"\"{question}\"\"\"
    """

        result = generate_llm_answer(prompt)
        print(json.loads(result))

        try:
            data = json.loads(result)
            intent = ChatIntent(data["intent"])
            confidence = float(data["confidence"])
        except Exception:
            return ChatIntent.UNKNOWN, 0.0

        return intent, confidence
