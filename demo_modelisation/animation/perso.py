# DÉMARCHE B (organique) : squelette + Skin modifier, visage placé sur la surface par raycast
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
VIEW = argv[0] if argv else 'hero'; OUT = argv[1] if len(argv) > 1 else 'B.png'
RES = int(argv[2]) if len(argv) > 2 else 900
import json, os
OV = dict(sh=80, el=100, wave=0, wr=0, lean=0, head_tilt=0, head_nod=0, blink=0, larm=0)
if len(argv) > 3: OV.update(json.loads(argv[3]))
rad = math.radians
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

def mat(name, color, rough=0.5, sss=0.0, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (0.9, 0.35, 0.2); b.inputs['Subsurface Scale'].default_value = 0.02
    return m
SKIN  = mat('peau', (0.80, 0.52, 0.38), rough=0.45, sss=0.25)
SHIRT = mat('pull', (0.95, 0.62, 0.08), rough=0.75)
PANTS = mat('pantalon', (0.10, 0.18, 0.38), rough=0.7)
SHOE  = mat('chaussure', (0.92, 0.92, 0.9), rough=0.4)
SOLE  = mat('semelle', (0.7, 0.12, 0.08), rough=0.5)
HAIR  = mat('cheveux', (0.09, 0.045, 0.022), rough=0.62)
WHITE = mat('blanc_oeil', (0.95, 0.95, 0.93), rough=0.15, coat=1.0)
IRIS  = mat('iris', (0.10, 0.35, 0.22), rough=0.2, coat=1.0)
PUPIL = mat('pupille', (0.005, 0.005, 0.005), rough=0.1, coat=1.0)
LIP   = mat('bouche', (0.35, 0.08, 0.07), rough=0.5)

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o

def obj_from_bm(name, bm, m=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    if m: me.materials.append(m)
    return smooth(o)

def apply_all(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    n = bpy.data.objects.new(o.name, me); S.collection.objects.link(n)
    bpy.data.objects.remove(o); return n

# ================= CORPS : squelette -> peau =================
# (nom, position, rayon x, rayon y)   personnage tourné vers -Y, hauteur ~1.25
J = {}
def j(n, p, rx, ry=None): J[n] = (Vector(p), rx, ry if ry else rx)
j('bassin',  (0, 0, 0.56), 0.105, 0.08)
j('ventre',  (0, 0, 0.68), 0.11, 0.085)
j('torse',   (0, 0, 0.80), 0.12, 0.085)
j('cou_b',   (0, 0, 0.89), 0.058)
j('cou_h',   (0, 0.01, 0.96), 0.052)
for s, side in ((-1, 'G'), (1, 'D')):
    j('epaule'+side, (s*0.145, 0, 0.855), 0.056)
    if side == 'D':   # bras droit piloté par des angles (cinématique directe)
        dirv = lambda th: Vector((math.sin(rad(th)), -0.06, -math.cos(rad(th)))).normalized()
        Sh = Vector((0.145, 0, 0.855))
        th_u = OV['sh']; th_f = OV['sh'] + OV['el'] + OV['wave']; th_h = th_f + OV['wr']
        E = Sh + dirv(th_u)*0.16; W = E + dirv(th_f)*0.165
        j('coude'+side, E, 0.044); j('poignet'+side, W, 0.034, 0.027)
        dn = dirv(th_h); palm = W + dn*0.05
        sp_ = Vector((-math.cos(rad(th_h)), 0.1, -math.sin(rad(th_h)))).normalized()
        if th_h < 60: sp_ = Vector((0, 1, 0))   # main baissée : orientation de repos
    else:
        la = rad(OV['larm'])
        j('coude'+side,  (-0.21 - 0.19*math.sin(la), 0.03, 0.67 + 0.0*la), 0.044)
        j('poignet'+side,(-0.235 - 0.34*math.sin(la), -0.01, 0.52 + 0.03*abs(math.sin(la))), 0.034, 0.027)
        palm = Vector((-0.243 - 0.39*math.sin(la), -0.016, 0.47)); dn = Vector((0, -0.08, -1)).normalized(); sp_ = Vector((0, 1, 0))
    j('paume'+side, palm, 0.04, 0.022)
    th = dn.cross(sp_).normalized() * (1 if side == 'D' else -1)   # côté pouce
    for k, o in enumerate((-0.019, 0.0, 0.019)):     # 3 doigts + pouce, style cartoon
        j(f'd{k}a'+side, palm + dn*0.027 + sp_*o*1.1, 0.013)
        j(f'd{k}b'+side, palm + dn*0.064 + sp_*o*1.4, 0.012)
    j('pouce_a'+side, palm + th*0.022 + sp_*-0.012 + dn*0.0, 0.012)
    j('pouce_b'+side, palm + th*0.034 + sp_*-0.028 + dn*0.022, 0.010)
    j('hanche'+side, (s*0.072, 0, 0.50), 0.07)
    j('genou'+side,  (s*0.08, -0.01, 0.29), 0.058)
    j('cheville'+side,(s*0.085, 0.01, 0.09), 0.052)
    j('talon'+side,  (s*0.088, 0.035, 0.045), 0.062, 0.055)
    j('orteil'+side, (s*0.095, -0.12, 0.042), 0.064, 0.045)
E = [('bassin','ventre'),('ventre','torse'),('torse','cou_b'),('cou_b','cou_h')]
for side in 'GD':
    E += [('torse','epaule'+side),('epaule'+side,'coude'+side),('coude'+side,'poignet'+side),('poignet'+side,'paume'+side),
          ('paume'+side,'pouce_a'+side),('pouce_a'+side,'pouce_b'+side),
          ('bassin','hanche'+side),('hanche'+side,'genou'+side),('genou'+side,'cheville'+side),
          ('cheville'+side,'talon'+side),('talon'+side,'orteil'+side)]
    for k in range(3): E += [('paume'+side, f'd{k}a'+side), (f'd{k}a'+side, f'd{k}b'+side)]
PIV = Vector((0, 0, 0.56)); LEAN = Matrix.Rotation(rad(OV['lean']), 4, 'Y')
LOWER = ('hanche', 'genou', 'cheville', 'talon', 'orteil', 'bassin')
for n in J:
    if not n.startswith(LOWER):
        p, rx, ry = J[n]; J[n] = (PIV + LEAN @ (p - PIV), rx, ry)
names = list(J)
me = bpy.data.meshes.new('corps')
me.from_pydata([J[n][0] for n in names], [(names.index(a), names.index(b)) for a, b in E], [])
body = bpy.data.objects.new('corps', me); S.collection.objects.link(body)
sk = body.modifiers.new('skin', 'SKIN'); sk.use_smooth_shade = True; sk.branch_smoothing = 0.6
for i, n in enumerate(names):
    me.skin_vertices[0].data[i].radius = (J[n][1], J[n][2])
me.skin_vertices[0].data[names.index('bassin')].use_root = True
body.modifiers.new('sub', 'SUBSURF').levels = 2
body = apply_all(body); smooth(body)
# matériaux par zone (vêtements)
for m in (SKIN, SHIRT, PANTS, SHOE, SOLE): body.data.materials.append(m)
def forearm(c):
    for side in 'GD':
        e, w = J['coude'+side][0], J['poignet'+side][0]; d = w - e
        t = (c - e).dot(d) / d.length_squared
        if t > 0.45 and (c - (e + d*min(t, 1))).length < 0.1: return True
    return False
for p in body.data.polygons:
    c = p.center; ax = abs(c.x)
    if c.z < 0.125 and ax > 0.03:      p.material_index = 3 if c.z > 0.03 else 4   # chaussures / semelle
    elif c.z < 0.555 and ax < 0.17:    p.material_index = 2                          # pantalon
    elif forearm(c):                   p.material_index = 0                          # avant-bras + mains
    elif c.z < 0.555:                  p.material_index = 0
    elif c.z > 0.92:                   p.material_index = 0                          # cou
    else:                              p.material_index = 1                          # pull

bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.014, location=(0, 0, 0.555), major_segments=64)
belt = bpy.context.object; belt.scale = (1.06, 0.86, 1); belt.data.materials.append(PANTS); smooth(belt)
# ================= TÊTE : sphère déformée par des fonctions =================
HC = Vector((0, 0, 1.135)); HR = 0.2
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=48, radius=1.0)
for v in bm.verts:
    x, y, z = v.co
    x *= 0.92; y *= 0.95; z *= 1.02
    if z < 0: x *= 1 - 0.18*(-z)**1.5; y *= 1 - 0.08*(-z)          # mâchoire plus étroite
    # joues
    for s in (-1, 1):
        d = (Vector((x, y, z)) - Vector((s*0.5, -0.72, -0.3))).length
        g = math.exp(-(d/0.3)**2) * 0.06
        x += s*g*0.5; y -= g
    # arcade/front légèrement aplati
    if y < -0.6 and z > 0.35: y *= 0.97
    v.co = Vector((x, y, z))*HR + HC
head = obj_from_bm('tete', bm, SKIN)
sub = head.modifiers.new('sub', 'SUBSURF'); sub.levels = 1
head = apply_all(head); smooth(head)
dg = bpy.context.evaluated_depsgraph_get()
bvh = BVHTree.FromObject(head, dg)
def on_head(dirv, push=0.0):
    """point de la surface de la tête dans la direction dirv (depuis le centre)"""
    d = Vector(dirv).normalized(); o = HC + d*0.5
    hit, nrm, _, _ = bvh.ray_cast(o, -d)
    return hit + nrm*push, nrm
def sph(name, loc, r, m, scale=(1,1,1), rot=None, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg//2, radius=r, location=loc)
    o = bpy.context.object; o.scale = scale
    if rot is not None: o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = rot
    o.data.materials.append(m); return smooth(o)

# ---- yeux ----
for s in (-1, 1):
    p, n = on_head((s*0.36, -1, 0.18))
    c = p - n*0.012
    q = Vector((0, 0, 1)).rotation_difference(Vector((s*0.12, -1, 0.02)))
    sph('oeil', c, 0.036, WHITE, seg=48)
    look = Vector((s*0.12, -1, 0.02)).normalized()
    sph('iris', c + look*0.031, 0.021, IRIS, scale=(1, 1, 0.35), rot=q)
    sph('pupille', c + look*0.0365, 0.010, PUPIL, scale=(1, 1, 0.3), rot=q)
    # paupière supérieure : demi-sphère peau
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=0.0385)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.012], context='VERTS')
    lid = obj_from_bm('paupiere', bm, SKIN); lid.location = c
    lid.rotation_euler = (math.radians(-28 + 95*OV['blink']), 0, 0)
    so = lid.modifiers.new('ep', 'SOLIDIFY'); so.thickness = 0.003
    # sourcil
    pts = [on_head((s*(0.2 + 0.2*t), -1, 0.40 + 0.06*math.sin(t*math.pi)), push=0.006)[0] for t in [i/8 for i in range(9)]]
    cu = bpy.data.curves.new('sourcil', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0065; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for pt, q2 in zip(sp.points, pts): pt.co = (*q2, 1)
    o = bpy.data.objects.new('sourcil', cu); S.collection.objects.link(o); cu.materials.append(HAIR)
    o.scale = (1, 1, 1)
# ---- nez ----
p, n = on_head((0, -1, -0.05))
sph('nez', p + n*0.002, 0.03, SKIN, scale=(1.1, 0.9, 0.85))
# ---- bouche : arc souriant posé sur la peau ----
pts = [on_head((0.22*(t-0.5)*2, -1, -0.38 + 0.12*((t-0.5)*2)**2), push=0.002)[0] for t in [i/14 for i in range(15)]]
cu = bpy.data.curves.new('bouche', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.006; cu.bevel_resolution = 3
sp = cu.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.use_endpoint_u = True; sp.order_u = 4
for pt, q2 in zip(sp.points, pts): pt.co = (*q2, 1)
o = bpy.data.objects.new('bouche', cu); S.collection.objects.link(o); cu.materials.append(LIP)
# ---- oreilles ----
for s in (-1, 1):
    p, n = on_head((s, 0.05, 0.0))
    sph('oreille', p + n*0.005, 0.045, SKIN, scale=(0.35, 0.75, 1.0))
# ---- cheveux : metaballs orientées selon le sens de la coiffure ----
mb = bpy.data.metaballs.new('cheveux'); mb.resolution = 0.01; mb.render_resolution = 0.005; mb.threshold = 0.35
crown = Vector((0.0, 0.35, 0.95)).normalized()          # épi, légèrement en arrière
def hairline(d):
    ang = math.atan2(d.x, -d.y); t = (1 - math.cos(ang)) / 2
    return 0.74*(1-t) - 0.62*t + 0.2*math.sin(t*math.pi)
import random; random.seed(3)
NPT = 700; GA = math.pi*(3 - math.sqrt(5))
for i in range(NPT):
    zz = 1 - 2*(i + 0.5)/NPT; rr = math.sqrt(1 - zz*zz)
    d = Vector((rr*math.cos(GA*i), rr*math.sin(GA*i), zz))
    if d.z < hairline(d): continue
    p, n = on_head(d, push=0.012)
    flow = (d - crown*(d.dot(crown))).normalized() if (d - crown).length > 0.05 else Vector((0, -1, 0))
    flow = (flow - n*flow.dot(n)).normalized()
    el = mb.elements.new(type='ELLIPSOID'); el.co = p + flow*0.012 + n*0.004*random.random(); el.radius = 0.06
    el.size_x, el.size_y, el.size_z = 1.0, 0.6, 0.3 + 0.08*random.random()
    el.rotation = Matrix((flow, n.cross(flow), n)).transposed().to_quaternion()
for k in range(5):   # mèches de frange (plus courtes) qui retombent sur le front
    x = -0.42 + 0.21*k + 0.03*random.random()
    p, n = on_head((x, -1, 0.84 - 0.1*abs(x)), push=0.01)
    flow = (Vector((x*0.6, -0.25, -1)) - n*Vector((x*0.6, -0.25, -1)).dot(n)).normalized()
    el = mb.elements.new(type='ELLIPSOID'); el.co = p + flow*0.008; el.radius = 0.05
    el.size_x, el.size_y, el.size_z = 0.95, 0.55, 0.3
    el.rotation = Matrix((flow, n.cross(flow), n)).transposed().to_quaternion()
hair = bpy.data.objects.new('cheveux', mb); S.collection.objects.link(hair); mb.materials.append(HAIR)
hair = apply_all(hair); smooth(hair)
NECK = Vector((0, 0, 0.95))
MH = Matrix.Translation(PIV) @ LEAN @ Matrix.Translation(-PIV) @ Matrix.Translation(NECK) @ \
     Matrix.Rotation(rad(OV['head_tilt']), 4, 'Y') @ Matrix.Rotation(rad(OV['head_nod']), 4, 'X') @ Matrix.Translation(-NECK)
for o in list(S.objects):
    if o.name not in (body.name, belt.name): o.matrix_world = MH @ o.matrix_world
# ================= DÉCOR =================
bm = bmesh.new()   # cyclo (fond courbe)
prof = [(0, -6), (0, 1.0)] + [(1 - math.cos(a), 1.0 + math.sin(a)) for a in [i*math.pi/2/10 for i in range(1, 11)]] + [(4, 2.0)]
cols = []
for X in (-15, 15):
    cols.append([bm.verts.new((X, y, z)) for z, y in prof])
for i in range(len(prof)-1):
    bm.faces.new((cols[0][i], cols[1][i], cols[1][i+1], cols[0][i+1]))
cyc = obj_from_bm('cyclo', bm, mat('fond', (0.38, 0.5, 0.58), rough=0.9))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.05, 0.06, 0.07, 1)
def area(loc, energy, size, color=(1,1,1), tgt=(0,0,0.7)):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object
    l.data.energy = energy; l.data.size = size; l.data.color = color
    l.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area((-1.5, -2.0, 2.2), 90, 1.6, (1.0, 0.93, 0.85))   # key
area((2.0, -1.5, 1.2), 18, 2.5, (0.8, 0.88, 1.0))      # fill
area((0.6, 1.8, 2.0), 90, 1.0, (1.0, 1.0, 1.0))       # rim

VIEWS = {'hero': ((0.9, -3.0, 1.15), (0, 0, 0.66), 50),
         'anim': ((0.75, -2.6, 1.05), (0.04, 0, 0.7), 46),
         'face': ((0, -3.2, 0.7), (0, 0, 0.66), 50),
         'profil': ((3.2, 0, 0.7), (0, 0, 0.66), 50),
         'dos': ((-0.5, 3.2, 0.9), (0, 0, 0.66), 50),
         'tete': ((0.35, -1.0, 1.2), (0.03, 0, 1.12), 55),
         'main': ((0.75, -0.8, 1.15), (0.33, 0, 1.0), 60)}
loc, tgt, lens = VIEWS[VIEW]
if VIEW == 'dos': cyc.hide_render = True
cam = bpy.data.cameras.new('cam'); cam.lens = lens
co = bpy.data.objects.new('cam', cam); S.collection.objects.link(co); S.camera = co
co.location = loc; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'
S.cycles.samples = int(os.environ.get('SAMPLES', 256 if RES >= 800 else 48))
S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ.get('THREADS', 4)); S.cycles.use_denoising = True
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
S.render.resolution_x = RES; S.render.resolution_y = RES; S.render.filepath = OUT
bpy.ops.render.render(write_still=True)
