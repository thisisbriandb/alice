# DÉMARCHE A : écrit d'une traite, coordonnées en dur, pas de vérification visuelle
import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene

# Socle
bpy.ops.mesh.primitive_cylinder_add(radius=0.6, depth=0.1, location=(0, 0, 0.05))
# Bras inférieur
bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=1.2, location=(0.2, 0, 0.6), rotation=(0, 0.35, 0))
# Articulation
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(0.4, 0, 1.15))
# Bras supérieur
bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=1.0, location=(0.0, 0, 1.4), rotation=(0, -1.0, 0))
# Abat-jour
bpy.ops.mesh.primitive_cone_add(radius1=0.35, radius2=0.1, depth=0.4, location=(-0.4, 0, 1.5), rotation=(0, 2.5, 0))
# Ampoule
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(-0.5, 0, 1.4))
# Sol
bpy.ops.mesh.primitive_plane_add(size=10)

bpy.ops.object.light_add(type='SUN', location=(2, -2, 4))
bpy.ops.object.camera_add(location=(0, -5, 1.5), rotation=(1.45, 0, 0))
s.camera = bpy.context.object

s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 64
s.render.resolution_x = 900; s.render.resolution_y = 900
s.render.filepath = sys.argv[-1]
bpy.ops.render.render(write_still=True)
