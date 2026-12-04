"""Mixe les bruitages du film en une seule piste (assets/audio/sfx_mix.wav).

Les temps reprennent ceux des compositions (frappe, citations, clics, OCR).
Usage : python3 build_audio.py
"""
import math
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent
SFX = ROOT / "assets/audio/sfx"
SR, DUR = 48000, 60.0


def load(name):
    with wave.open(str(SFX / f"{name}.wav")) as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        return data.reshape(-1, w.getnchannels())


mix = np.zeros((int(SR * DUR), 2), dtype=np.float32)
cache = {}


def put(name, t, vol):
    if name not in cache:
        cache[name] = load(name)
    s = cache[name]
    i = int(round(t * SR))
    n = min(len(s), len(mix) - i)
    if n > 0:
        mix[i:i + n] += s[:n] * vol


def times(s, start, dt):
    t, out = start, []
    for k, ch in enumerate(s):
        out.append(t)
        t += dt + (((k * 37) % 7) - 3) * 0.008 + (0.035 if ch == " " else 0)
    return out


OFF = 4.5
Q1 = "Quelle est la teneur maximale en SO₂ autorisée pour un cidre bouché ?"
Q2 = "Combien de métabisulfite pour 50 mg/L de SO₂ dans 1 000 L ?"

# 01 — cartes qui tombent dans le dossier
put("swipe", 0.12, 0.35)
N = 34
for k in range(N):
    p = k / (N - 1)
    t = 0.15 + 3.2 * (1 - (1 - p) ** 2.1) + (0.5 - p * 0.22)
    put("pop" if k % 2 else "pop_hi", t, 0.16 + 0.1 * p)
put("whoosh", 4.3, 0.35)

# 02 — question 1
for i, t in enumerate(times(Q1, 5.6, 0.062)):
    put("key", t, 0.42 + 0.08 * ((i * 5) % 3) / 2)
put("click", 10.8, 0.8)
for i in range(3):
    put("tick", 10.8 + 2.6 + i * 0.22, 0.45)

# 03 — réponse : un tick doux par citation (même parcours que la composition)
TOK = ("Pour les cidres et poirés, la teneur maximale en SO<sub>2</sub> total est de |B:200 mg/L|P:1|"
       "Ce plafond s'applique au cidre bouché, mesuré sur le produit fini|P:2|"
       "Au-delà de 10 mg/L, la mention « contient des sulfites » est obligatoire|P:3")
t = 15 - OFF + 0.7
for part in TOK.split("|"):
    if part.startswith("P:"):
        put("pop_hi", t + OFF, 0.5)
        put("tick", t + OFF + 0.28, 0.25)
        t += 0.55
    elif part.startswith("B:"):
        t += 0.3
    else:
        t += 0.2 * len(part.strip().split(" "))
for i in range(3):
    put("tick", 26.4 + i * 0.14, 0.22)

# 04 — clic, ouverture du PDF, feuilletage, surligneur
CLICK = 30 + 0.5
put("click", CLICK, 0.9)
put("swipe", CLICK + 0.25, 0.45)
put("whoosh", CLICK + 0.6, 0.3)
for i in range(9):
    put("tick", CLICK + 0.7 + 1.1 * math.sin(i / 8 * math.pi / 2), 0.18)
put("shimmer", CLICK + 2.35, 0.32)

# 05 — question 2, scan, OCR
for i, t in enumerate(times(Q2, 40.6, 0.036)):
    put("key", t, 0.38)
ENTER2 = 43.3
put("click", ENTER2, 0.8)
put("swipe", ENTER2 + 0.3, 0.45)
SW, SWD = ENTER2 + 1.0, 1.6
put("whoosh", SW, 0.18)
for i in range(3):
    put("tick", SW + SWD * 0.37 + i * 0.06, 0.4)
put("tick", SW + SWD * 0.57, 0.4)
FLY = SW + SWD + 0.15
for i in range(3):
    put("pop", FLY + 0.75 + i * 0.12, 0.35)
put("shimmer", FLY + 2.2, 0.25)

# 06 — plein cadre vert, puis le logo Cambium Labs se construit (mot horizontal, mot vertical, arc)
F = 49.6
put("whoosh", 49.65, 0.45)
put("swipe", F + 4.35, 0.4)
put("swipe", F + 4.75, 0.3)
put("shimmer", F + 5.25, 0.3)
put("chime", F + 6.1, 0.55)

peak = float(np.max(np.abs(mix)))
if peak > 0.95:
    mix *= 0.95 / peak
out = ROOT / "assets/audio/sfx_mix.wav"
with wave.open(str(out), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print(out, f"peak {peak:.2f}")
