# Tête pilotée par un MODÈLE DE FORMES APPRIS (MakeHuman, données CC0)
# On ne déplace aucun point à la main : on règle des curseurs qui mélangent des déformations
# apprises sur de vrais visages.
import bpy, sys, json, gzip, math, os
import numpy as np
from mathutils import Vector
DATA = os.environ.get('MH_DATA', '/tmp/claude-0/s/313037314181/scratchpad/ext/mpfb2/src/mpfb/data')
argv = sys.argv[sys.argv.index('--')+1:]
PARAMS = json.loads(argv[0]); OUT = argv[1]; RES = int(argv[2]) if len(argv) > 2 else 450

# ---------- 1. maillage de base ----------
V = []; F = []; G = {}; g = None
for l in open(f'{DATA}/3dobjs/base.obj'):
    if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('g '): g = l.split()[1]
    elif l.startswith('f '):
        f = [int(t.split('/')[0]) - 1 for t in l.split()[1:]]
        G.setdefault(g, []).append(f)
V = np.array(V)

def target(name):
    d = np.zeros_like(V)
    with gzip.open(f'{DATA}/targets/{name}.target.gz', 'rt') as fh:
        for l in fh:
            if l[0].isdigit():
                i, x, y, z = l.split(); d[int(i)] = (float(x), float(y), float(z))
    return d

# ---------- 2. macros (âge, sexe, corpulence) -> mélange pondéré de cibles ----------
MAC = json.load(open(f'{DATA}/targets/macrodetails/macro.json'))['macrotargets']
def comps(name, v):
    out = []
    for p in MAC[name]['parts']:
        if p['lowest'] < v < p['highest']:
            t = (v - p['lowest']) / (p['highest'] - p['lowest'])
            if p['low']: out.append((p['low'], 1 - t))
            if p['high']: out.append((p['high'], t))
    return out
mac = dict(gender=0.5, age=0.5, muscle=0.5, weight=0.5, height=0.5)
mac.update({k: v for k, v in PARAMS.items() if k in mac})
c = {k: comps(k, v) for k, v in mac.items()}
stack = []
for race in ('african', 'asian', 'caucasian'):
    for a, wa in c['age']:
        for gg, wg in c['gender']:
            stack.append((f'macrodetails/{race}-{gg}-{a}', wa*wg/3))
for gg, wg in c['gender']:
    for a, wa in c['age']:
        for m, wm in c['muscle']:
            for w, ww in c['weight']:
                stack.append((f'macrodetails/universal-{gg}-{a}-{m}-{w}', wg*wa*wm*ww))
                for h, wh in c['height']:
                    stack.append((f'macrodetails/height/{gg}-{a}-{m}-{w}-{h}', wg*wa*wm*ww*wh))
# ---------- 3. curseurs de détail (visage) ----------
for name, w in PARAMS.get('details', {}).items():
    stack.append((name, w))
for name, w in stack:
    if w > 0.005: V += w * target(name)

# ---------- 4. construction Blender (décimètres, Y haut -> mètres, Z haut) ----------
P = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1) * 0.1
me = bpy.data.meshes.new('humain'); bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new('humain'); me.from_pydata(P.tolist(), [], G['body']); me.validate()
S = bpy.context.scene
body = bpy.data.objects.new('humain', me); S.collection.objects.link(body)
for p in me.polygons: p.use_smooth = True
body.modifiers.new('sub', 'SUBSURF').levels = 2

def mat(name, color, rough=0.5, sss=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (0.9, 0.35, 0.2); b.inputs['Subsurface Scale'].default_value = 0.008
    return m
me.materials.append(mat('peau', tuple(PARAMS.get('skin', (0.72, 0.47, 0.36))), rough=0.42, sss=0.3))

# yeux : centre/rayon tirés des repères du maillage
def sph(loc, r, m, scale=(1,1,1), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg//2, radius=r, location=loc)
    o = bpy.context.object; o.scale = scale; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o
WHITE = mat('blanc', (0.9, 0.88, 0.85), rough=0.15, coat=1); IRIS = mat('iris', tuple(PARAMS.get('iris', (0.12, 0.28, 0.18))), rough=0.2, coat=1)
PUP = mat('pupille', (0.003, 0.003, 0.003), rough=0.1, coat=1)
eyes = []
for side in ('l', 'r'):
    idx = sorted({i for f in G[f'helper-{side}-eye'] for i in f}); pts = P[idx]
    ctr = Vector(pts.mean(0)); r = float(np.linalg.norm(pts - pts.mean(0), axis=1).mean())
    eyes.append(ctr)
    sph(ctr, r*0.98, WHITE)
    look = Vector((0, -1, 0))
    sph(ctr + look*r*0.86, r*0.52, IRIS, scale=(1, 0.32, 1))
    sph(ctr + look*r*0.99, r*0.24, PUP, scale=(1, 0.25, 1))
EM = (eyes[0] + eyes[1]) / 2

# ---------- 5. décor + caméra (même cadrage pour toutes les têtes) ----------
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.10, 0.13, 0.16, 1)
def area(loc, e, size, col=(1,1,1)):
    bpy.ops.object.light_add(type='AREA', location=EM + Vector(loc)); l = bpy.context.object
    l.data.energy = e; l.data.size = size; l.data.color = col
    l.rotation_euler = (EM - l.location).to_track_quat('-Z', 'Y').to_euler()
area((-0.6, -0.8, 0.5), 22, 0.8, (1, 0.94, 0.86)); area((0.8, -0.6, 0.0), 4, 1.0, (0.8, 0.88, 1)); area((0.3, 0.8, 0.5), 25, 0.5)
cam = bpy.data.cameras.new('cam'); cam.lens = 85
co = bpy.data.objects.new('cam', cam); S.collection.objects.link(co); S.camera = co
tgt = EM + Vector((0, 0, -0.035))
co.location = tgt + Vector((0.2, -0.68, 0.04)) * PARAMS.get('dist', 1.0)
co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler()
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 96 if RES < 800 else 256; S.cycles.use_denoising = True
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
S.render.resolution_x = S.render.resolution_y = RES; S.render.filepath = OUT
bpy.ops.render.render(write_still=True)
