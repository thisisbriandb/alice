import os, sys, subprocess
from concurrent.futures import ThreadPoolExecutor
FPS, DUR = 12, 10.5; N = int(FPS*DUR); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
def job(i):
    raw = f'{OUT}/r{i:04d}.png'; fin = f'{OUT}/f{i:04d}.png'
    if not os.path.exists(raw):
        subprocess.run([sys.executable, 'scene_vide.py', '--', str(i/FPS), raw, os.environ.get('RES', '854')], capture_output=True,
                       env=os.environ | {'THREADS': '2'})
    import bloom; bloom.bloom(raw, fin, seed=i)
with ThreadPoolExecutor(2) as ex: list(ex.map(job, range(N)))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{OUT}/f%04d.png', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2',
                '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', f'{OUT}.mp4'], check=True)
print('ok', N)
