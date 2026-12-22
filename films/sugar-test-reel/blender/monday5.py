"""Five 3D designs for the Monday line (Fri/Sat/Sun followed, Monday cancelled). Her ask (22 Dec): 3D, five designs.
Run: blender -b -P blender/monday5.py -- <design> <out.png>   design: cal | notes | pad | blocks"""
import bpy, math, os, sys
a = sys.argv[sys.argv.index('--') + 1:]; DES, OUTP = a[0], a[1]; EXTRA = a[2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.resolution_x, sc.render.resolution_y = (1000, 640) if DES == 'blocks' else (760, 800)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
CH = os.path.abspath('out/chart') + '/'
def srgb(c): return tuple((v / 255) ** 2.2 for v in c)
def mat(name, col, rough=.35, metal=0., coat=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    return m
def imat(path, rough=.6):
    m = bpy.data.materials.new(path); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(CH + path); nt.links.new(tx.outputs['Color'], b.inputs['Base Color']); return m
root = bpy.data.objects.new('root', None); sc.collection.objects.link(root)
def box(size, loc, m, bevel=0, rot=(0, 0, 0), parent=root):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel: bv = o.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = 5
    o.rotation_euler = [math.radians(r) for r in rot]; o.data.materials.append(m); o.parent = parent
    for p in o.data.polygons: p.use_smooth = True
    return o
def face(w, h, loc, m, rot=(90, 0, 0), parent=root, curl=0.):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True)
    if curl:
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=12); bpy.ops.object.mode_set(mode='OBJECT')
        for v in o.data.vertices: v.co.z += curl * max(0, (-v.co.y) / (h / 2)) ** 2
    o.location = loc; o.rotation_euler = [math.radians(r) for r in rot]; o.data.materials.append(m); o.parent = parent; return o
PUR = mat('pur', srgb((150, 110, 235)), .3, coat=.8); DPUR = mat('dpur', srgb((96, 60, 190)), .3, coat=.8)
METAL = mat('metal', srgb((210, 206, 222)), .18, metal=1.); WH = mat('wh', srgb((246, 244, 250)), .35, coat=.4)
cam_loc, cam_rot, lens = (0, -3.6, .05), (90, 0, 0), 70
if DES == 'cal':   # tent desk calendar
    t = math.radians(18)
    for s in (-1, 1):
        box((.66, .02, .62), (0, s * .5 * .62 * math.sin(t), 0), PUR if s > 0 else DPUR, .01, rot=(-s * 18, 0, 0))
    face(.6, .52, (0, -.5 * .62 * math.sin(t) - .016, -.02), imat(EXTRA[0] if EXTRA else 'cal.png'), rot=(90 + 18, 0, 0))
    for i in range(9):
        bpy.ops.mesh.primitive_torus_add(major_radius=.025, minor_radius=.006, location=(-.24 + i * .06, 0, .31), rotation=(0, math.radians(90), 0))
        o = bpy.context.object; o.data.materials.append(METAL); o.parent = root
    box((.72, .3, .03), (0, 0, -.31), WH, .01)
    root.rotation_euler = (0, 0, math.radians(-24)); cam_loc = (0, -3.6, .35); cam_rot = (85, 0, 0)
if DES == 'notes':  # four sticky notes on the wall, Monday peeling off
    ONLY = int(EXTRA[0]) if EXTRA else -1; PEEL = float(EXTRA[1]) if len(EXTRA) > 1 else 32
    for i, (x, z, rz, peel) in enumerate([(-.17, .19, -4, 0), (.17, .2, 5, 0), (-.16, -.17, 3, 0), (.18, -.18, -6, PEEL)]):
        if ONLY >= 0 and i != ONLY: continue
        piv = bpy.data.objects.new(f'p{i}', None); sc.collection.objects.link(piv); piv.parent = root; piv.location = (x, 0, z + .15)
        piv.rotation_euler = (math.radians(-peel), 0, math.radians(0)); piv.rotation_euler[1] = math.radians(rz)
        face(.3, .3, (0, -.004, -.15), imat(f'note{i}.png', .8), rot=(90, 0, 0), parent=piv, curl=.03 if not peel else .06)
    root.rotation_euler = (0, 0, math.radians(-26))
if DES == 'pad':   # open spiral planner
    for s, img in ((-1, 'padL.png'), (1, 'padR.png')):
        piv = bpy.data.objects.new('p', None); sc.collection.objects.link(piv); piv.parent = root; piv.rotation_euler = (0, 0, math.radians(-s * 10))
        face(.4, .52, (s * .21, -.01, 0), imat(img), rot=(90, 0, 0), parent=piv)
        box((.42, .015, .54), (s * .21, .01, 0), PUR, .008, parent=piv)
    for i in range(10):
        bpy.ops.mesh.primitive_torus_add(major_radius=.022, minor_radius=.005, location=(0, -.02, -.22 + i * .049), rotation=(math.radians(90), 0, 0))
        o = bpy.context.object; o.data.materials.append(METAL); o.parent = root
    root.rotation_euler = (math.radians(-22), 0, math.radians(-12)); cam_loc = (0, -3.5, .9); cam_rot = (76, 0, 0)
if DES == 'blocks':  # four wooden-like cubes, Monday falling
    for i in range(4):
        tip = 28 if i == 3 else 0
        piv = bpy.data.objects.new(f'b{i}', None); sc.collection.objects.link(piv); piv.parent = root; piv.location = (-.48 + i * .32 + (.06 if i == 3 else 0), 0, -.13)
        piv.rotation_euler = (0, math.radians(tip), 0)
        box((.26, .26, .26), (0, 0, .13), WH, .025, parent=piv)
        face(.23, .23, (0, -.1315, .13), imat(f'block{i}.png', .5), rot=(90, 0, 0), parent=piv)
    root.rotation_euler = (math.radians(-12), 0, math.radians(-14)); lens = 62; cam_loc = (0, -3.6, .7); cam_rot = (80, 0, 0)
cam = bpy.data.cameras.new('c'); cam.lens = lens; co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
co.location = cam_loc; co.rotation_euler = [math.radians(r) for r in cam_rot]
L = bpy.data.lights.new('k', 'AREA'); L.energy = 260; L.size = 2; lo = bpy.data.objects.new('k', L); sc.collection.objects.link(lo); lo.location = (-1.4, -2.2, 1.8); lo.rotation_euler = (math.radians(50), 0, math.radians(-35))
F2 = bpy.data.lights.new('f', 'AREA'); F2.energy = 120; F2.size = 3; fo = bpy.data.objects.new('f', F2); sc.collection.objects.link(fo); fo.location = (1.8, -2, .4); fo.rotation_euler = (math.radians(80), 0, math.radians(40))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Strength'].default_value = .6
sc.render.filepath = os.path.abspath(OUTP); bpy.ops.render.render(write_still=True)
