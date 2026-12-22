"""Her pick A (22 Dec): a real-looking 3D bathroom scale for '25 kg in 4 months'.
Renders the swing-in (13 frames) with a blank display; the digits are drawn on the display later in v9fx, using the
display corners this script writes to out/scale/corners.json.
Run: blender -b -P blender/scale.py"""
import bpy, math, json, os, mathutils
from bpy_extras.object_utils import world_to_camera_view

OUT = os.path.join(os.path.dirname(bpy.data.filepath) or os.getcwd(), 'out', 'scale'); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.resolution_x = sc.render.resolution_y = 640
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'

def mat(name, col, rough=.3, metal=0., coat=0., emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 1.
    return m

def srgb(c): return tuple((v / 255) ** 2.2 for v in c)
WHITE = mat('white', srgb((236, 233, 244)), .3, coat=.6)
GLASS = mat('glass', srgb((186, 160, 246)), .05, coat=1.)       # pale lavender glass top
RIM = mat('rim', srgb((205, 200, 220)), .22, metal=1.)
DISP = mat('disp', srgb((22, 16, 40)), .08, coat=1.)
PAD = mat('pad', srgb((225, 222, 235)), .15, metal=1.)

root = bpy.data.objects.new('scale', None); sc.collection.objects.link(root)
def box(name, size, loc, m, bevel=.0, seg=6):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = seg; bv.limit_method = 'ANGLE'
    o.data.materials.append(m); o.parent = root
    for p in o.data.polygons: p.use_smooth = True
    return o
S = .32
box('body', (S, S, .026), (0, 0, .013), WHITE, .03, 8)
box('rim', (S - .004, S - .004, .006), (0, 0, .029), RIM, .028, 8)
box('glass', (S - .012, S - .012, .005), (0, 0, .0335), GLASS, .024, 8)
# display window near the top edge, and two steel foot pads
DW, DH, DY = .11, .042, .1
box('display', (DW, DH, .0012), (0, DY, .0362), DISP, .006, 4)
for x in (-.075, .075): box('pad', (.08, .1, .0008), (x, -.055, .0362), PAD, .01, 4)

# camera + light: soft studio
bpy.ops.object.camera_add(location=(0, -1.15, .0), rotation=(math.radians(90), 0, 0)); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 70
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (.85, .83, .92, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = .35
for loc, rot, e, s in [((-.8, -.9, .9), (50, 0, -40), 55, 1.2), ((.9, -.6, .4), (70, 0, 55), 22, 1.), ((0, .6, 1.2), (-30, 0, 180), 40, .6)]:
    bpy.ops.object.light_add(type='AREA', location=loc, rotation=tuple(math.radians(v) for v in rot)); l = bpy.context.object; l.data.energy = e; l.data.size = s

def ease_back(k, s=1.4): k -= 1; return k * k * ((s + 1) * k + s) + 1
FINAL = (52, 0, -24)            # tilt the top towards the camera, a little turned
corners = {}
N = 13
ONLY = os.environ.get('ONLY')
for i in range(N):
    k = i / (N - 1); e = ease_back(k)
    rx = 100 + (FINAL[0] - 100) * e; rz = -70 + (FINAL[2] + 70) * e; s = .35 + .65 * min(1.2, e)
    root.rotation_euler = (math.radians(rx), 0, math.radians(rz)); root.scale = (s, s, s); root.location = (0, 0, -.02)
    bpy.context.view_layer.update()
    d = bpy.data.objects['display']; mw = d.matrix_world
    pts = [mw @ mathutils.Vector((x, y, .0007)) for x, y in [(-DW / 2, DH / 2), (DW / 2, DH / 2), (DW / 2, -DH / 2), (-DW / 2, -DH / 2)]]
    corners[i] = [[p.x, 1 - p.y] for p in (world_to_camera_view(sc, cam, q) for q in pts)]
    if ONLY and i != int(ONLY): continue
    sc.render.filepath = os.path.join(OUT, f'f{i:02d}.png'); bpy.ops.render.render(write_still=True)
if not ONLY: json.dump(corners, open(os.path.join(OUT, 'corners.json'), 'w'))
print('done', OUT)
