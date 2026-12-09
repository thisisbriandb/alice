# texture de la lettre : écriture manuscrite simulée + tache d'encre (générée, jamais la même selon la graine)
import random, math, sys
from PIL import Image, ImageDraw, ImageFilter
random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
W, H = 1050, 1485
im = Image.new('RGB', (W, H), (226, 214, 188)); d = ImageDraw.Draw(im)
for _ in range(9000):   # grain du papier
    x, y = random.randrange(W), random.randrange(H); c = random.randint(200, 230)
    d.point((x, y), fill=(c, c - 12, c - 36))
INK = (28, 30, 58)
y = 170
d.line([(110, 120), (330, 118)], fill=INK, width=3)
while y < H - 220:
    x = 110 + (60 if random.random() < 0.15 else 0); end = W - 110 - random.randint(0, 260)
    while x < end:
        wl = random.randint(30, 110); pts = []
        for k in range(int(wl/2)):
            px = x + k*2; py = y + 9*math.sin(k*0.9 + random.random()*0.4) * (0.6 + 0.4*math.sin(k*0.23)) - (14 if random.random() < 0.03 else 0)
            pts.append((px, py))
        d.line(pts, fill=INK, width=3, joint='curve')
        x += wl + random.randint(14, 26)
    y += random.randint(54, 62)
d.line([(W - 420, H - 170), (W - 160, H - 185)], fill=INK, width=4)
stain = Image.new('L', (W, H), 0); ds = ImageDraw.Draw(stain)   # tache d'encre irrégulière
cx, cy = 690, 520
for _ in range(60):
    r = random.randint(8, 46); a = random.random()*6.28; rr = random.random()*40
    ds.ellipse([cx + rr*math.cos(a) - r, cy + rr*math.sin(a) - r, cx + rr*math.cos(a) + r, cy + rr*math.sin(a) + r], fill=255)
for _ in range(10):
    a = random.random()*6.28; L = random.randint(50, 110); r = random.randint(3, 8)
    ds.ellipse([cx + L*math.cos(a) - r, cy + L*math.sin(a) - r, cx + L*math.cos(a) + r, cy + L*math.sin(a) + r], fill=255)
stain = stain.filter(ImageFilter.GaussianBlur(2))
im.paste(Image.new('RGB', (W, H), (20, 22, 48)), (0, 0), stain)
im = im.filter(ImageFilter.GaussianBlur(0.6)); im.save(sys.argv[1])
