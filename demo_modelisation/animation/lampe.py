# DÉMARCHE B : paramétrique + vérification par rendus multi-angles
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
VIEW = argv[0] if argv else 'hero'
OUT = argv[1] if len(argv) > 1 else 'B.png'
RES = int(argv[2]) if len(argv) > 2 else 900
import json, os
OV = json.loads(argv[3]) if len(argv) > 3 else {}

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
C = bpy.data.collections.new('lamp'); S.collection.children.link(C)

# ---------- PARAMÈTRES ----------
P = dict(
    base_r=0.42, base_h=0.07,
    shoulder_h=0.20,
    L1=0.9, a1=math.radians(12),   # bras inférieur : inclinaison vs verticale (vers +x)
    L2=0.8, a2=math.radians(8),   # bras supérieur : élévation vers -x
    head_tilt=math.radians(15),     # abat-jour : angle depuis la verticale basse
    rod_gap=0.035, rod_r=0.011,
    pos=(0.55, 0.32), yaw=math.radians(35),
)
P.update(OV.get('P', {}))
ROOT = Matrix.Translation((*P['pos'], 0)) @ Matrix.Rotation(P['yaw'], 4, 'Z')

# ---------- MATÉRIAUX ----------
def mat(name, color, metal=0.0, rough=0.4, emit=None, strength=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    return m
M_PAINT = mat('peinture', (0.55, 0.05, 0.03), rough=0.32, coat=0.6)
M_INNER = mat('interieur', (0.9, 0.88, 0.82), rough=0.5)
M_CHROME = mat('chrome', (0.9, 0.9, 0.9), metal=1.0, rough=0.12)
M_STEEL = mat('acier', (0.6, 0.6, 0.62), metal=1.0, rough=0.35)
M_BLACK = mat('noir', (0.02, 0.02, 0.02), rough=0.55)
M_BULB = mat('ampoule', (1, 1, 1), emit=(1.0, 0.85, 0.6), strength=25)

def wood():
    m = bpy.data.materials.new('bois'); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1, 12, 1)
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3; n.inputs['Detail'].default_value = 8
    n.inputs['Distortion'].default_value = 2.5
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color = (0.13, 0.06, 0.025, 1); r.color_ramp.elements[1].color = (0.32, 0.17, 0.08, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
    nt.links.new(n.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.45
    return m

# ---------- OUTILS ----------
def link(o): 
    for c in o.users_collection: c.objects.unlink(o)
    C.objects.link(o); return o

def smooth(o, bevel=None, segs=3):
    for p in o.data.polygons: p.use_smooth = True
    if bevel:
        m = o.modifiers.new('bev', 'BEVEL'); m.width = bevel; m.segments = segs; m.limit_method = 'ANGLE'
    o.modifiers.new('wn', 'WEIGHTED_NORMAL').keep_sharp = True
    return o

def cyl_between(a, b, r, m, verts=32, bevel=None):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(a+b)/2)
    o = bpy.context.object
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0,0,1)).rotation_difference(d)
    o.data.materials.append(m); return link(smooth(o, bevel))

