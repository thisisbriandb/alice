# Coucou : (1) interpolation linéaire brute  vs  (2) principes d'animation mis en formules
import math, json, sys, os, subprocess
from concurrent.futures import ThreadPoolExecutor
FPS, DUR = 24, 4.5; N = int(FPS*DUR); SUB = 10; dt = 1/(FPS*SUB)
MODE = sys.argv[1]
REST = dict(sh=8, el=8); UP = dict(sh=82, el=88)
T_RAISE, T_UP, T_WAVE_END, T_DOWN = 0.45, 1.05, 3.25, 3.95
def lin(t, a, b): return max(0.0, min(1.0, (t - a)/(b - a)))
def smooth(u): return u*u*(3 - 2*u)
def tri(x): return 2*abs(2*(x - math.floor(x + 0.5))) - 1     # onde triangle -1..1

def brut(t):
    u = lin(t, T_RAISE, T_UP) - lin(t, T_WAVE_END, T_DOWN)        # montée/descente linéaires
    pose = {k: REST[k] + (UP[k] - REST[k])*u for k in REST}
    pose['wave'] = 18*tri(1.6*(t - T_UP)) if T_UP < t < T_WAVE_END else 0.0
    return pose

class Spring:   # oscillateur amorti : inertie + dépassement
    def __init__(s, x, w, z): s.x, s.v, s.w, s.z = x, 0.0, w, z
    def step(s, goal, accel=0.0):
        s.v += (s.w*s.w*(goal - s.x) - 2*s.z*s.w*s.v - accel)*dt; s.x += s.v*dt; return s.x

if MODE == 'principes':
    sp = dict(sh=Spring(8, 10, 0.45), el=Spring(8, 11, 0.5), wr=Spring(0, 16, 0.32),
              lean=Spring(0, 6, 0.5), tilt=Spring(0, 7, 0.55), nod=Spring(0, 9, 0.6), larm=Spring(0, 7, 0.3))
    prev_vf = 0.0; prev_f = None
def principes(t):
    global prev_vf, prev_f
    up = smooth(lin(t, T_RAISE, T_UP)) - smooth(lin(t, T_WAVE_END, T_DOWN))   # accélération/décélération
    antic = math.sin(math.pi*lin(t, 0.22, T_RAISE + 0.05))                      # anticipation : petit recul avant
    goal_sh = REST['sh'] + (UP['sh'] - REST['sh'])*up - 10*antic
    goal_el = REST['el'] + (UP['el'] - REST['el'])*up + 6*antic
    amp = 18*lin(t, T_UP - 0.1, T_UP + 0.35)*(1 - lin(t, T_WAVE_END - 0.4, T_WAVE_END))
    wave = amp*math.sin(2*math.pi*1.6*(t - T_UP)) if t > T_UP - 0.1 else 0.0  # sinus = ralentit aux extrémités
    sh = sp['sh'].step(goal_sh); el = sp['el'].step(goal_el)
    f = sh + el + wave                                                         # angle de l'avant-bras
    vf = 0.0 if prev_f is None else (f - prev_f)/dt; af = (vf - prev_vf)/dt; prev_f, prev_vf = f, vf
    wr = sp['wr'].step(0.0, accel=2.2*af)                    # follow-through : la main traîne derrière l'avant-bras
    lean = sp['lean'].step(-3.5*up - 1.2*math.sin(2*math.pi*1.6*(t - T_UP) - 0.8)*amp/18 + 2*antic)   # contrepoids
    tilt = sp['tilt'].step(7*up + 2.0*math.sin(2*math.pi*1.6*(t - T_UP) - 1.4)*amp/18)               # tête qui accompagne
    nod = sp['nod'].step(5*antic - 3*up)                                       # regarde vers le bas puis relève
    larm = sp['larm'].step(-0.9*lean)                                          # bras gauche entraîné par le buste
    blink = max(0.0, 1 - abs(t - 1.7)/0.08) + max(0.0, 1 - abs(t - 3.75)/0.08)
    return dict(sh=sh, el=el, wave=wave, wr=wr, lean=lean, head_tilt=tilt, head_nod=nod, larm=larm, blink=min(blink, 1.0))

poses = []
for fr in range(N):
    for s in range(SUB):
        t = fr/FPS + s*dt
        p = brut(t) if MODE == 'brut' else principes(t)
    poses.append({k: round(v, 3) for k, v in p.items()})
OUT = f'perso_{MODE}'; os.makedirs(OUT, exist_ok=True)
json.dump(poses, open(f'{OUT}/courbes.json', 'w'))
def render(i):
    out = f'{OUT}/f{i:04d}.png'
    if os.path.exists(out): return
    subprocess.run([sys.executable, 'perso.py', '--', 'anim', out, os.environ.get('RES', '480'), json.dumps(poses[i])],
                   capture_output=True, env=os.environ | {'THREADS': '2'})
if not os.environ.get('DRY'):
    with ThreadPoolExecutor(int(os.environ.get('JOBS', 1))) as ex: list(ex.map(render, range(N)))
