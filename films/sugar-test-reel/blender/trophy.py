# 3D gold trophy (turntable, 120 frames = one turn) and 3D "2027" digits (each flips up from flat, 24 frames),
# rendered with transparent background. Usage: blender -b -P trophy.py -- trophy|digits OUTDIR
import bpy, math, sys
from mathutils import Vector
mode, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'

def mat(name, col, metal=0., rough=.3, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    return m

# world: soft warm studio, with bright cards for the metal to reflect
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (.55, .5, .48, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = .6
def card(loc, rot, size, power):
    bpy.ops.object.light_add(type='AREA', location=loc, rotation=rot); l = bpy.context.object; l.data.size = size; l.data.energy = power
card((3, -3, 4), (math.radians(50), 0, math.radians(45)), 4, 900)
card((-4, -2, 2), (math.radians(70), 0, math.radians(-60)), 3, 500)
card((0, 4, 3), (math.radians(-60), 0, math.radians(180)), 3, 400)
for x in (-6, 6):   # tall white panels either side, for long reflections on the gold
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, 0, 2), rotation=(0, math.radians(90), 0)); p = bpy.context.object
    p.scale = (6, 6, 1); em = bpy.data.materials.new('em'); em.use_nodes = True; n = em.node_tree.nodes
    n.remove(n['Principled BSDF']); e = n.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = 2.5
    em.node_tree.links.new(e.outputs[0], n['Material Output'].inputs[0]); p.data.materials.append(em); p.visible_camera = False

bpy.ops.object.camera_add(location=(0, -7.5, 1.6)); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 70

if mode == 'trophy':
    gold = mat('gold', (1.0, .72, .28), 1, .22); black = mat('base', (.03, .03, .035), 0, .35)
    # cup: a lathe of a profile (radius, height)
    prof = [(0, 0.55), (.32, .55), (.36, .6), (.14, .72), (.09, .9), (.09, 1.15), (.2, 1.28), (.55, 1.5), (.66, 1.9), (.72, 2.45), (.78, 2.5), (.70, 2.5), (.62, 2.0), (.5, 1.6), (0, 1.5)]
    import bmesh
    me = bpy.data.meshes.new('cup'); bm = bmesh.new(); N = 64
    rings = []
    for r, z in prof:
        ring = [bm.verts.new((r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N), z)) for i in range(N)]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(N): bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i]))
    bm.to_mesh(me); cup = bpy.data.objects.new('cup', me); bpy.context.collection.objects.link(cup)
    cup.data.materials.append(gold)
    for p in cup.data.polygons: p.use_smooth = True
    # handles: two torus halves
    for s in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=.36, minor_radius=.06, location=(s * .78, 0, 1.95), rotation=(math.radians(90), 0, 0))
        h = bpy.context.object; h.data.materials.append(gold); bpy.ops.object.shade_smooth()
    # star on top of a short stem is too much: a small gold ball on the lid
    # base: black block with a gold plate
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, .27)); b = bpy.context.object; b.scale = (1.0, 1.0, .55); b.data.materials.append(black)
    bpy.ops.object.modifier_add(type='BEVEL'); b.modifiers['Bevel'].width = .04; b.modifiers['Bevel'].segments = 3
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -.505, .27)); pl = bpy.context.object; pl.scale = (.7, .02, .25); pl.data.materials.append(gold)
    # turntable
    bpy.ops.object.empty_add(location=(0, 0, 0)); pivot = bpy.context.object
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(('cup', 'Torus', 'Cube')): o.parent = pivot
    pivot.rotation_euler = (0, 0, 0); pivot.keyframe_insert('rotation_euler', frame=1)
    pivot.rotation_euler = (0, 0, math.radians(360)); pivot.keyframe_insert('rotation_euler', frame=121)
    for fc in pivot.animation_data.action.fcurves if hasattr(pivot.animation_data.action, 'fcurves') else []:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    cam.location = (0, -8.5, 1.5); cam.rotation_euler = (math.radians(88), 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 420, 520
    sc.frame_start, sc.frame_end = 1, 120
    sc.render.filepath = out + '/trophy_'
    bpy.ops.render.render(animation=True)
else:
    purple = mat('purple', (.48, .2, .98), 0, .25); white = mat('white', (1, 1, 1), 0, .3)
    cam.location = (0, -9, 0); cam.rotation_euler = (math.radians(90), 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 300, 400
    for d in '2027'[:3] if False else ['2', '0', '7']:
        for o in [o for o in bpy.data.objects if o.type == 'FONT']: bpy.data.objects.remove(o)
        bpy.ops.object.text_add(location=(0, 0, 0)); t = bpy.context.object; t.data.body = d
        t.data.font = bpy.data.fonts.load('/home/user/Claude/films/screen-time-talk/fonts/Poppins-800.ttf')
        t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.data.extrude = .18; t.data.bevel_depth = .03; t.data.bevel_resolution = 3
        t.data.size = 2.6; t.rotation_euler = (math.radians(90), 0, 0)
        t.data.materials.append(white); t.data.materials.append(purple)
        # face white, sides purple: material index by bevel/extrude is not split for text, so use purple overall with a white front via a second slot
        t.active_material_index = 0
        t.data.materials[0] = purple
        bpy.ops.object.convert(target='MESH'); m = bpy.context.object
        for p in m.data.polygons:   # polygons facing the camera (-Y) are the front face: white
            p.material_index = 1 if p.normal.y < -.9 else 0
        m.data.materials[1] = white
        bpy.ops.object.empty_add(location=(0, 0, -1.3)); piv = bpy.context.object; m.parent = piv; m.location = (0, 0, 1.3)
        for f, ang in [(1, -90), (13, 12), (18, -5), (24, 0)]:   # flips up from flat with an overshoot
            piv.rotation_euler = (math.radians(ang), 0, 0); piv.keyframe_insert('rotation_euler', frame=f)
        sc.frame_start, sc.frame_end = 1, 24
        sc.render.filepath = f'{out}/digit{d}_'
        bpy.ops.render.render(animation=True)
        bpy.data.objects.remove(m); bpy.data.objects.remove(piv)