def lathe(name, prof, m, steps=96, axis_mat=Matrix(), extra_mat=None):
    """profil [(r,z),...] tourné autour de Z"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i+1])) for i in range(len(vs)-1)]
    bmesh.ops.spin(bm, geom=vs+es, cent=(0,0,0), axis=(0,0,1), angle=2*math.pi, steps=steps, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C.objects.link(o)
    o.matrix_world = axis_mat; me.materials.append(m)
    if extra_mat: me.materials.append(extra_mat)
    for p in me.polygons: p.use_smooth = True
    return o

def hinge(center, r, width, m=M_CHROME):
    c = Vector(center)
    cyl_between(c - Vector((0, width/2, 0)), c + Vector((0, width/2, 0)), r, m, bevel=0.004)
    for s in (-1, 1):   # molettes de serrage
        cyl_between(c + Vector((0, s*width/2, 0)), c + Vector((0, s*(width/2+0.025), 0)), r*0.75, M_BLACK, bevel=0.003)

def curve(name, pts, depth, m, res=4):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = depth; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts)-1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    sp.use_endpoint_u = True; sp.order_u = 4
    o = bpy.data.objects.new(name, cu); C.objects.link(o); cu.materials.append(m); return o

def spring(a, b, coil_r, wire_r, turns, m=M_STEEL):
    a, b = Vector(a), Vector(b); d = b - a
    q = Vector((0,0,1)).rotation_difference(d); n = int(turns*24)
    pts = []
    for i in range(n+1):
        t = i/n; ang = t*turns*2*math.pi
        pts.append(a + q @ Vector((coil_r*math.cos(ang), coil_r*math.sin(ang), d.length*t)))
    pts = [a] + pts + [b]   # crochets aux extrémités
    return curve('ressort', pts, wire_r, m, res=2)

# ---------- CINÉMATIQUE : les positions se déduisent des angles ----------
P0 = Vector((0, 0, P['base_h'] + P['shoulder_h']))
u1 = Vector((math.sin(P['a1']), 0, math.cos(P['a1'])))
P1 = P0 + P['L1']*u1
u2 = Vector((-math.cos(P['a2']), 0, math.sin(P['a2'])))
P2 = P1 + P['L2']*u2
d_head = Vector((-math.sin(P['head_tilt']), 0, -math.cos(P['head_tilt'])))

# ---------- SOCLE ----------
lathe('socle', [(0,0),(P['base_r']-0.01,0),(P['base_r'],0.008),(P['base_r'],0.03),
                (P['base_r']-0.03,P['base_h']-0.005),(P['base_r']-0.05,P['base_h']),(0,P['base_h'])], M_PAINT)
for i in range(4):   # patins
    ang = i*math.pi/2 + math.pi/4
    cyl_between((0.3*math.cos(ang), 0.3*math.sin(ang), -0.004), (0.3*math.cos(ang), 0.3*math.sin(ang), 0.001), 0.03, M_BLACK)
# tourelle + chape
cyl_between((0,0,P['base_h']-0.01), (0,0,P['base_h']+0.06), 0.06, M_CHROME, bevel=0.005)
for s in (-1, 1):
    cyl_between((0, s*(P['rod_gap']+0.012), P['base_h']+0.05), (0, s*(P['rod_gap']+0.012), P0.z), 0.012, M_PAINT, bevel=0.003)
hinge(P0, 0.022, 2*P['rod_gap']+0.05)

# ---------- BRAS (tiges doubles) ----------
for s in (-1, 1):
    off = Vector((0, s*P['rod_gap'], 0))
    cyl_between(P0+off, P1+off, P['rod_r'], M_PAINT, bevel=0.002)
    cyl_between(P1+off - u2*0.05, P2+off, P['rod_r'], M_PAINT, bevel=0.002)
hinge(P1, 0.022, 2*P['rod_gap']+0.05)
hinge(P2, 0.02, 2*P['rod_gap']+0.04)

# ressorts d'équilibrage, de part et d'autre du bras inférieur
side = Vector((0, P['rod_gap']+0.04, 0))
for s in (-1, 1):
    a = Vector((0.07, 0, P['base_h']+0.04)) + s*side
    b = P0 + u1*0.55 + s*side
    spring(a + (b-a).normalized()*0.04, b - (b-a).normalized()*0.04, 0.012, 0.0022, 22)
    curve('crochet', [a, a + (b-a).normalized()*0.04], 0.002, M_STEEL)

# axes d'ancrage des ressorts (bas : sur la tourelle, haut : traverse du bras)
lo_pin = Vector((0.07, 0, P['base_h']+0.04)); hi_pin = P0 + u1*0.55
cyl_between(lo_pin - side*1.15, lo_pin + side*1.15, 0.007, M_CHROME)
cyl_between(Vector((0.02, 0, P['base_h']+0.04)), lo_pin, 0.012, M_CHROME, bevel=0.002)   # patte de fixation
cyl_between(hi_pin - side*1.15, hi_pin + side*1.15, 0.007, M_CHROME)
# ---------- ABAT-JOUR ----------
head_rot = Vector((0,0,-1)).rotation_difference(d_head).to_matrix().to_4x4()
neck = P2 + d_head*0.03
shade_mat = Matrix.Translation(neck) @ head_rot
prof = [(0.035,0.0),(0.045,-0.02),(0.06,-0.06),(0.075,-0.09),(0.11,-0.12),(0.17,-0.17),
        (0.23,-0.24),(0.26,-0.30),(0.27,-0.33),(0.272,-0.345)]
# profil inversé : le lathe tourne autour de Z, l'axe pointe vers -Z
sh = lathe('abat_jour', prof, M_PAINT, axis_mat=shade_mat, extra_mat=M_INNER)
so = sh.modifiers.new('ep', 'SOLIDIFY'); so.thickness = 0.006; so.material_offset = 1; so.use_even_offset = True
sh.modifiers.new('sub', 'SUBSURF').levels = 1
# bague du col
lathe('col', [(0.0, 0.03),(0.04,0.03),(0.042,0.0),(0.038,-0.01)], M_CHROME, axis_mat=shade_mat)
# ampoule
bulb_c = neck + d_head*0.13
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.055, location=bulb_c)
b = link(bpy.context.object); b.data.materials.append(M_BULB); smooth(b)
cyl_between(neck + d_head*0.035, bulb_c - d_head*0.035, 0.028, M_STEEL)  # douille
# lumière réelle
L = bpy.data.lights.new('spot', 'SPOT'); L.energy = 500; L.spot_size = math.radians(78); L.spot_blend = 0.35
L.shadow_soft_size = 0.05; L.color = (1.0, 0.86, 0.65)
lo = bpy.data.objects.new('spot', L); C.objects.link(lo)
lo.matrix_world = Matrix.Translation(bulb_c + d_head*0.06) @ head_rot

# ---------- CÂBLE ----------
cable = [neck - d_head*0.02 + Vector((0.0, 0.0, 0.03)),
         P2 + Vector((0.02, 0.0, 0.05)),
         P1 + u2*0.4 + Vector((0, 0, 0.04)),
         P1 + Vector((0.035, 0, -0.02)),
         P0 + u1*0.5 + Vector((0.03, 0, 0)),
         P0 + Vector((0.05, 0, -0.06)),
         Vector((0.2, 0, P['base_h']+0.015)),
         Vector((P['base_r']+0.05, 0.02, 0.008)),
         Vector((0.75, 0.15, 0.006)), Vector((1.0, 0.5, 0.006))]
curve('cable', cable, 0.0045, M_BLACK)

for o in C.objects: o.matrix_world = ROOT @ o.matrix_world
# ---------- DÉCOR ----------
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.35, -0.03)); desk = bpy.context.object
desk.scale = (4.0, 1.5, 0.06); desk.data.materials.append(wood()); smooth(desk, bevel=0.01)
bpy.ops.object.transform_apply(scale=True)
# feuille + carnet dans le cercle de lumière
target = Vector(OV['paper']) if 'paper' in OV else ROOT @ (P2 + d_head * ((P2.z) / -d_head.z))   # projection de l'axe de l'abat-jour sur le bureau
bpy.ops.mesh.primitive_plane_add(size=1, location=(target.x+0.05, target.y-0.05, 0.0015)); paper = bpy.context.object
paper.scale = (0.21, 0.297, 1); paper.rotation_euler.z = math.radians(-12)
paper.data.materials.append(mat('papier', (0.92, 0.91, 0.88), rough=0.8))
bpy.ops.mesh.primitive_cube_add(size=1, location=(target.x-0.32, target.y+0.15, 0.012)); book = bpy.context.object
book.scale = (0.17, 0.24, 0.03); book.rotation_euler.z = math.radians(20)
book.data.materials.append(mat('carnet', (0.08, 0.15, 0.25), rough=0.6)); smooth(book, bevel=0.004)
bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=0.15, location=(target.x+0.15, target.y-0.05, 0.006),
                                    rotation=(math.pi/2, 0, math.radians(70))); pen = bpy.context.object
pen.data.materials.append(M_BLACK); smooth(pen)
# balle (rayée pour qu'on voie qu'elle roule)
if 'ball' in OV:
    BR = 0.06
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=BR, location=(*OV['ball'][:2], BR))
    ball = bpy.context.object; smooth(ball)
    ball.data.materials.append(mat('balle_a', (0.6, 0.35, 0.01), rough=0.35, coat=0.5))
    ball.data.materials.append(mat('balle_b', (0.01, 0.06, 0.35), rough=0.35, coat=0.5))
    for f in ball.data.polygons: f.material_index = int((math.atan2(f.center.y, f.center.x) // (math.pi/3)) % 2)
    ball.rotation_mode = 'QUATERNION'; ball.rotation_quaternion = OV['ball_rot']
# mur
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.15, 1.5), rotation=(math.pi/2, 0, 0)); wall = bpy.context.object
wall.scale = (12, 5, 1); wall.data.materials.append(mat('mur', (0.42, 0.39, 0.35), rough=0.9))

bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, -0.75)); fl0 = bpy.context.object
fl0.data.materials.append(mat('sol', (0.05, 0.045, 0.04), rough=0.7))
# ---------- ÉCLAIRAGE D'AMBIANCE ----------
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.012, 0.014, 0.02, 1)
bpy.ops.object.light_add(type='AREA', location=(-2.5, -2.5, 2.8)); fl = bpy.context.object
fl.data.energy = 25; fl.data.size = 2.5; fl.data.color = (0.75, 0.85, 1.0)
fl.rotation_euler = (Vector((0,0,0.6)) - fl.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(2.0, -0.5, 2.2)); rim = bpy.context.object
rim.data.energy = 15; rim.data.size = 1.0
rim.rotation_euler = (Vector((0,0,0.8)) - rim.location).to_track_quat('-Z', 'Y').to_euler()

# ---------- CAMÉRAS ----------
VIEWS = {
    'hero':  ((1.25, -2.2, 1.35), (0.12, 0.15, 0.6), 38),
    'face':  ((0, -4.5, 1.0), (0, 0.3, 0.6), 50),
    'cote':  ((4.5, 0.3, 1.0), (0, 0.3, 0.6), 50),
    'dessus':((0, 0, 5), (0, 0, 0), 50),
    'anim':  ((0.6, -2.05, 1.3), (-0.18, 0.12, 0.42), 30),
    'socle': (tuple(ROOT @ Vector((0.35, -0.75, 0.45))), tuple(ROOT @ Vector((0.05, 0, 0.2))), 50),
    'coude': (tuple(ROOT @ (P1 + Vector((0.25, -0.55, 0.05)))), tuple(ROOT @ P1), 50),
    'tete':  (tuple(ROOT @ Vector((P2.x-0.2, -0.9, P2.z-0.35))), tuple(ROOT @ Vector((P2.x-0.1, 0, P2.z-0.15))), 50),
}
loc, tgt, lens = VIEWS[VIEW]
cam = bpy.data.cameras.new('cam'); cam.lens = lens
co = bpy.data.objects.new('cam', cam); S.collection.objects.link(co); S.camera = co
co.location = loc; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
if VIEW in ('hero', 'anim'):
    cam.dof.use_dof = True; cam.dof.focus_distance = (Vector(tgt) - Vector(loc)).length; cam.dof.aperture_fstop = 4

S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'
S.cycles.samples = int(os.environ.get('SAMPLES', 256 if RES >= 800 else 48))
S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ.get('THREADS', 4))
S.cycles.use_denoising = True
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
S.render.resolution_x = RES; S.render.resolution_y = RES
S.render.filepath = OUT
bpy.ops.render.render(write_still=True)
