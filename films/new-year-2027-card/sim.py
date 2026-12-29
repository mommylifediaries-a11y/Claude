import bpy,sys,math,random
from mathutils import noise,Vector,Matrix
ch,dead=sys.argv[-2],sys.argv[-1]=='1'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
c=bpy.data.curves.new('t','FONT');c.body=ch;c.font=bpy.data.fonts.load(sys.argv[-3]);c.size=3.2;c.extrude=.05;c.resolution_u=24;c.offset=.1
c.align_x='CENTER';c.align_y='CENTER'
o=bpy.data.objects.new('d',c);sc.collection.objects.link(o)
bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.convert(target='MESH')
m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.024
s=o.modifiers.new('s','SMOOTH');s.iterations=6;s.factor=.5
bpy.ops.object.modifier_apply(modifier='r');bpy.ops.object.modifier_apply(modifier='s')
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS');o.location=(0,0,0)
print(ch,len(o.data.vertices),o.dimensions)
m=o.modifiers.new('c','CLOTH');k=m.settings
k.quality=6;k.mass=.15;k.tension_stiffness=k.compression_stiffness=40;k.shear_stiffness=20;k.bending_stiffness=.05
k.use_pressure=True
k.uniform_pressure_force=1.6 if dead else 9;k.shrink_min=-.06 if dead else -.03;k.effector_weights.gravity=0;m.collision_settings.use_collision=False;k.air_damping=3
if dead:k.bending_stiffness=.005
N=45 if dead else 40
m.point_cache.frame_end=N;sc.frame_end=N
for i in range(1,N+1): sc.frame_set(i)
dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
if dead:
    for v in me.vertices:
        p=v.co;h=(p.y+.92)/1.84
        n=noise.noise_vector(p*2.2)*.09+noise.noise_vector(p*6)*.03
        p.z=p.z*.75+n.z+.30*max(0,h-.55)**1.5*2   # tip droops forward
        p.x+=n.x+.22*max(0,h-.45)**1.6*2; p.y+=n.y-.28*max(0,h-.5)
    me.transform(Matrix.Rotation(math.radians(52),4,'X'));me.transform(Matrix.Translation((0,0,-min(v.co.z for v in me.vertices))))
name='D'+ch+('x' if dead else '');me.name=name
for p in me.polygons:p.use_smooth=True
xs=[[v.co[i] for v in me.vertices] for i in range(3)]
print(name,[(round(min(x),2),round(max(x),2)) for x in xs])
bpy.data.libraries.write(name+'.blend',{me})
