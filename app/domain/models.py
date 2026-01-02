from dataclasses import dataclass
from enum import Enum


class ChatIntent(str, Enum):
    GAME_RULES = "game_rules"
    GAME_RECOMMENDATION = "game_recommendation"
    NAVIGATION = "navigation"
    UNKNOWN = "unknown"


@dataclass
class NavigationItem:
    title: str
    location: str
    description: str
    requires_auth: bool
    is_template: bool


@dataclass
class IntentResult:
    intent: ChatIntent
    confidence: float