from rapidfuzz import fuzz

from app.domain.interfaces import IGameDetector


class GameDetector(IGameDetector):

    def detect_game(self, question: str, games: list[str]) -> str:
        q = question.lower()

        best_match = None
        best_score = 0

        for game in games:
            game_lower = game.lower()
            score = fuzz.partial_ratio(q, game_lower)

            if score > best_score:
                best_score = score
                best_match = game

        return best_match if best_score > 70 else "no_game_found"
