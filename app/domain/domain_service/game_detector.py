from rapidfuzz import fuzz

class GameDetector:
    def detect_game(self, question: str) -> str:
        q = question.lower()

        GAME_ALIASES = {
            "tictactoe": ["tic tac toe", "tic_tac_toe", "noughts and crosses"],
            "connect4": ["connect 4", "connect four", "four in a row"],
            "chess": ["Chess"]
        }

        best_match = None
        best_score = 0

        for game, aliases in GAME_ALIASES.items():
            for alias in aliases:
                score = fuzz.partial_ratio(q, alias)
                if score > best_score:
                    best_score = score
                    best_match = game

        return best_match if best_score > 70 else "no_game_found"

