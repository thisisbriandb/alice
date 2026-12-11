"""Aperçus fixes (1920x1080) de la présentation des écrans d'Alice, à valider avant montage.
Prend des images clés des captures 4K, découpe les éléments à faire « sortir » de l'écran,
génère une page HTML par plan et la photographie avec Chromium.
Usage : python3 maquette.py  (après capture.mjs et ext/rec.mjs)"""
import json, subprocess
from pathlib import Path
from PIL import Image
R = Path(__file__).parent
OUT = Path("/tmp/claude-0/s/313037314181/scratchpad/maq16")
OUT.mkdir(parents=True, exist_ok=True)

BOX = json.loads((R / "boxes.json").read_text())
BOX["form_alice"] = json.loads((R / "ext/box.json").read_text())
K = 2.5   # px CSS -> px de la capture 4K


def zone(*cles, pad=14, bas=0, haut=0):
    """Rectangle 4K qui englobe les éléments mesurés pendant la capture."""
    bs = [BOX[c] for c in cles]
    x0 = min(b["x"] for b in bs) - pad; y0 = min(b["y"] for b in bs) - pad
    x1 = max(b["x"] + b["width"] for b in bs) + pad; y1 = max(b["y"] + b["height"] for b in bs) + pad + bas
    return tuple(round(v * K) for v in (x0, y0, x1, y1))


# plan : (vidéo, instant, pastilles, découpes à faire sortir [zone 4K, x, y, largeur affichée], légende)
PLANS = {
    "1_demande": ("chat", BOX["chat_input"]["t"] + 0.2, [], [(zone("chat_input"), 250, 700, 1150)],
                  "Elle cherche les offres faites pour toi, et prépare tout."),
    "2_reponse": ("chat", BOX["chat_offre1"]["t"] + 0.6, [("Offres passées en revue", "214", 60, 230), ("Retenues pour toi", "4", 1580, 560)],
                  [(zone("chat_offre1"), 980, 250, 720)], "Elle cherche les offres faites pour toi, et prépare tout."),
    "3_offre": ("canvas", 0.4, [], [(zone("cv_titre", "cv_match", pad=22, bas=150), 900, 120, 900)], "L'offre, trouvée."),
    "4_cv": ("canvas", BOX["cv_pdf"]["t"], [], [(zone("cv_valider", "cv_pdf", "cv_lettre", pad=20), 860, 600, 960)], "Le CV, adapté."),
    "5_formulaire": ("extension", 6.5, [], [(zone("form_alice", pad=4), 1430, 380, 440)], "Le formulaire, rempli."),
    "6_accord": ("canvas", BOX["vasy"]["t"] + 0.3, [], [(zone("modale", pad=0), 560, 200, 800)], "Rien ne part sans ton accord."),
    "7_envoye": ("canvas", BOX["envoye"]["t"] + 2.5, [], [(zone("envoye", pad=40, haut=60), 1020, 300, 720)], ""),
}

