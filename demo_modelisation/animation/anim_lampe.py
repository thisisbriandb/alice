# « Cerveau » procédural de la lampe : intention -> cinématique inverse -> ressorts amortis
import math, json, sys, os, subprocess
from concurrent.futures import ThreadPoolExecutor
import bpy  # fournit mathutils
from mathutils import Vector, Quaternion
FPS, DUR = 24, 6.0
N = int(FPS*DUR)
POS = Vector((0.55, 0.32)); L1, L2 = 0.9, 0.8; P0z = 0.07 + 0.20
BR = 0.06

def ease(t): t = max(0, min(1, t)); return t*t*(3 - 2*t)
# trajectoire de la balle : (t_début, t_fin, départ, arrivée)
KEYS = [(0.0, 0.7, (-0.25, -0.18), (-0.25, -0.18)),
        (0.7, 1.9, (-0.25, -0.18), (0.15, -0.28)),
        (1.9, 2.9, (0.15, -0.28), (0.15, -0.28)),
        (2.9, 3.6, (0.15, -0.28), (-0.62, 0.05)),
        (3.6, 6.0, (-0.62, 0.05), (-0.62, 0.05))]
def ball_at(t):
    for a, b, p, q in KEYS:
        if a <= t <= b:
            u = ease((t - a)/(b - a)) if b > a else 1
            return Vector(p).lerp(Vector(q), u)
    return Vector(KEYS[-1][3])

def ik(T):
    """angles de la lampe pour que l'abat-jour vise le point T du bureau"""
    rel = T - POS
    yaw = math.atan2(-rel.y, -rel.x)
    r = rel.length
    hx, hz = -(r - 0.22), 0.92                       # où placer le col de l'abat-jour (plan local)
    dx, dz = hx, hz - P0z; d = min(math.hypot(dx, dz), L1 + L2 - 1e-3)
    a = (L1*L1 - L2*L2 + d*d)/(2*d); h = math.sqrt(max(L1*L1 - a*a, 0))
    ux, uz = dx/d, dz/d
    mx, mz = a*ux, P0z + a*uz
    c1 = (mx - h*uz, mz + h*ux); c2 = (mx + h*uz, mz - h*ux)
    p1 = max(c1, c2, key=lambda c: c[0])            # coude vers l'arrière
    a1 = math.atan2(p1[0], p1[1] - P0z)
    a2 = math.atan2(hz - p1[1], -(hx - p1[0]))
    tilt = math.atan2(0.22, hz - BR)                 # viser la balle depuis le col
    return dict(yaw=yaw, a1=a1, a2=a2, head_tilt=tilt)

# ressorts amortis : (pulsation, amortissement) — la tête réagit plus vite que le corps
SPR = dict(yaw=(5.5, 0.42), a1=(5.0, 0.5), a2=(5.0, 0.5), head_tilt=(10.0, 0.35))
MODE = sys.argv[1] if len(sys.argv) > 1 else 'ressorts'   # 'ressorts' ou 'brut'
state = {k: [v, 0.0] for k, v in ik(ball_at(0)).items()}
frames = []; prev = ball_at(0); rot = Quaternion()
SUB = 8; dt = 1/(FPS*SUB)
for f in range(N):
    t = f/FPS
    for s in range(SUB):
        tt = t + s*dt; goal = ik(ball_at(tt))
        for k, (w, z) in SPR.items():
            x, v = state[k]
            g = goal[k]
            if k == 'yaw': g = x + (g - x + math.pi) % (2*math.pi) - math.pi
            if MODE == 'brut': state[k] = [g, 0.0]; continue
            v += (w*w*(g - x) - 2*z*w*v)*dt; x += v*dt; state[k] = [x, v]
    b = ball_at(t); dv = b - prev
    if dv.length > 1e-6:
        axis = Vector((0, 0, 1)).cross(dv.to_3d()).normalized()
        rot = Quaternion(axis, dv.length/BR) @ rot
    prev = b
    frames.append(dict(P={k: state[k][0] for k in state} | dict(pos=tuple(POS)),
                       ball=tuple(b), ball_rot=tuple(rot), paper=(1.35, -0.05, 0.0015)))
OUTDIR = f'lampe_{MODE}'; os.makedirs(OUTDIR, exist_ok=True)
json.dump(frames, open(f'{OUTDIR}/courbes.json', 'w'))
RES = int(os.environ.get('RES', 540)); ONLY = os.environ.get('ONLY')
todo = [int(x) for x in ONLY.split(',')] if ONLY else range(N)
def render(i):
    out = f'{OUTDIR}/f{i:04d}.png'
    if os.path.exists(out): return
    subprocess.run([sys.executable, 'lampe.py', '--', 'anim', out, str(RES), json.dumps(frames[i])],
                   capture_output=True, env=os.environ | {'THREADS': '2'})
with ThreadPoolExecutor(int(os.environ.get('JOBS', 2))) as ex: list(ex.map(render, todo))
