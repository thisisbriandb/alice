"""Extraits des vraies captures d'Alice, cadrés sans couper de texte.

Chaque extrait = (capture, début, fin, cadre x0, y0, largeur en fractions de l'image, ralenti).
Cadres serrés en pixels de la capture source, plein cadre 4:5 (1080x1350).
Usage : python3 prep_ecrans.py"""
import subprocess
from pathlib import Path
SRC = Path(__file__).parent / "../alice-spot-reel/assets/video"
OUT = Path(__file__).parent / "assets/video"
OW, OH = 1080, 1350
# v4 : plein cadre et serré sur ce que dit la voix (captures sources en 2160x2700, extension en 2400x2200).
# Le cadre peut dépasser l'image : on prolonge avec le fond de l'appli. La caméra (zoom, glissé) est animée dans build.py.
BG = "0xFAFAF7"
EXTRAITS = {
    # nom           capture         début  fin    x0    y0    largeur  durée à l'écran
    "e_demande":   ("chat-a",       0.0,  3.10,  360, 1000, 1460,    3.1),   # elle tape sa demande, serré sur le champ
    "e_reponse":   ("chat-b",       0.0,  3.55,  380,  600, 1460,    3.5),   # Alice répond : 4 offres, 92 %
    "e_offre":     ("canvas",       0.0,  0.60, 1180,  100,  980,    2.6),   # la fiche de l'offre : Atelier Nord, 92 %
    "e_cv":        ("canvas",       0.0,  1.30, 1210, 1620,  950,    3.0),   # CV adapté (PDF), lettre, « Valider et envoyer »
    "e_accord":    ("canvas",       1.35, 1.95,  630,  790,  900,    3.0),   # « Je postule chez Atelier Nord ? » → Vas-y
    "e_envoye":    ("canvas",       3.30, 4.15, 1200,  120,  960,    3.0),   # « Candidature envoyée à Atelier Nord. »
}
M = 1500   # marge de fond ajoutée autour de la capture
for nom, (cap, t0, t1, x0, y0, cw, duree) in EXTRAITS.items():
    ch = round(cw * 5 / 4)
    lent = duree / (t1 - t0)
    vf = f"pad=iw+{2*M}:ih+{2*M}:{M}:{M}:color={BG},crop={cw}:{ch}:{x0 + M}:{y0 + M},scale={OW}:{OH}:flags=lanczos,setpts={lent:.4f}*PTS,fps=30"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-to", str(t1), "-i", str(SRC / f"{cap}.mp4"), "-vf", vf,
                    "-an", "-c:v", "libx264", "-crf", "16", "-g", "15", "-pix_fmt", "yuv420p", str(OUT / f"{nom}.mp4")], check=True)
    print(nom, f"{cw}x{ch}+{x0}+{y0}", f"x{lent:.2f}")
# l'extension : serré sur les champs qui se remplissent (et le bord du panneau d'Alice)
x0, y0, cw = 480, 380, 1500
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.8", "-i", str(SRC / "extension.mp4"), "-t", "3.0", "-vf",
                f"pad=iw+{2*M}:ih+{2*M}:{M}:{M}:color=0xF5F5F5,crop={cw}:{round(cw*5/4)}:{x0 + M}:{y0 + M},scale={OW}:{OH}:flags=lanczos,fps=30",
                "-an", "-c:v", "libx264", "-crf", "16", "-g", "15", "-pix_fmt", "yuv420p", str(OUT / "e_formulaire.mp4")], check=True)
print("e_formulaire ok")