CSS = """
*{margin:0;padding:0;box-sizing:border-box} body{width:1920px;height:1080px;overflow:hidden;background:#0B0F0E;font-family:Geist,Inter,sans-serif}
.aur i{position:absolute;border-radius:50%;filter:blur(110px)}
.b1{left:-200px;top:-100px;width:900px;height:900px;background:rgba(47,191,134,.40)}
.b2{right:-260px;top:300px;width:1000px;height:1000px;background:rgba(90,140,255,.28)}
.b3{left:600px;bottom:-500px;width:900px;height:800px;background:rgba(255,170,120,.20)}
.win{position:absolute;left:270px;top:64px;width:1380px;transform:perspective(2600px) rotateX(5deg) rotateY(-6deg);border-radius:22px;overflow:hidden;
 box-shadow:0 0 0 1px rgba(255,255,255,.5),0 0 0 10px rgba(255,255,255,.08),0 60px 140px rgba(0,0,0,.6),0 0 90px rgba(47,191,134,.18)}
.bar{height:38px;background:#EDECE8;display:flex;align-items:center;gap:8px;padding:0 16px}
.bar i{width:12px;height:12px;border-radius:50%;background:#D6D4CE}
.bar b{margin:0 auto;font:500 14px Geist,sans-serif;color:#8a8984;background:#F7F6F3;padding:4px 60px;border-radius:8px}
.win img{display:block;width:1380px}
.pop{position:absolute;border-radius:18px;overflow:hidden;box-shadow:0 0 0 1.5px rgba(255,255,255,.7),0 40px 90px rgba(0,0,0,.55),0 0 60px rgba(47,191,134,.25)}
.pop img{display:block;width:100%}
.pa{position:absolute;display:flex;flex-direction:column;gap:6px;padding:22px 30px;border-radius:26px;color:#fff;
 background:linear-gradient(135deg,rgba(28,36,33,.62),rgba(12,16,15,.48));backdrop-filter:blur(24px) saturate(1.5);
 border:1.5px solid rgba(255,255,255,.32);box-shadow:0 24px 60px rgba(0,0,0,.35),inset 0 1px 0 rgba(255,255,255,.35)}
.pa .k{font-size:22px;opacity:.85}.pa .v{font-size:30px;font-weight:600}.pa .g{font-size:72px;font-weight:700;letter-spacing:-.04em;line-height:1;color:#7CF0BE}
.cap{position:absolute;left:0;right:0;bottom:46px;text-align:center;color:#F5F5F2;font:500 40px Geist,sans-serif;text-shadow:0 2px 16px rgba(0,0,0,.6)}
.glow{position:absolute;border-radius:30px;box-shadow:0 0 0 4px #2FBF86,0 0 50px 14px rgba(47,191,134,.65)}
"""
fonts = R.parent / "assets/fonts"
FONT = "".join(f'@font-face{{font-family:Geist;src:url("file://{fonts}/Geist-{n}.woff2");font-weight:{w}}}' for n, w in [("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700)])
pages = []
for nom, (vid, t, pastilles, pops, cap) in PLANS.items():
    png = OUT / f"src_{nom}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(R / f"{vid}.mp4"), "-frames:v", "1", str(png)], check=True)
    img = Image.open(png)
    h = ['<div class="aur"><i class="b1"></i><i class="b2"></i><i class="b3"></i></div>',
         f'<div class="win"><div class="bar"><i></i><i></i><i></i><b>alice-agent.fr</b></div><img src="file://{png}"></div>']
    for k, (box, x, y, w) in enumerate(pops):
        c = OUT / f"pop_{nom}_{k}.png"; img.crop(box).save(c)
        h.append(f'<div class="pop" style="left:{x}px;top:{y}px;width:{w}px"><img src="file://{c}"></div>')
    for k, v, x, y in pastilles:
        cls = "g" if v.isdigit() else "v"
        h.append(f'<div class="pa" style="left:{x}px;top:{y}px"><span class="k">{k}</span><span class="{cls}">{v}</span></div>')
    if nom == "6_accord":   # halo sur « Vas-y » dans la fenêtre sortie
        (x0, y0, x1, y1), px, py, pw = pops[0][0], pops[0][1], pops[0][2], pops[0][3]
        f = pw / (x1 - x0); v = BOX["vasy"]
        h.append(f'<div class="glow" style="left:{px + (v["x"] * K - x0) * f:.0f}px;top:{py + (v["y"] * K - y0) * f:.0f}px;'
                 f'width:{v["width"] * K * f:.0f}px;height:{v["height"] * K * f:.0f}px"></div>')
    if cap:
        h.append(f'<div class="cap">{cap}</div>')
    f = OUT / f"{nom}.html"
    f.write_text(f"<!doctype html><html><head><meta charset=utf-8><style>{FONT}{CSS}</style></head><body>{''.join(h)}</body></html>")
    pages.append(str(f))
(OUT / "pages.json").write_text(json.dumps(pages))
print(len(pages), "pages")
