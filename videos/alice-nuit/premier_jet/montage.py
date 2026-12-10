# montage du premier jet : plans fixes + lent mouvement, grain, sous-titres mot à mot calés sur la voix
import json, subprocess, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1350, 24
T = json.load(open('out/timeline.json'))
FIN_VOIX = T['lignes'][-1]['end']
CARTON = FIN_VOIX + 1.6          # le carton « Alice » arrive après le dernier mot
TOTAL = CARTON + 5.0
F = 'fonts/package/files/cormorant-garamond-latin-'
f_reg = ImageFont.truetype(F + '500-normal.woff', 58)
f_ita = ImageFont.truetype(F + '500-italic.woff', 62)
f_logo = ImageFont.truetype(F + '500-normal.woff', 130)
f_url = ImageFont.truetype(F + '400-normal.woff', 40)
CREME, VERT = (236, 230, 216), (120, 205, 165)   # vert clair dérivé de #006045, lisible sur noir

# --- découpe : chaque plan commence un peu avant sa première phrase
debuts = {}
for l in T['lignes']: debuts.setdefault(l['plan'], l['start'])
plans = sorted(debuts)
cuts = [(p, 0.0 if p == 1 else debuts[p] - 0.35) for p in plans]
def plan_at(t):
    cur = cuts[0]
    for c in cuts:
        if t >= c[1]: cur = c
    return cur
fin_plan = {p: (cuts[i + 1][1] if i + 1 < len(cuts) else CARTON) for i, (p, _) in enumerate(cuts)}

# --- images, étalonnage commun (N&B sauf le dernier plan, où seul le vert reste)
def prep(n):
    im = Image.open(f'img/p{n:02d}.png').convert('RGB')
    s = max(W / im.width, H / im.height) * 1.12
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    g = a @ np.array([.299, .587, .114], np.float32)
    g = np.clip((g - 0.03) / 0.97, 0, 1) ** 1.08          # noirs profonds
    if n == 17:
        vert = np.clip((a[..., 1] - np.maximum(a[..., 0], a[..., 2])) * 3, 0, 1)[..., None]
        out = g[..., None] * (1 - vert) + a * vert
    else:
        out = np.repeat(g[..., None], 3, 2) * np.array([1.0, 0.985, 0.955], np.float32)  # léger ton papier
    return out
IMGS = {p: prep(p) for p in plans}
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIGN = (1 - 0.32 * np.clip((yy - H * .55) / (H * .45), 0, 1) ** 1.5)[..., None] * (1 - 0.55 * (((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .75)) ** 2))[..., None].clip(0, 1)
rng = np.random.default_rng(7)

def cadre(p, t):
    a = IMGS[p]; t0, t1 = dict(cuts)[p], fin_plan[p]
    u = (t - t0) / max(t1 - t0, 1e-3)
    z = 1.0 + 0.07 * u                                    # poussée lente
    dx = (0.5 + (0.06 if p % 2 else -0.06) * (u - .5))
    h, w = a.shape[:2]; cw, ch = w / z / 1.12, h / z / 1.12
    x0 = (w - cw) * dx; y0 = (h - ch) * 0.5
    crop = Image.fromarray((a[int(y0):int(y0 + ch), int(x0):int(x0 + cw)] * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    return np.asarray(crop).astype(np.float32) / 255

def mots_visibles(t):
    for i, l in enumerate(T['lignes']):
        fin = l['end'] + 0.45
        nxt = T['lignes'][i + 1]['start'] if i + 1 < len(T['lignes']) else 1e9
        if l['mots'][0]['t'] - 0.05 <= t < min(fin, nxt - 0.05):
            return l, max(0, min(1, (min(fin, nxt - 0.05) - t) / 0.3))
    return None, 0

def texte(img, l, alpha_ligne, t):
    d = ImageDraw.Draw(img, 'RGBA')
    toks = []
    for m in l['mots']:
        emph = m['w'].count('*') >= 2
        toks.append((m['w'].replace('*', ''), emph, m['t']))
    # retour à la ligne
    lignes, cur, larg = [], [], 0
    for tok in toks:
        f = f_ita if tok[1] else f_reg
        lw = d.textlength(tok[0] + ' ', font=f)
        if cur and larg + lw > 880: lignes.append(cur); cur, larg = [], 0
        cur.append((tok, lw)); larg += lw
    lignes.append(cur)
    y = H - 300 - 74 * (len(lignes) - 1)
    for li in lignes:
        tot = sum(lw for _, lw in li) - d.textlength(' ', font=f_reg)
        x = (W - tot) / 2
        for (w, emph, tm), lw in li:
            a = max(0, min(1, (t - tm + 0.04) / 0.18)) * alpha_ligne
            if a > 0:
                f = f_ita if emph else f_reg; c = VERT if emph else CREME
                d.text((x + 2, y + 2), w, font=f, fill=(0, 0, 0, int(140 * a)))
                d.text((x, y), w, font=f, fill=c + (int(255 * a),))
            x += lw
        y += 74

def frame(i):
    t = i / FPS
    if t < CARTON:
        p, _ = plan_at(t)
        a = cadre(p, t)
        if p == 16 and t > fin_plan[16] - 0.6:       # le métro « éclaire » vers le dernier plan
            k = (t - (fin_plan[16] - 0.6)) / 0.6; a = a * (1 - k) + k
        if p == 17 and t < dict(cuts)[17] + 0.8:
            k = (t - dict(cuts)[17]) / 0.8; a = a * k + (1 - k)
        if t < 1.0: a = a * (t / 1.0)
        if t > CARTON - 1.4: a = a * max(0, (CARTON - t) / 1.4)
        a = a * VIGN
    else:
        a = np.zeros((H, W, 3), np.float32)
    a = a * (1 + 0.012 * np.sin(t * 23.0))                    # léger papillonnement de projecteur
    g = rng.normal(0, 0.055, (H // 2, W // 2)).astype(np.float32)
    g = np.asarray(Image.fromarray(((g + .5) * 255).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255 - .5
    a = np.clip(a + g[..., None] * (0.6 + 0.4 * (1 - a)), 0, 1)
    img = Image.fromarray((a * 255).astype(np.uint8))
    l, al = mots_visibles(t)
    if l: texte(img, l, al, t)
    if t >= CARTON:
        d = ImageDraw.Draw(img, 'RGBA'); k = min(1, (t - CARTON) / 1.2)
        w = d.textlength('Alice', font=f_logo); d.text(((W - w) / 2, H / 2 - 110), 'Alice', font=f_logo, fill=CREME + (int(255 * k),))
        k2 = min(1, max(0, (t - CARTON - 1.0) / 1.0))
        w = d.textlength('alice-agent.fr', font=f_url); d.text(((W - w) / 2, H / 2 + 60), 'alice-agent.fr', font=f_url, fill=VERT + (int(255 * k2),))
    return img

if __name__ == '__main__':
    if len(sys.argv) > 1:
        for s in sys.argv[1:]: frame(int(float(s) * FPS)).save(f'out/f_{s}.png')
        sys.exit()
    N = int(TOTAL * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', 'out/mix.wav', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', 'out/alice_nuit_premier_jet.mp4'], stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(frame(i).tobytes())
        if i % 240 == 0: print(i, '/', N, flush=True)
    ff.stdin.close(); ff.wait()
