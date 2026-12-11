
import wave
from pathlib import Path

import numpy as np

SR = 22050
OUT = Path(__file__).resolve().parent.parent / "assets" / "sounds"
OUT.mkdir(parents=True, exist_ok=True)


def osc(freq, dur, kind="square"):
    
    t = np.arange(int(SR * dur)) / SR

    if np.ndim(freq):
        phase = 2 * np.pi * np.cumsum(freq) / SR
    else:
        phase = 2 * np.pi * freq * t

    if kind == "sine":
        return np.sin(phase)
    if kind == "tri":
        return 2 / np.pi * np.arcsin(np.sin(phase))

    return np.sign(np.sin(phase)) * 0.6


def env(x, attack=0.005, decay=None):
   
    n = len(x)
    e = np.ones(n)

    a = int(SR * attack)
    if a:
        e[:a] = np.linspace(0, 1, a)

    e *= np.exp(-np.arange(n) / (SR * (decay if decay else n / SR / 4)))

    return x * e


def sweep(f0, f1, dur, kind="square"):

    return osc(np.linspace(f0, f1, int(SR * dur)), dur, kind)


def seq(notes, kind="square", decay=0.08):
    
    return np.concatenate([env(osc(f, d, kind), decay=decay) for f, d in notes])


def save(name, x, vol=0.8):
    x = x / max(1e-9, np.max(np.abs(x))) * vol

    with wave.open(str(OUT / name), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())



save("life_lost.wav", env(sweep(500, 110, 0.55, "tri"), decay=0.3))
save("game_over.wav", seq([(392, 0.2), (330, 0.2), (262, 0.2), (196, 0.5)], "tri", decay=0.25))
save("win.wav", seq([(523, 0.12), (659, 0.12), (784, 0.12), (1047, 0.12), (784, 0.12), (1047, 0.4)], decay=0.25))


NOTES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def hz(note, octave):
    return 440 * 2 ** ((NOTES[note] + (octave - 4) * 12 - 9) / 12)


def music(name, bpm, progression, kind, lead_vol, bass_kind):
   
    beat = 60 / bpm
    step = beat / 2
    bars = []

    for root, chord in progression:
        bar = np.zeros(int(SR * beat * 4))

        
        for i in range(8):
            s = env(osc(hz(chord[i % len(chord)], 5), step, kind), decay=step * 0.7) * lead_vol
            a = int(i * step * SR)
            bar[a:a + len(s)] += s[:len(bar) - a]

        
        for i in range(4):
            s = env(osc(hz(root, 2), beat, bass_kind), decay=beat * 0.9) * 0.8
            a = int(i * beat * SR)
            bar[a:a + len(s)] += s[:len(bar) - a]

        bars.append(bar)

    save(name, np.concatenate(bars), vol=0.6)



music("menu_music.wav", 84, [("A", "ACE"), ("F", "FAC"), ("C", "CEG"), ("G", "GBD")] * 2, "sine", 0.6, "sine")
music("game_music.wav", 138, [("A", "ACEC"), ("F", "FACA"), ("C", "CEGE"), ("G", "GBDB")] * 4, "square", 0.25, "tri")

print("Gata:", sorted(p.name for p in OUT.iterdir()))