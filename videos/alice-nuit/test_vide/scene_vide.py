# Le vide : une lueur douce (le grand-père) qui révèle des objets de son époque, puis transmet sa lumière à une bougie
import bpy, bmesh, sys, math, os, random
from mathutils import Vector, noise
argv = sys.argv[sys.argv.index('--')+1:]
T = float(argv[0]); OUT = argv[1]; RES = int(argv[2]) if len(argv) > 2 else 960
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

def ease(u): u = max(0.0, min(1.0, u)); return u*u*(3 - 2*u)
def lin(t, a, b): return max(0.0, min(1.0, (t - a)/(b - a)))
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o
def mat(name, color, rough=0.6, emit=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = strength
    return m, m.node_tree, b
def bumpy(m, scale=40, strength=0.25, rough_range=(0.45, 0.85)):
    """usure : rugosité et relief variables (rien n'est parfaitement lisse)"""
    mm, nt, b = m
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 10
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = rough_range
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength
    nt.links.new(n.outputs['Fac'], r.inputs['Value']); nt.links.new(r.outputs['Result'], b.inputs['Roughness'])
    nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return mm

# ---------- TRAJECTOIRE DE LA LUEUR ----------
SHOES, LETTER, CANDLE = Vector((-0.55, 0.12, 0)), Vector((0.0, 0.05, 0)), Vector((0.55, 0.12, 0))
PATH = [(0.0, Vector((-1.0, 0.0, 0.42))), (2.6, SHOES + Vector((0.12, -0.12, 0.2))),
        (3.8, SHOES + Vector((0.05, -0.1, 0.2))), (5.4, LETTER + Vector((0.02, -0.12, 0.18))),
        (6.6, LETTER + Vector((-0.04, -0.1, 0.19))), (8.0, CANDLE + Vector((-0.04, -0.02, 0.2)))]
def glow_pos(t):
    for (ta, pa), (tb, pb) in zip(PATH, PATH[1:]):
        if t <= tb: return pa.lerp(pb, ease((t - ta)/(tb - ta)))
    return PATH[-1][1]
gp = glow_pos(T)
# petit flottement organique (bruit), jamais une ligne droite parfaite
gp = gp + Vector((noise.noise(Vector((T*0.7, 0, 0))), noise.noise(Vector((0, T*0.7, 3))), noise.noise(Vector((5, 0, T*0.9)))))*0.025
breath = 0.5 + 0.5*math.sin(T*2*math.pi/2.6)                  # respiration lente
appear = ease(lin(T, 0.3, 1.8)); fade = 1 - ease(lin(T, 8.6, 10.0))   # apparaît, puis s'efface dans la bougie
GLOW = appear*fade*(0.8 + 0.2*breath)
WARM = (1.0, 0.78, 0.5)

# ---------- LA LUEUR ----------
def glow_mat(name, strength, power):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader'); lw = nt.nodes.new('ShaderNodeLayerWeight'); pw = nt.nodes.new('ShaderNodeMath')
    pw.operation = 'POWER'; pw.inputs[1].default_value = power
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    em.inputs['Color'].default_value = (*WARM, 1); em.inputs['Strength'].default_value = strength
    nt.links.new(lw.outputs['Facing'], inv.inputs[1]); nt.links.new(inv.outputs[0], pw.inputs[0])
    nt.links.new(pw.outputs[0], mix.inputs['Fac']); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    return m
if GLOW > 0.01:
    for r, st, pw in ((0.009, 140*GLOW, 1.0), (0.04, 0.9*GLOW, 4.5)):   # petit cœur vif + halo doux ; le reste en post (bloom)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r*(1 + 0.06*breath), location=gp)
        o = smooth(bpy.context.object); o.data.materials.append(glow_mat('lueur', st, pw))
        o.visible_shadow = False
    L = bpy.data.lights.new('lueur', 'POINT'); L.energy = 3.2*GLOW; L.color = WARM; L.shadow_soft_size = 0.06
    lo = bpy.data.objects.new('lueur', L); S.collection.objects.link(lo); lo.location = gp

# ---------- SOL (presque noir : il n'existe que là où la lueur éclaire) ----------
bpy.ops.mesh.primitive_plane_add(size=12); floor = bpy.context.object
floor.data.materials.append(bumpy(mat('sol', (0.02, 0.017, 0.015), 0.8), scale=6, strength=0.08, rough_range=(0.6, 0.9)))

# ---------- VIEILLES CHAUSSURES (squelette + peau, comme le personnage) ----------
leather = bumpy(mat('cuir', (0.075, 0.035, 0.016), 0.5), scale=60, strength=0.35, rough_range=(0.55, 0.92))
sole_m = mat('semelle', (0.025, 0.02, 0.018), 0.7)[0]
def shoe(base, angle, scale=1.0):
    pts = {'talon': ((0, -0.11, 0.045), (0.042, 0.035)), 'milieu': ((0, 0.0, 0.04), (0.046, 0.034)),
           'avant': ((0, 0.08, 0.032), (0.045, 0.026)), 'bout': ((0, 0.125, 0.028), (0.036, 0.022)),
           'col': ((0, -0.085, 0.095), (0.038, 0.03)), 'langue': ((0, -0.02, 0.075), (0.03, 0.022))}
    names = list(pts); edges = [('talon', 'milieu'), ('milieu', 'avant'), ('avant', 'bout'), ('talon', 'col'), ('milieu', 'langue')]
    me = bpy.data.meshes.new('chaussure'); me.from_pydata([pts[n][0] for n in names], [(names.index(a), names.index(b)) for a, b in edges], [])
    o = bpy.data.objects.new('chaussure', me); S.collection.objects.link(o)
    sk = o.modifiers.new('skin', 'SKIN'); o.modifiers.new('sub', 'SUBSURF').levels = 2
    for i, n in enumerate(names): me.skin_vertices[0].data[i].radius = pts[n][1]
    me.skin_vertices[0].data[0].use_root = True
    dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    # usure : la peau s'affaisse un peu, irrégulière
    for v in me2.vertices:
        v.co.z += 0.004*noise.noise(v.co*25); v.co.x *= 1 + 0.06*noise.noise(v.co*9 + Vector((3, 1, 2)))
    o = bpy.data.objects.new('chaussure', me2); S.collection.objects.link(o); me2.materials.append(leather); smooth(o)
    # ouverture sombre + semelle
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.032, depth=0.01, location=(0, -0.08, 0.112)); op = bpy.context.object
    bpy.data.objects.remove(op)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.05, depth=0.012, location=(0, 0.005, 0.006)); so = bpy.context.object
    so.scale = (1.0, 2.75, 1); so.data.materials.append(sole_m); smooth(so); so.parent = o
    # lacets
    for k in range(4):
        y = -0.045 + k*0.028; z = 0.074 - k*0.008
        cu = bpy.data.curves.new('lacet', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0018
        sp = cu.splines.new('POLY'); sp.points.add(2)
        for p, c in zip(sp.points, [(-0.03, y, z - 0.008), (0, y + 0.004, z + 0.004), (0.03, y, z - 0.008)]): p.co = (*c, 1)
        lc = bpy.data.objects.new('lacet', cu); S.collection.objects.link(lc); cu.materials.append(mat('lacet', (0.25, 0.22, 0.18), 0.9)[0]); lc.parent = o
    o.scale = (scale,)*3; o.rotation_euler.z = angle; o.location = base
    return o
shoe(SHOES + Vector((-0.07, 0, 0)), math.radians(158)); s2 = shoe(SHOES + Vector((0.07, 0.02, 0)), math.radians(-160))
s2.rotation_euler.y = math.radians(7)   # une chaussure un peu affaissée sur le côté

# ---------- LETTRE MANUSCRITE ----------
bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=32, size=1); lt = bpy.context.object
lt.scale = (0.21, 0.297, 1); bpy.ops.object.transform_apply(scale=True)
for v in lt.data.vertices:   # papier un peu gondolé, coin relevé
    v.co.z = 0.004*math.sin(v.co.y*18) + 0.03*max(0.0, (v.co.x + v.co.y - 0.16))**2*40
