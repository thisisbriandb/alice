"""Habillage sonore des transitions du film 16:9 (build169.py), comme chez Sol : chaque coupe, chaque objet qui entre
ou sort a son son. Tous les sons sont synthétisés ici (bruit filtré, sinus, enveloppes) : originaux, sans droits.
Usage : python3 audio/sfx169.py  → audio/sfx169.wav (108 s, stéréo 48 kHz)"""
import numpy as np, subprocess
from pathlib import Path
SR, DUREE = 48000, 108.0
rng = np.random.default_rng(7)
out = np.zeros((2, int(DUREE * SR)), np.float32)
R = Path(__file__).parent


def t_(d):
    return np.arange(int(d * SR)) / SR


def env(n, a, r, courbe=4.0):
    """Attaque linéaire puis déclin exponentiel."""
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    nr = n - na
    if nr > 0:
        e[na:] = np.exp(-courbe * np.linspace(0, 1, nr)) * (1 - np.linspace(0, 1, nr) ** 8)
    return e


def lowpass(x, fc):
    """Filtre passe-bas à fréquence variable (un pôle), fc tableau ou scalaire."""
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)):
        s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y


def bandpass(x, fc, q=1.5):
    hp = x - lowpass(x, np.asarray(fc) / q)
    return lowpass(hp, np.asarray(fc) * q)


def pose(son, t, gain=1.0, pan=0.0):
    """Pose un son mono (ou stéréo) à l'instant t, panoramique -1..1."""
    if son.ndim == 1:
        g = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * np.sqrt(2)
        son = np.vstack([son * g[0], son * g[1]])
    i = int(t * SR); j = min(out.shape[1], i + son.shape[1])
    if i < out.shape[1]:
        out[:, i:j] += son[:, :j - i] * gain


# ------------------------------------------------------------------ les sons
def whoosh(d=0.45, f0=300, f1=4000, montee=0.6):
    """Souffle filtré qui balaie (balayage flou, objet qui passe)."""
    n = int(d * SR); x = rng.standard_normal(n)
    k = np.linspace(0, 1, n); fc = f0 * (f1 / f0) ** np.where(k < montee, k / montee, 1 - (k - montee) / (1 - montee))
    y = bandpass(x, fc, 2.0)
    e = np.where(k < montee, (k / montee) ** 2, ((1 - k) / (1 - montee)) ** 1.5)
    return (y * e / (np.abs(y).max() + 1e-9)).astype(np.float32)


def riser(d=1.0, f0=200, f1=6000):
    """Montée de bruit + sinus qui grimpe, se coupe net (avant un flash)."""
    n = int(d * SR); k = np.linspace(0, 1, n)
    y = bandpass(rng.standard_normal(n), f0 * (f1 / f0) ** (k ** 2), 3.0)
    ph = 2 * np.pi * np.cumsum(120 * (8 ** k)) / SR
    y = y / (np.abs(y).max() + 1e-9) + 0.25 * np.sin(ph)
    return (y * k ** 2.2).astype(np.float32)


def impact(d=1.2, f=48, bruit=0.5):
    """Coup grave (sub qui descend) + claquement de bruit."""
    tt = t_(d); ph = 2 * np.pi * np.cumsum(f * (1 + 1.5 * np.exp(-tt * 30))) / SR
    sub = np.sin(ph) * env(len(tt), 0.002, d, 5)
    cl = lowpass(rng.standard_normal(len(tt)), 3000) * env(len(tt), 0.001, 0.15, 30)
    y = sub + bruit * cl / (np.abs(cl).max() + 1e-9)
    return (y / np.abs(y).max()).astype(np.float32)


def tic(d=0.05, f=2500):
    """Petit déclic d'obturateur / de coupe."""
    x = bandpass(rng.standard_normal(int(d * SR)), f, 2.5) * env(int(d * SR), 0.0005, d, 12)
    return (x / (np.abs(x).max() + 1e-9)).astype(np.float32)


def pop(f=600, d=0.12):
    """« Plop » d'une carte qui apparaît (sinus qui monte vite)."""
    tt = t_(d); ph = 2 * np.pi * np.cumsum(f * (0.6 + 0.6 * (1 - np.exp(-tt * 60)))) / SR
    return (np.sin(ph) * env(len(tt), 0.003, d, 7)).astype(np.float32)


def verre(f=1320, d=0.9):
    """Tintement de verre (pastilles) : partiels inharmoniques qui s'éteignent."""
    tt = t_(d); y = sum(a * np.sin(2 * np.pi * f * m * tt) * np.exp(-tt * (5 + 3 * m)) for m, a in [(1, 1), (2.76, 0.5), (5.4, 0.25), (8.9, 0.12)])
    y *= np.minimum(1, tt / 0.002)
    return (y / np.abs(y).max()).astype(np.float32)


def ding(f=880, d=0.6):
    """Notification douce."""
    tt = t_(d); y = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 7) * np.minimum(1, tt / 0.004)
    return (y / np.abs(y).max()).astype(np.float32)


