import json
import os

SCORES_FILE = "scores.json"

def save_score(player_name, score, treated):
    scores = load_scores()
    scores.append({"name": player_name, "score": score, "treated": treated})
    scores.sort(key=lambda x: x["score"], reverse=True)
    with open(SCORES_FILE, "w", encoding="utf-8") as f:
        json.dump(scores[:5], f, ensure_ascii=False, indent=2)

def load_scores():
    if not os.path.exists(SCORES_FILE):
        return []
    try:
        with open(SCORES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []
