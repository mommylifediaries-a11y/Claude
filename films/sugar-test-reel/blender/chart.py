"""Her pick (22 Dec): the Monday line as a real 3D clipboard with the Diet Chart (Fri/Sat/Sun ticked, Monday crossed).
Run: blender -b -P blender/chart.py -- <page.png> <out.png> <rot_y_deg>"""
import bpy, math, os, sys
a = sys.argv[sys.argv.index('--') + 1:]; PAGE, OUTP, RY = a[0], a[1], float(a[2])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.resolution_x, sc.render.resolution_y = 640, 800
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
def srgb(c): return tuple((v / 255) ** 2.2 for v in c)
def mat(name, col, rough=.35, metal=0., coat=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    return m
root = bpy.data.objects.new('root', None); sc.collection.objects.link(root)
def box(size, loc, m, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel: bv = o.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = 6
    o.data.materials.append(m); o.parent = root
    for p in o.data.polygons: p.use_smooth = True
    return o
board = box((.62, .028, .86), (0, 0, 0), mat('board', srgb((150, 110, 235)), .3, coat=.8), .02)
# the paper: a slightly curled plane with the chart texture
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -.02, -.03)); pa = bpy.context.object; pa.scale = (.54, .70, 1); pa.rotation_euler = (math.radians(90), 0, 0)
bpy.ops.object.transform_apply(scale=True, rotation=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=20); bpy.ops.object.mode_set(mode='OBJECT')
for v in pa.data.vertices:
    v.co.y -= .012 * (v.co.x / .27) ** 2 + .018 * max(0, (-.03 - v.co.z) / .35) ** 2   # a soft curl at the bottom
pm = bpy.data.materials.new('paper'); pm.use_nodes = True; nt = pm.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .7
tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(os.path.abspath(PAGE)); nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
pa.data.materials.append(pm); pa.parent = root
for p in pa.data.polygons: p.use_smooth = True
# metal clip at the top
metal = mat('metal', srgb((210, 206, 222)), .18, metal=1.)
box((.26, .05, .09), (0, -.03, .40), metal, .015); box((.12, .03, .05), (0, -.05, .45), metal, .01)
root.rotation_euler = (math.radians(4), 0, math.radians(RY))
cam = bpy.data.cameras.new('c'); cam.lens = 70; co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -3.6, .05); co.rotation_euler = (math.radians(90), 0, 0)
L = bpy.data.lights.new('k', 'AREA'); L.energy = 260; L.size = 2; lo = bpy.data.objects.new('k', L); sc.collection.objects.link(lo); lo.location = (-1.4, -2.2, 1.8); lo.rotation_euler = (math.radians(50), 0, math.radians(-35))
F2 = bpy.data.lights.new('f', 'AREA'); F2.energy = 120; F2.size = 3; fo = bpy.data.objects.new('f', F2); sc.collection.objects.link(fo); fo.location = (1.8, -2, .4); fo.rotation_euler = (math.radians(80), 0, math.radians(40))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Strength'].default_value = .6
sc.render.filepath = os.path.abspath(OUTP); bpy.ops.render.render(write_still=True)