def tampon(d=0.25):
    """Coup sourd d'un tampon (« Clôturée »)."""
    tt = t_(d); y = np.sin(2 * np.pi * 110 * tt) * np.exp(-tt * 25) + 0.6 * lowpass(rng.standard_normal(len(tt)), 1200) * np.exp(-tt * 40)
    return (y / np.abs(y).max()).astype(np.float32)


def bip(f=1800, d=0.06):
    tt = t_(d); return (np.sin(2 * np.pi * f * tt) * env(len(tt), 0.002, d, 6)).astype(np.float32)


def papier(d=0.18):
    """Froissement / feuille qui tombe."""
    x = bandpass(rng.standard_normal(int(d * SR)), 3500, 1.8) * env(int(d * SR), 0.01, d, 5)
    x *= 0.5 + 0.5 * np.abs(np.sin(np.linspace(0, 18, len(x))))
    return (x / (np.abs(x).max() + 1e-9)).astype(np.float32)


def touche():
    """Frappe de clavier."""
    return (0.7 * tic(0.03, 3200) + 0.5 * np.pad(pop(220, 0.025), (0, int(0.03 * SR) - int(0.025 * SR)))).astype(np.float32)


def clic():
    """Clic de souris."""
    return (0.8 * tic(0.02, 4200) + 0.4 * np.pad(tic(0.02, 1800), (int(0.035 * SR), 0))[:int(0.02 * SR)]).astype(np.float32)


def nappe(d, f=262):
    """Souffle tonal doux qui gonfle (montée vers le blanc)."""
    tt = t_(d); k = tt / d
    y = sum(np.sin(2 * np.pi * f * m * tt) / m for m in (1, 1.5, 2, 3)) * k ** 2 + 0.3 * bandpass(rng.standard_normal(len(tt)), 2000, 2) * k ** 3
    return (y / np.abs(y).max()).astype(np.float32)


# ------------------------------------------------------------------ 0:00 le hook : l'œil, le feu, la planche, la Terre
pose(riser(0.5, 300, 5000), 0.0, 0.35)
pose(impact(0.5, 70, 0.9), 0.5, 0.55)            # le feu
pose(whoosh(0.35, 400, 6000, 0.3), 0.6, 0.5, pan=0.6)   # la planche défile vers la droite
pose(impact(1.4, 42, 0.4), 0.95, 0.7)            # la Terre recule
pose(whoosh(0.5, 3000, 200, 0.1), 0.95, 0.35)
# la phrase se tord avant la lignée
pose(whoosh(0.3, 200, 5000, 0.9), 4.72, 0.35)
# ------------------------------------------------------------------ 0:05 la lignée : un déclic à chaque époque, un coup sourd à chaque mot
d = 14.0 / 6
for m in range(6):
    t0 = 5.0 + m * d
    pose(impact(0.6, 60, 0.3), t0, 0.32)
    for j in range(4):
        pose(tic(0.05, 2200 + 400 * j), t0 + j * d / 4, 0.32, pan=(-0.3, 0.3)[j % 2])
pose(whoosh(0.4), 18.84, 0.3)
# ------------------------------------------------------------------ 0:19 et ça ? puis le collage
pose(whoosh(0.3, 300, 3500), 20.84, 0.4, pan=-0.4)
for k, t in enumerate([21.15, 21.45, 21.8, 22.1, 22.45, 22.8, 23.1, 23.35]):
    pose(whoosh(0.28, 600, 4500, 0.7), t - 0.12, 0.22, pan=(-0.7, 0.7)[k % 2])
    pose(papier(0.12), t + 0.08, 0.12, pan=(-0.7, 0.7)[k % 2])
# ------------------------------------------------------------------ 0:24 la candidature
pose(tic(), 24.0, 0.3); pose(clic(), 24.98, 0.5)
pose(whoosh(0.42, 500, 5000, 0.5), 25.03, 0.35, pan=0.2); pose(pop(900), 25.45, 0.35)
for k in range(4):                                   # 4 formulaires, frappes
    t0 = 26.3 + k * 0.525
    pose(tic(0.05, 1600), t0, 0.35)
    for i in range(5):
        pose(touche(), t0 + 0.07 + i * 0.08, 0.12, pan=0.2)
pose(tic(), 28.4, 0.3)
for k in range(6):
    pose(pop(500 + 70 * k, 0.1), 28.45 + k * 0.08, 0.22, pan=(-0.6, 0.6)[k % 2])
pose(whoosh(0.5, 5000, 300, 0.2), 29.2, 0.35); pose(impact(0.5, 80, 0.3), 30.0, 0.35)
pose(tic(), 30.6, 0.3)
for k in range(16):                                  # le scanner : un bip par CV, grave pour les recalés
    x0 = 1804 - 190 * k; sc = [88, 72, 91, 84, 86, 91, 88, 52, 41, 76, 63, 38, 82, 55, 79, 90][k]
    tc = 30.6 + (960 - x0) / 520
    if 30.6 <= tc <= 32.8:
        pose(bip(2200 if sc >= 60 else 700, 0.07), tc, 0.18)
        if sc < 60:
            pose(whoosh(0.5, 2000, 150, 0.2), tc + 0.25, 0.18)