lt.location = LETTER + Vector((0, 0, 0.006)); lt.rotation_euler.z = math.radians(-14)
sol_l = lt.modifiers.new('ep', 'SOLIDIFY'); sol_l.thickness = 0.001
m, nt, b = mat('lettre', (1, 1, 1), 0.75)
tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(os.path.join(HERE, 'lettre.png'))
nt.links.new(tex.outputs['Color'], b.inputs['Base Color']); lt.data.materials.append(m); smooth(lt)

# ---------- BOUGIE (s'allume quand la lueur la touche) ----------
wax = bumpy(mat('cire', (0.85, 0.8, 0.68), 0.45), scale=30, strength=0.15, rough_range=(0.35, 0.6))
m_w = wax.node_tree.nodes['Principled BSDF']; m_w.inputs['Subsurface Weight'].default_value = 0.4; m_w.inputs['Subsurface Scale'].default_value = 0.01
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.06, depth=0.012, location=CANDLE + Vector((0, 0, 0.006)))
dish = bpy.context.object; dish.data.materials.append(mat('etain', (0.35, 0.33, 0.3), 0.4)[0]); smooth(dish)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.026, depth=0.11, location=CANDLE + Vector((0, 0, 0.067)))
cdl = smooth(bpy.context.object); cdl.data.materials.append(wax)
random.seed(3)
for k in range(5):   # coulures de cire
    a = random.random()*6.28; h = 0.02 + random.random()*0.05
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=CANDLE + Vector((0.026*math.cos(a), 0.026*math.sin(a), 0.122 - h/2)))
    dr = smooth(bpy.context.object); dr.scale = (1, 1, h/0.012); dr.data.materials.append(wax)
