import json
from datetime import datetime
from pathlib import Path

# Scorurile se salveaza in BrickBreaker_PIU/data/scores.json
SCORES_FILE = Path(__file__).resolve().parent.parent / "data" / "scores.json"

# Cate scoruri pastram in clasament
MAX_SCORES = 10


def load_scores():
    # Citim scorurile din fisier. Daca fisierul lipseste sau e stricat,
    # returnam o lista goala, ca sa nu se blocheze jocul.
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

        # Scriem intai intr-un fisier temporar, ca sa nu pierdem scorurile
        # daca aplicatia se inchide in timpul salvarii
        temp_file = SCORES_FILE.with_suffix(".tmp")

        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(scores, file, indent=2, ensure_ascii=False)

        temp_file.replace(SCORES_FILE)
        return True

    except OSError as error:
        print(f"Scorurile nu au putut fi salvate: {error}")
        return False


def get_top_scores(limit=MAX_SCORES):
    # Returneaza scorurile sortate descrescator (cel mai mare primul)
    scores = load_scores()
    scores.sort(key=lambda entry: entry["score"], reverse=True)

    return scores[:limit]


def is_high_score(score):
    # Un scor intra in clasament daca mai sunt locuri libere
    # sau daca depaseste cel mai mic scor din top
    if score <= 0:
        return False

    top = get_top_scores()

    return len(top) < MAX_SCORES or score > top[-1]["score"]


def add_score(score, level, name="Jucator"):
    # Adauga un scor in clasament. Returneaza locul obtinut (1 = primul)
    # sau None daca scorul nu a intrat in top.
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

    # Sortarea e stabila: la scoruri egale, cel mai vechi ramane deasupra
    scores.sort(key=lambda entry: entry["score"], reverse=True)
    scores = scores[:MAX_SCORES]

    if not save_scores(scores):
        return None

    for rank, entry in enumerate(scores, start=1):
        if entry is new_entry:
            return rank

    return None