pose(tic(), 32.8, 0.3)
for k in range(3):
    pose(tampon(), 33.6 + k * 0.35, 0.4)
# ------------------------------------------------------------------ 0:35 le compteur, la pluie
for t in (35.2, 35.75, 36.3, 36.85):
    pose(ding(1046, 0.35), t, 0.22)
pose(whoosh(0.3, 300, 6000, 0.85), 37.1, 0.4)
r = np.random.default_rng(3)
for k in range(46):
    pose(papier(r.uniform(0.08, 0.2)), 37.6 + k * 0.035 + r.uniform(0, 0.05), r.uniform(0.04, 0.1), pan=r.uniform(-0.9, 0.9))
pose(tic(0.05, 1500), 39.4, 0.3); pose(tic(0.05, 1500), 41.5, 0.25)
# ------------------------------------------------------------------ 0:45 les offres
pose(whoosh(0.4), 44.8, 0.25)
for k in range(8):
    pose(ding(784 + 40 * (k % 3), 0.4), 45.15 + k * 0.3, 0.12, pan=0.4)
pose(whoosh(0.5, 300, 3000, 0.6), 47.9, 0.3, pan=0.5)
pose(tic(), 53.0, 0.3)
for k in range(3):
    for i in range(8):
        pose(touche(), 53.0 + k * 1.1 + i * 0.1, 0.1, pan=-0.2)
# ------------------------------------------------------------------ 0:56 la bascule : silence, puis le point devient un œil
pose(whoosh(0.6, 200, 1500, 0.6), 58.25, 0.2)
pose(verre(660, 1.6), 58.9, 0.3)
pose(verre(880, 1.6), 59.4, 0.18)
pose(riser(0.45, 300, 8000), 63.05, 0.4)             # flash blanc → logo
pose(impact(1.0, 55, 0.2), 63.95, 0.45)
for k in range(5):
    pose(touche(), 64.35 + k * 0.07, 0.25)
pose(whoosh(0.4, 400, 5000, 0.8), 65.3, 0.3)
# ------------------------------------------------------------------ 1:06 Alice : la fenêtre arrive, l'élément sort de l'écran (verre), les pastilles tintent
PLANS = [(66.0, 0.8, [], ), (69.1, 1.1, [0.6, 1.5]), (72.6, 0.45, []), (75.2, 0.5, [0.9, 1.15]), (78.2, 1.3, [1.7]), (81.2, 0.45, []), (84.2, 0.55, [1.0])]
for k, (t0, tp, pas) in enumerate(PLANS):
    pose(whoosh(0.5, 250, 3500, 0.35), t0 - 0.05, 0.38, pan=(0, 0.5)[k % 2])
    pose(whoosh(0.3, 800, 6000, 0.6), t0 + tp - 0.08, 0.25)
    pose(pop(420, 0.14), t0 + tp + 0.08, 0.3)
    for j, tq in enumerate(pas):
        pose(verre(1568 + 200 * j, 0.8), t0 + tq + 0.1, 0.16, pan=-0.5)
for t in (66.4, 66.55, 66.7, 66.85, 67.0, 67.15, 67.3, 67.5, 67.65, 67.8, 68.0, 68.15):
    pose(touche(), t + 0.8, 0.12)                    # la demande qui s'écrit
pose(clic(), 83.55, 0.6)
pose(ding(1318, 0.9), 84.75, 0.3); pose(ding(1760, 0.9), 84.9, 0.22)
pose(nappe(1.4, 392), 86.4, 0.25)
# ------------------------------------------------------------------ 1:28 le musée, la poussée dans l'écran, le carton
for t in (88.0, 92.5, 96.5):
    pose(impact(0.7, 50, 0.15), t, 0.25)
for t in (90.3, 94.5, 99.0):
    pose(tic(0.05, 1800), t, 0.25)
pose(nappe(2.6, 262), 99.4, 0.35)
pose(whoosh(1.4, 200, 7000, 0.9), 100.4, 0.2)
pose(verre(523, 2.5), 103.3, 0.22); pose(verre(784, 2.5), 103.35, 0.15)
pose(whoosh(0.4, 3000, 400, 0.2), 103.7, 0.12); pose(whoosh(0.4, 3000, 400, 0.2), 105.25, 0.1)
pose(pop(1200, 0.08), 106.4, 0.18); pose(pop(1400, 0.08), 106.55, 0.15)

pk = np.abs(out).max(); out *= 0.89 / pk
dst = R / "sfx169.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(dst)], input=out.T.astype(np.float32).tobytes(), check=True)
print(dst, f"crête normalisée (×{0.89 / pk:.2f})")
