import json
from pathlib import Path

SETTINGS_FILE = Path(__file__).resolve().parent.parent / "data" / "settings.json"

COLOR_PALETTES = {
    "normal": {
        "name": "Standard (Normal)",
        "bg": "#101827",
        "paddle": "dodgerblue",
        "ball": "white",
        "bricks": {3: "crimson", 2: "darkorange", 1: "royalblue"},
        "powerups": {"wide": "mediumseagreen", "slow": "mediumorchid", "multi": "gold", "fast": "tomato"},
        "show_brick_numbers": False,
    },
    "colorblind": {
        "name": "Mod Daltonism (Contrast Ridicat)",
        "bg": "black",
        "paddle": "deepskyblue",
        "ball": "white",
        "bricks": {3: "orangered", 2: "yellow", 1: "dodgerblue"},
        "powerups": {"wide": "deepskyblue", "slow": "orchid", "multi": "yellow", "fast": "orangered"},
        "show_brick_numbers": True,
    },
    "monochrome": {
        "name": "Alb-Negru (Monocrom)",
        "bg": "black",
        "paddle": "white",
        "ball": "white",
        "bricks": {3: "white", 2: "silver", 1: "dimgray"},
        "powerups": {"wide": "white", "slow": "lightgray", "multi": "silver", "fast": "darkgray"},
        "show_brick_numbers": True,
    }
}

_settings = {
    "music_volume": 0.35,
    "sfx_volume": 0.60,
    "muted": False,
    "colorblind_mode": "normal",
}


def load_settings():
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            _settings.update(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        pass

    if _settings["colorblind_mode"] not in COLOR_PALETTES:
        _settings["colorblind_mode"] = "normal"


def save_settings():
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(_settings, f, indent=2)


def get_settings():
    return _settings


def get_palette():
    return COLOR_PALETTES[_settings["colorblind_mode"]]


load_settings()