from enum import Enum

class ChatIntent(str, Enum):
    GAME_RULES = "game_rules"
    GAME_RECOMMENDATION = "game_recommendation"
    NAVIGATION = "navigation"
    UNKNOWN = "unknown"
