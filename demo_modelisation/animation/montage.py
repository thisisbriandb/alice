# côte à côte + titres, puis encodage mp4
import sys, os, glob, subprocess
from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
S = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
left, right, out = sys.argv[1], sys.argv[2], sys.argv[3]
lt, ls, rt, rs = sys.argv[4:8]
L = sorted(glob.glob(f'{left}/f*.png')); R = sorted(glob.glob(f'{right}/f*.png')); n = min(len(L), len(R))
tmp = out + '_frames'; os.makedirs(tmp, exist_ok=True)
for i in range(n):
    a, b = Image.open(L[i]).convert('RGB'), Image.open(R[i]).convert('RGB'); W, H = a.size
    g = Image.new('RGB', (2*W + 12, H + 74), (18, 18, 20)); d = ImageDraw.Draw(g)
    g.paste(a, (0, 74)); g.paste(b, (W + 12, 74))
    for x, t, s in ((0, lt, ls), (W + 12, rt, rs)):
        d.text((x + 14, 10), t, fill=(240, 240, 240), font=F(22)); d.text((x + 14, 42), s, fill=(165, 190, 220), font=S(16))
    d.text((2*W - 60, H + 74 - 28), f'{i/24:4.1f}s', fill=(220, 220, 220), font=S(16))
    g.save(f'{tmp}/{i:04d}.png')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', f'{tmp}/%04d.png',
                '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', out + '.mp4'], check=True)
print(n, 'images ->', out + '.mp4')
