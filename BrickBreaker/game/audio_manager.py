from pathlib import Path

from PyQt6.QtCore import QUrl
from PyQt6.QtMultimedia import QAudioOutput, QMediaPlayer, QSoundEffect

from game.settings import get_settings

SOUNDS_DIR = Path(__file__).resolve().parent.parent / "assets" / "sounds"


SFX_FILES = {
    "wall": "hit.wav",
    "paddle": "hit.wav",
    "brick": "hit.wav",
    "brick_hit": "hit.wav",
    "powerup": "pickupCoin.wav",
    "life_lost": "life_lost.wav",
    "level_complete": "levelcompletesplash.wav",
    "game_over": "game_over.wav",
    "win": "win.wav",
}

MUSIC_FILES = {
    "menu": "menu_music.wav",
    "game": "game_music.wav",
}


POOL_SIZE = 3


class AudioManager:
    def __init__(self):
        settings = get_settings()

        self.sfx_volume = settings["sfx_volume"]
        self.music_volume = settings["music_volume"]
        self.muted = settings["muted"]

        self.pools = {}
        self.pool_index = {}

        for name, filename in SFX_FILES.items():
            path = SOUNDS_DIR / filename

            if not path.exists():
                print(f"Sunet lipsa: {path}")
                continue

            pool = []

            for _ in range(POOL_SIZE):
                effect = QSoundEffect()
                effect.setSource(QUrl.fromLocalFile(str(path)))
                effect.setVolume(self.sfx_volume)
                pool.append(effect)

            self.pools[name] = pool
            self.pool_index[name] = 0

        self.music_output = QAudioOutput()
        self.music_output.setVolume(self.music_volume)

        self.music_player = QMediaPlayer()
        self.music_player.setAudioOutput(self.music_output)
        self.music_player.setLoops(QMediaPlayer.Loops.Infinite)

        self.current_music = None

    def play_sfx(self, name):
        if self.muted or name not in self.pools:
            return

        pool = self.pools[name]
        index = self.pool_index[name]

        pool[index].play()
        self.pool_index[name] = (index + 1) % len(pool)

    def play_music(self, name):
        if name not in MUSIC_FILES:
            return

        if self.current_music == name:
            if not self.muted:
                self.music_player.play()
            return

        path = SOUNDS_DIR / MUSIC_FILES[name]

        if not path.exists():
            print(f"Muzica lipsa: {path}")
            return

        self.current_music = name
        self.music_player.setSource(QUrl.fromLocalFile(str(path)))

        if not self.muted:
            self.music_player.play()

    def stop_music(self):
        self.music_player.stop()
        self.current_music = None

    def pause_music(self):
        self.music_player.pause()

    def resume_music(self):
        if not self.muted:
            self.music_player.play()

    
    def set_sfx_volume(self, value):
        self.sfx_volume = max(0.0, min(1.0, value))

        for pool in self.pools.values():
            for effect in pool:
                effect.setVolume(self.sfx_volume)

    def set_music_volume(self, value):
        self.music_volume = max(0.0, min(1.0, value))
        self.music_output.setVolume(self.music_volume)

    def set_muted(self, muted):
        self.muted = muted

        if muted:
            self.music_player.pause()
        elif self.current_music:
            self.music_player.play()


_audio = None


def get_audio():
    
    global _audio

    if _audio is None:
        _audio = AudioManager()

    return _audio