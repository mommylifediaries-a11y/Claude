import bpy,sys,math,random
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:];W,H,S,out=int(A[0]),int(A[1]),int(A[2]),A[3]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;R=random.Random(5)
def lin(h):
    return tuple(((c/12.92) if c<.04045 else ((c+.055)/1.055)**2.4) for c in [int(h[i:i+2],16)/255 for i in(1,3,5)])+(1,)
def mat(n,col,metal=1,rough=.16,bump=0,coat=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=lin(col);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=coat
    if bump:
        x=t.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=5;x.inputs['Detail'].default_value=3
        y=t.nodes.new('ShaderNodeBump');y.inputs['Strength'].default_value=bump;y.inputs['Distance'].default_value=.05
        g=t.nodes.new('ShaderNodeTexCoord');t.links.new(g.outputs['Object'],x.inputs[0]);t.links.new(x.outputs[0],y.inputs['Height']);t.links.new(y.outputs[0],b.inputs['Normal'])
    return m
gold=mat('g','#FFD066',1,.15,.05);sat=mat('sa','#FFC75A',1,.32);red=mat('r','#E0123F',.85,.13);pearl=mat('p','#FFF0DC',.35,.18,0,1);glit=mat('gl','#FFC24D',1,.36)
t=glit.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');vx=t.nodes.new('ShaderNodeTexVoronoi');vx.inputs['Scale'].default_value=60;gm=t.nodes.new('ShaderNodeNewGeometry');mx=t.nodes.new('ShaderNodeMixRGB');mx.inputs[0].default_value=.4;t.links.new(gm.outputs['Position'],vx.inputs['Vector']);t.links.new(gm.outputs['Normal'],mx.inputs[1]);t.links.new(vx.outputs['Color'],mx.inputs[2]);t.links.new(mx.outputs[0],b.inputs['Normal'])
def dig(n,x,y,z,ma,ry=0,rz=0,s=1):
    with bpy.data.libraries.load(n+'.blend') as(a,b):b.meshes=[n]
    me=b.meshes[0];me.materials.clear();me.materials.append(ma);o=bpy.data.objects.new(n,me);sc.collection.objects.link(o)
    # stand upright: text plane xy -> xz
    o.rotation_mode='XYZ';o.rotation_euler=(math.radians(90),math.radians(ry),math.radians(rz)) if n[-1]!='x' else (0,0,math.radians(rz));o.location=(x,y,z);o.scale=(s,)*3
    m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=1
    return o

P=lambda x,y,d=0:((x-540)/250,d,(675-y)/250)
def link(n,d,loc=(0,0,0)):
    o=bpy.data.objects.new(n,d);o.location=loc;sc.collection.objects.link(o);return o
def tube(pts,r,ma,cyc=False,poly=True):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;q=c.splines.new('POLY');q.points.add(len(pts)-1)
    for a,b in zip(q.points,pts):a.co=(*b,1)
    q.use_cyclic_u=cyc;c.materials.append(ma);return link('t',c)
# wall
w_=bpy.data.materials.new('w');w_.use_nodes=True;t=w_.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');im=t.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(A[4].replace('studio.hdr','wall.png'));t.links.new(im.outputs[0],b.inputs['Base Color']);t.links.new(im.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.35;b.inputs['Roughness'].default_value=.8;b.inputs['Specular IOR Level'].default_value=.1
me=bpy.data.meshes.new('w');me.from_pydata([(-2.5,.55,-3),(2.5,.55,-3),(2.5,.55,3),(-2.5,.55,3)],[],[(0,1,2,3)]);uv=me.uv_layers.new()
for q,c in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):q.uv=c
me.materials.append(w_);link('w',me).visible_glossy=False
# frame, two lines with rounded corners
def rr(m,r):
    pts=[]
    for cx,cy,a0 in[(1080-m-r,m+r,-90),(1080-m-r,1350-m-r,0),(m+r,1350-m-r,90),(m+r,m+r,180)]:
        for i in range(13):
            a=math.radians(a0+i*7.5);pts.append(P(cx+r*math.cos(a),cy+r*math.sin(a),.3))
    return pts
