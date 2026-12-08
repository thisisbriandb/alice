# DÉMARCHE A : personnage écrit d'une traite, sans regarder
import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
add = bpy.ops.mesh
add.primitive_uv_sphere_add(radius=0.35, location=(0, 0, 1.6))                         # tête
add.primitive_uv_sphere_add(radius=0.06, location=(-0.12, -0.3, 1.68))                 # œil G
add.primitive_uv_sphere_add(radius=0.06, location=(0.12, -0.3, 1.68))                  # œil D
add.primitive_cone_add(radius1=0.05, depth=0.12, location=(0, -0.38, 1.58), rotation=(1.57, 0, 0))  # nez
add.primitive_cylinder_add(radius=0.3, depth=0.7, location=(0, 0, 1.0))                # corps
add.primitive_cylinder_add(radius=0.07, depth=0.6, location=(-0.42, 0, 1.05), rotation=(0, 0.4, 0))  # bras G
add.primitive_cylinder_add(radius=0.07, depth=0.6, location=(0.42, 0, 1.05), rotation=(0, -0.4, 0))  # bras D
add.primitive_uv_sphere_add(radius=0.09, location=(-0.55, 0, 0.78))                    # main G
add.primitive_uv_sphere_add(radius=0.09, location=(0.55, 0, 0.78))                    # main D
add.primitive_cylinder_add(radius=0.09, depth=0.6, location=(-0.14, 0, 0.35))          # jambe G
add.primitive_cylinder_add(radius=0.09, depth=0.6, location=(0.14, 0, 0.35))           # jambe D
add.primitive_cube_add(size=0.2, location=(-0.14, -0.05, 0.05))                        # pied G
add.primitive_cube_add(size=0.2, location=(0.14, -0.05, 0.05))                         # pied D
add.primitive_plane_add(size=10)
bpy.ops.object.light_add(type='SUN', location=(2, -2, 4))
bpy.ops.object.camera_add(location=(0, -5, 1.2), rotation=(1.5, 0, 0)); s.camera = bpy.context.object
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 64
s.render.resolution_x = s.render.resolution_y = 900
s.render.filepath = sys.argv[-1]
bpy.ops.render.render(write_still=True)
