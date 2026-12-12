import json
from datetime import datetime
from pathlib import Path

SCORES_FILE = Path(__file__).resolve().parent.parent / "data" / "scores.json"

MAX_SCORES = 10


def load_scores():
   
    try:
        with open(SCORES_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []

    if not isinstance(data, list):
        return []

    scores = []

    for entry in data:
        if (isinstance(entry, dict)
                and isinstance(entry.get("score"), int)
                and isinstance(entry.get("name"), str)):
            scores.append(entry)

    return scores


def save_scores(scores):
    try:
        SCORES_FILE.parent.mkdir(parents=True, exist_ok=True)

       
        temp_file = SCORES_FILE.with_suffix(".tmp")

        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(scores, file, indent=2, ensure_ascii=False)

        temp_file.replace(SCORES_FILE)
        return True

    except OSError as error:
        print(f"Scorurile nu au putut fi salvate: {error}")
        return False


def get_top_scores(limit=MAX_SCORES):
    
    scores = load_scores()
    scores.sort(key=lambda entry: entry["score"], reverse=True)

    return scores[:limit]


def is_high_score(score):
  
    if score <= 0:
        return False

    top = get_top_scores()

    return len(top) < MAX_SCORES or score > top[-1]["score"]


def add_score(score, level, name="Jucator"):
  
    if not is_high_score(score):
        return None

    scores = load_scores()

    new_entry = {
        "name": name,
        "score": score,
        "level": level,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

    scores.append(new_entry)
    scores.sort(key=lambda entry: entry["score"], reverse=True)
    scores = scores[:MAX_SCORES]

    if not save_scores(scores):
        return None

    for rank, entry in enumerate(scores, start=1):
        if entry is new_entry:
            return rank

    return None

def delete_latest_score():
    scores = load_scores()
    if not scores:
        return None

    latest_index = max(
        range(len(scores)),
        key=lambda i: (scores[i].get("date", ""), i)
    )
    removed = scores.pop(latest_index)

    if save_scores(scores):
        return removed
    return None


def clear_scores():
    return save_scores([])