tube(rr(34,46),.032,gold,True);tube(rr(54,32),.008,gold,True)
# hanging numbers
def thread(x,y,d):tube([P(x,-40,d),P(x,y,d)],.0045,sat)
for n,x,y,r,z in[('D2',316,310,-4,5),('D0',468,322,2,-5),('D2',620,310,-3,5),('D7',768,322,4,-7)]:
    q=P(x,y);dig(n,q[0],-.05,q[2],gold,r,z,.485);thread(x,y-105,0)
def ball(x,y,r,ma,d=0,hang=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=r/250,location=P(x,y,d));o=bpy.context.object;o.data.materials.append(ma);bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(radius=r*.24/250,depth=r*.3/250,location=P(x,y-r*1.08,d));bpy.context.object.data.materials.append(sat)
    bpy.ops.mesh.primitive_torus_add(major_radius=r*.12/250,minor_radius=r*.03/250,location=P(x,y-r*1.33,d),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(sat)
    if hang:thread(x,y-r*1.42,d)
def star(x,y,r,ma,rot=0,d=0,hang=True):
    v=[];f=[]
    for i in range(10):
        a=math.radians(90+36*i+rot);q=r if i%2==0 else r*.45;v.append((q*math.cos(a)/250,0,q*math.sin(a)/250))
    v+=[(0,-r*.3/250,0),(0,r*.3/250,0)]
    for i in range(10):f+=[(i,(i+1)%10,10),((i+1)%10,i,11)]
    me=bpy.data.meshes.new('s');me.from_pydata(v,[],f);me.materials.append(ma);link('s',me,P(x,y,d))
    if hang:thread(x,y-r*.95,d)
ball(126,330,48,red);ball(200,150,32,pearl);ball(392,132,25,red);star(540,140,30,glit);ball(690,128,25,pearl);ball(884,150,30,glit);ball(958,350,48,red);star(126,520,30,glit,8);star(958,535,27,gold,-8);star(300,112,17,gold);star(790,110,17,gold)
# corner clusters
for x,y,r,ma,d in[(112,1236,66,red,-.1),(212,1262,44,glit,-.25),(176,1150,38,pearl,.1),(276,1196,20,gold,-.3),(968,1236,66,glit,-.1),(866,1262,44,red,-.25),(904,1150,38,gold,.1),(804,1196,20,pearl,-.3)]:ball(x,y,r,ma,d,False)
star(286,1276,24,gold,14,-.2,False);star(794,1276,24,gold,-14,-.2,False)
# light
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;bg=next(n for n in t.nodes if n.type=='BACKGROUND');e=t.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(A[4]);ad=t.nodes.new('ShaderNodeMixRGB');ad.blend_type='ADD';ad.inputs[0].default_value=1;ad.inputs[2].default_value=(.5,.43,.34,1);t.links.new(e.outputs[0],ad.inputs[1]);t.links.new(ad.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.75
def area(loc,tgt,sx,sy,pw,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=pw;l.color=col;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
area((-3.5,-4,4.5),(0,0,0),2.5,2.5,330,(1,.95,.86));area((4,-4,1),(0,0,0),1,4,90,(1,.85,.8));area((0,-3,-4),(0,0,0),4,1,50)
c=bpy.data.cameras.new('c');co=link('c',c,(0,-10,0));co.rotation_euler=(math.pi/2,0,0);sc.camera=co;c.type='ORTHO';c.ortho_scale=5.4
sc.render.engine='CYCLES';sc.cycles.samples=S;sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.03;sc.cycles.max_bounces=6
sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.exposure=.1
sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.filepath=out;bpy.ops.render.render(write_still=True)