cu = bpy.data.curves.new('meche', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0013
sp = cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co = (*(CANDLE + Vector((0, 0, 0.12))), 1); sp.points[1].co = (*(CANDLE + Vector((0.002, 0, 0.136))), 1)
wk = bpy.data.objects.new('meche', cu); S.collection.objects.link(wk); cu.materials.append(mat('meche', (0.02, 0.015, 0.01), 0.9)[0])
FLAME = ease(lin(T, 7.7, 8.5))
if FLAME > 0.01:
    fl = 1 + 0.12*noise.noise(Vector((T*9, 0, 0))) + 0.05*math.sin(T*23)            # vacillement
    sway = Vector((0.003*noise.noise(Vector((T*5, 1, 0))), 0, 0))
    fpos = CANDLE + Vector((0, 0, 0.152)) + sway
    for r, st, pw in ((0.007, 60*FLAME, 1.0), (0.016, 6*FLAME, 2.2)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r, location=fpos)
        f = smooth(bpy.context.object); f.scale = (1, 1, 2.6*fl*FLAME); f.data.materials.append(glow_mat('flamme', st, pw)); f.visible_shadow = False
    FL = bpy.data.lights.new('flamme', 'POINT'); FL.energy = 4.5*FLAME*fl; FL.color = (1.0, 0.62, 0.3); FL.shadow_soft_size = 0.01
    flo = bpy.data.objects.new('flamme', FL); S.collection.objects.link(flo); flo.location = fpos + Vector((0, 0, 0.01))

# ---------- POUSSIÈRES (visibles seulement près de la lumière) ----------
random.seed(11); dust = mat('poussiere', (0.5, 0.46, 0.4), 0.9)[0]
for k in range(28):
    base = Vector((random.uniform(-1.0, 0.9), random.uniform(-0.2, 0.25), random.uniform(0.05, 0.35)))
    p = base + Vector((noise.noise(base*3 + Vector((T*0.15, 0, 0))), noise.noise(base*3 + Vector((0, T*0.15, 7))), 0.4*T*0.03))*0.05
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.0016, location=p); bpy.context.object.data.materials.append(dust)

# ---------- MONDE, CAMÉRA, RENDU ----------
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0, 0, 0, 1)
cam = bpy.data.cameras.new('cam'); cam.lens = 55
co = bpy.data.objects.new('cam', cam); S.collection.objects.link(co); S.camera = co
jit = Vector((noise.noise(Vector((T*1.3, 9, 0))), 0, noise.noise(Vector((0, T*1.3, 4)))))*0.004     # caméra tenue à la main
lag = glow_pos(max(T - 0.6, 0.0)); fx = max(-0.62, min(0.5, lag.x))*0.9      # la caméra suit la lueur, en retard
co.location = Vector((fx + 0.05, -1.3, 0.34)) + jit
look = Vector((fx, 0.08, 0.07))
co.rotation_euler = (look - co.location).to_track_quat('-Z', 'Y').to_euler()
cam.dof.use_dof = True; cam.dof.focus_distance = (gp - co.location).length if GLOW > 0.05 else (CANDLE - co.location).length; cam.dof.aperture_fstop = 2.2
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = int(os.environ.get('SAMPLES', 48)); S.cycles.use_denoising = True
S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ.get('THREADS', 4))
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
S.render.resolution_x = RES; S.render.resolution_y = int(RES*9/16); S.render.filepath = OUT
bpy.ops.render.render(write_still=True)
