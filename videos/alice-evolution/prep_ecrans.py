"""Extraits des vraies captures d'Alice, cadrés sans couper de texte.

Chaque extrait = (capture, début, fin, cadre x0, y0, largeur en fractions de l'image, ralenti).
Le cadre est fixe (pas de mouvement de caméra) et choisi pour passer dans les blancs entre
les blocs de l'interface, jamais au milieu d'une ligne. Sortie 4:5, 1200x1500.
Usage : python3 prep_ecrans.py"""
import subprocess
from pathlib import Path
SRC = Path(__file__).parent / "../alice-spot-reel/assets/video"
OUT = Path(__file__).parent / "assets/video"
OW, OH = 1200, 1500
EXTRAITS = {
    # nom          capture         début  fin   x0    y0    larg  durée à l'écran
    "e_demande":  ("chat-a",       0.0,  3.10, 0.13, 0.26, 0.74, 3.1),   # elle tape sa demande
    "e_reponse":  ("chat-b",       0.0,  3.55, 0.13, 0.26, 0.74, 3.5),   # Alice répond : 4 offres, 92 %
    "e_offres":   ("candidatures", 0.0,  2.03, 0.18, 0.05, 0.64, 2.6),   # la liste des candidatures
    "e_cv":       ("canvas",       0.0,  1.30, 0.56, 0.60, 0.44, 3.0),   # CV adapté (PDF), lettre, « Valider et envoyer » ; coupe au-dessus de « Rythme »
    "e_accord":   ("canvas",       1.35, 1.95, 0.25, 0.25, 0.50, 3.0),   # « Je postule chez Atelier Nord ? » : la fenêtre seule, avant sa fermeture
    "e_envoye":   ("canvas",       3.30, 4.15, 0.56, 0.05, 0.44, 3.0),   # « Candidature envoyée à Atelier Nord. »
}
def probe(p):
    return tuple(map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                 "stream=width,height", "-of", "csv=p=0", str(p)]).decode().split(",")))
for nom, (cap, t0, t1, x0, y0, wl, duree) in EXTRAITS.items():
    w, h = probe(SRC / f"{cap}.mp4")
    cw = round(w * wl); ch = round(cw * 5 / 4)
    cx, cy = round(w * x0), round(h * y0)
    vis = min(ch, h - cy)                 # si le cadre dépasse en bas, on complète avec le fond de l'appli
    lent = duree / (t1 - t0)
    vf = f"crop={cw}:{vis}:{cx}:{cy},pad={cw}:{ch}:0:{(ch - vis) // 2}:color=0xFAFAF7,scale={OW}:{OH}:flags=lanczos,setpts={lent:.4f}*PTS,fps=30"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-to", str(t1), "-i", str(SRC / f"{cap}.mp4"), "-vf", vf,
                    "-an", "-c:v", "libx264", "-crf", "17", "-g", "15", "-pix_fmt", "yuv420p", str(OUT / f"{nom}.mp4")], check=True)
    print(nom, f"{cw}x{ch}+{cx}+{cy}", f"x{lent:.2f}")
# l'extension : le formulaire et le panneau d'Alice (on retire la marge gauche vide), complété en 4:5 avec le fond de la page
w, h = probe(SRC / "extension.mp4")
x0 = round(w * 0.14); y0 = round(h * 0.09); cw = w - x0; ch = round(cw * 5 / 4)   # sans la barre d'en-tête du site
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.8", "-i", str(SRC / "extension.mp4"), "-t", "3.0", "-vf",  # début à 0,8 s : le remplissage tombe ~1 s après
                f"crop={cw}:{h - y0}:{x0}:{y0},pad={cw}:{ch}:0:{(ch - h + y0) // 2}:color=0xF5F5F5,scale={OW}:{OH}:flags=lanczos,fps=30",
                "-an", "-c:v", "libx264", "-crf", "17", "-g", "15", "-pix_fmt", "yuv420p", str(OUT / "e_formulaire.mp4")], check=True)
print("e_formulaire ok")
