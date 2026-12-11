"""Médias du film 16:9 (build169.py) à partir des captures 4K de capture16/ et de la vidéo de l'œil.
- a_<plan>.mp4 : l'écran d'Alice en 1920 px de large, barre de fenêtre « alice-agent.fr » collée au-dessus ;
- p_<plan>.mp4 : la découpe (même instant, même durée) de l'élément qui sort de l'écran ;
- oeil.mp4     : l'œil qui s'ouvre, accéléré (0,5 s), recadré pour ôter le glyphe blanc du bas.
Usage : python3 prep169.py   (barre.png est rendue par Chromium au premier passage)"""
import json, subprocess
from pathlib import Path
R = Path(__file__).parent
C, OUT = R / "capture16", R / "assets/video169"
OUT.mkdir(parents=True, exist_ok=True)
OEIL = Path("/root/.claude/uploads/ef1e36da-9921-5ac4-9c53-53a5a1719c81/673fac79-oeil.mp4")
BOX = json.loads((C / "boxes.json").read_text())
BOX["form_alice"] = json.loads((C / "ext/box.json").read_text())
K = 2.5     # px CSS de la capture -> px 4K
BARRE_H = 52


def zone(*cles, pad=14, bas=0, haut=0):
    bs = [BOX[c] for c in cles]
    x0 = min(b["x"] for b in bs) - pad; y0 = min(b["y"] for b in bs) - pad - haut
    x1 = max(b["x"] + b["width"] for b in bs) + pad; y1 = max(b["y"] + b["height"] for b in bs) + pad + bas
    return [round(x0, 1), round(y0, 1), round(x1 - x0, 1), round(y1 - y0, 1)]


# plan : source, morceaux [(début, fin, gel après)], zone découpée (px CSS)
PLANS = {
    "demande": ("chat", [(0.9, 4.0, 0)], zone("chat_input")),
    "reponse": ("chat", [(5.6, 9.1, 0)], zone("chat_offre1")),
    "offre": ("canvas", [(0.0, 2.6, 0)], zone("cv_titre", "cv_match", pad=22, bas=150)),
    "cv": ("canvas", [(0.45, 3.45, 0)], zone("cv_valider", "cv_pdf", "cv_lettre", pad=20, bas=-16)),
    "formulaire": ("extension", [(0.6, 3.6, 0)], zone("form_alice", pad=4)),
    "accord": ("canvas", [(3.7, 4.6, 1.5), (5.0, 5.6, 0)], zone("modale", pad=0)),
    "envoye": ("canvas", [(8.2, 11.2, 0)], zone("envoye", pad=40, haut=14)),
}


def morceaux(parts, crop=None):
    """filter_complex : chaque morceau découpé (et figé si demandé), puis mis bout à bout."""
    f, labels = [], []
    for k, (a, b, gel) in enumerate(parts):
        c = f"crop={crop[2] * K:.0f}:{crop[3] * K:.0f}:{crop[0] * K:.0f}:{crop[1] * K:.0f}," if crop else "scale=1920:1080:flags=lanczos,"
        g = f",tpad=stop_mode=clone:stop_duration={gel}" if gel else ""
        f.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,{c}fps=30{g}[m{k}]")
        labels.append(f"[m{k}]")
    f.append(f"{''.join(labels)}concat=n={len(parts)}:v=1:a=0[v]")
    return f


def enc(src, filt, dst, extra=()):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), *extra, "-filter_complex", ";".join(filt), "-map", "[v]",
                    "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-an", str(dst)], check=True)


barre = R / "assets/video169/barre.png"
if not barre.exists():
    fonts = R / "assets/fonts"
    html = (f'<html><head><style>@font-face{{font-family:G;src:url("file://{fonts}/Geist-Medium.woff2")}}*{{margin:0}}'
            f'body{{width:1920px;height:{BARRE_H}px;background:#EDECE8;display:flex;align-items:center;gap:11px;padding:0 22px;box-sizing:border-box}}'
            'i{width:16px;height:16px;border-radius:50%;background:#D6D4CE}b{margin:0 auto;font:500 19px G;color:#8a8984;background:#F7F6F3;'
            'padding:6px 90px;border-radius:10px;transform:translateX(-40px)}</style></head><body><i></i><i></i><i></i><b>alice-agent.fr</b></body></html>')
    (OUT / "barre.html").write_text(html)
    subprocess.run(["node", "-e", f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1920,height:{BARRE_H}}}}});
await p.goto('file://{OUT / "barre.html"}');await p.evaluate(()=>document.fonts.ready);await p.screenshot({{path:'{barre}'}});await b.close()}})()"""],
                   check=True, env={**__import__("os").environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()})
    (OUT / "barre.html").unlink()

# quand la découpe sort de l'écran, sa place reste vide dans la fenêtre (instant en s depuis le début du plan)
TROU = {"demande": 1.0, "formulaire": 1.5}
# (le formulaire : la pastille « Alice » du coin part aussi — on vide jusqu'au coin bas droit)
MARGE = {"demande": 4, "formulaire": 30}   # px CSS : l'ombre de l'élément part avec lui


def couleur_fond(src, t, crop):
    """Couleur de la page juste à gauche de la zone découpée (pour boucher le trou)."""
    from PIL import Image
    tmp = OUT / "_f.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(src), "-frames:v", "1", str(tmp)], check=True)
    px = Image.open(tmp).convert("RGB").getpixel((int((crop[0] - 40) * K), int((crop[1] + crop[3] / 2) * K)))
    tmp.unlink()
    return "0x%02X%02X%02X" % px


meta = {}
for nom, (src, parts, crop) in PLANS.items():
    f = morceaux(parts)
    f[-1] = f[-1].replace("[v]", "[c]")
    if nom in TROU:
        q, M = 1920 / 1536, MARGE[nom]
        col = couleur_fond(C / f"{src}.mp4", parts[0][0] + TROU[nom], crop)
        f.append(f"[c]drawbox=x={(crop[0] - M) * q:.0f}:y={(crop[1] - M) * q:.0f}:w={(1536 - crop[0] + M if nom == 'formulaire' else crop[2] + 2 * M) * q:.0f}:h={(864 - crop[1] + M if nom == 'formulaire' else crop[3] + 2 * M) * q:.0f}:color={col}:t=fill:enable='gte(t,{TROU[nom]})'[c]")
    f.append(f"[1:v]scale=1920:{BARRE_H}[b];[b][c]vstack=shortest=1[v]")
    enc(C / f"{src}.mp4", f, OUT / f"a_{nom}.mp4", extra=["-loop", "1", "-t", "20", "-i", str(barre)])
    enc(C / f"{src}.mp4", morceaux(parts, crop), OUT / f"p_{nom}.mp4")
    meta[nom] = {"zone": crop, "duree": round(sum(b - a + g for a, b, g in parts), 3)}
    print(nom, meta[nom])
meta["vasy"] = BOX["vasy"]
(OUT / "zones.json").write_text(json.dumps(meta, indent=1))

# l'œil : accéléré ×2,6, recadré (le glyphe blanc des premières images est en bas à gauche)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OEIL), "-vf", "crop=iw*0.86:ih*0.86:iw*0.1:0,scale=1920:1080:flags=lanczos,setpts=PTS/2.6,fps=30",
                "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-an", str(OUT / "oeil.mp4")], check=True)
print("ok")
