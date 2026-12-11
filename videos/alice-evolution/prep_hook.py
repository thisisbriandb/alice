"""Image du hook « l'évolution de l'homme » : la planche de T. H. Huxley, Evidence as to Man's Place in Nature (1863),
domaine public (Wikimedia Commons, File:Huxley - Mans Place in Nature.jpg). Posée sur du papier ancien, en large :
build.py la fait défiler de gauche (gibbon) à droite (l'homme). Usage : python3 prep_hook.py"""
from pathlib import Path
from PIL import Image, ImageChops, ImageFilter, ImageOps
import random
R = Path(__file__).parent
plaque = Image.open(R / "sources/huxley_1863.jpg").convert("L").crop((0, 0, 1103, 500))   # sans la légende anglaise
H = 1350
W = round(1103 * 1150 / 500) + 300
plaque = plaque.resize((W - 300, 1150), Image.LANCZOS)
papier = Image.new("RGB", (W, H), (236, 228, 210))
random.seed(3)
grain = Image.effect_noise((W, H), 14).filter(ImageFilter.GaussianBlur(1.2))
papier = ImageChops.multiply(papier, ImageOps.colorize(grain, (215, 205, 185), (255, 252, 244)))
encre = ImageOps.colorize(plaque, (38, 30, 24), (255, 255, 255))
fond = Image.new("RGB", (W, H), (255, 255, 255)); fond.paste(encre, (150, 110))
img = ImageChops.multiply(papier, fond)
# vignette douce
v = Image.new("L", (W, H), 0); m = Image.new("L", (W - 200, H - 200), 255)
v.paste(m, (100, 100)); v = v.filter(ImageFilter.GaussianBlur(120))
img = Image.composite(img, ImageChops.multiply(img, Image.new("RGB", (W, H), (150, 140, 125))), v)
img.save(R / "assets/jpg/hook_evolution.jpg", quality=90)
print(img.size)
