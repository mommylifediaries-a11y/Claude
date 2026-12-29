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
gold=mat('g','#FFC94F',1,.13,.06);pink=mat('p','#FF4F9A',1,.13,.06);dull=mat('d','#E0B468',1,.24,.35)
cream=mat('c','#FFF1D6',.6,.25);wall=mat('w','#00705E',0,.55)
def dig(n,x,y,z,ma,ry=0,rz=0,s=1):
    with bpy.data.libraries.load(n+'.blend') as(a,b):b.meshes=[n]
    me=b.meshes[0];me.materials.clear();me.materials.append(ma);o=bpy.data.objects.new(n,me);sc.collection.objects.link(o)
    # stand upright: text plane xy -> xz
    o.rotation_mode='XYZ';o.rotation_euler=(math.radians(90),math.radians(ry),math.radians(rz)) if n[-1]!='x' else (0,0,math.radians(rz));o.location=(x,y,z);o.scale=(s,)*3
    m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=1
    return o
dig('D2',-.86,0,3.40,gold,-5,5,1.05);dig('D0',.80,.1,3.36,gold,4,-7,1.05)
dig('D2',-.88,-.1,1.56,gold,3,6,1.05);dig('D7',.90,-.35,1.62,pink,8,-8,1.08)
o6=dig('D6x',1.22,-1.35,.03,dull,0,-6,.8);o6.rotation_euler=(math.radians(-24),0,math.radians(-14))
# cyc
import bmesh
prof=[(-9,0)]+[(3+1.8*math.sin(a*math.pi/24),1.8-1.8*math.cos(a*math.pi/24)) for a in range(13)]+[(4.8,14)]
v=[];f=[]
for i,(y,z) in enumerate(prof):v+=[(-14,y,z),(14,y,z)]
for i in range(len(prof)-1):f.append((2*i,2*i+1,2*i+3,2*i+2))
me=bpy.data.meshes.new('cyc');me.from_pydata(v,[],f);[setattr(p,'use_smooth',True) for p in me.polygons];me.materials.append(wall);cy=bpy.data.objects.new('cyc',me);cy.visible_glossy=False;sc.collection.objects.link(cy)
# ribbons
def rib(pts,ma,w=.028):
    c=bpy.data.curves.new('r','CURVE');c.dimensions='3D';c.extrude=w;c.bevel_depth=.002;c.twist_mode='Z_UP';s=c.splines.new('NURBS');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    s.use_endpoint_u=True;s.order_u=4;c.materials.append(ma);o=bpy.data.objects.new('r',c);sc.collection.objects.link(o)
def curl(x,y,z0,z1,ma,r=.1,t=5,w=.03,ph=0):
    n=t*10;rib([(x+r*(i/n)**.5*math.cos(ph+i*.628)+.05*math.sin(i*.09),y+r*math.sin(ph+i*.628),z0+(z1-z0)*i/n) for i in range(n+1)],ma,w)
curl(.55,-.35,.8,.05,pink,.09,6)
for x,z1,ma,p in[(-2.12,3.1,pink,0),(2.12,3.4,gold,2)]:curl(x,.3,6.6,z1,ma,.1,int((6.6-z1)*2.6),.032,p)
# confetti
ms=[gold,gold,pink,pink,cream,mat('t','#23D1B0',.8,.2),mat('o','#FF7A2F',.8,.2)]
shapes=[]
for m_ in ms:
    for k in range(2):
        if k==0:vs=[(-.045,-.022,0),(.045,-.022,.012),(.045,.022,.012),(-.045,.022,0)]
        else:vs=[(.034*math.cos(a*.5236),.034*math.sin(a*.5236),0) for a in range(12)]
        q=bpy.data.meshes.new('q');q.from_pydata(vs,[],[tuple(range(len(vs)))]);q.materials.append(m_);shapes.append(q)
def conf(p,flat):
    o=bpy.data.objects.new('q',R.choice(shapes));o.location=p;o.rotation_euler=(R.uniform(-.25,.25),R.uniform(-.25,.25),R.uniform(0,6.3)) if flat else [R.uniform(0,6.3) for _ in range(3)];s=R.uniform(.8,1.35);o.scale=(s,)*3;sc.collection.objects.link(o)
for _ in range(420):
    x,y=R.gauss(0,1.7),R.uniform(-2.9,2.6)
    if x<.5 and y<1.5:continue
    conf((x,y,.016),1)
for _ in range(150):
    x,z=R.uniform(-2.6,2.6),R.uniform(.6,6.6);y=R.uniform(-1.2,1.6)
    if abs(x)<1.75 and .9<z and y<.4: y=R.uniform(.6,1.8)
    if z>4.25 and abs(x)<2.2 and z<5.35:continue
    conf((x,y,z),0)
# light
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;bg=next(n for n in t.nodes if n.type=='BACKGROUND');e=t.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(sys.path[0]+'/studio.hdr' if 0 else A[4]);ad=t.nodes.new('ShaderNodeMixRGB');ad.blend_type='ADD';ad.inputs[0].default_value=1;ad.inputs[2].default_value=(.30,.25,.20,1);t.links.new(e.outputs[0],ad.inputs[1]);t.links.new(ad.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.75
def area(loc,tgt,sx,sy,pw,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=pw;l.color=col;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
area((-4.5,-4,5.5),(0,0,2.2),1.6,4,420,(1,.95,.86));area((4.5,-3,3.5),(0,0,2),.8,4,200,(1,.8,.85));area((0,-1,8),(0,0,2),4,2,260);area((0,1.2,2.6),(0,4.8,3.2),2.5,2.5,110,(.75,1,.9))
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co
cz=2.42 if H/W<1.5 else 2.75
co.location=(0,-13,cz+1.6);co.rotation_euler=(Vector((0,0,cz))-co.location).to_track_quat('-Z','Y').to_euler();c.sensor_fit='HORIZONTAL';c.lens=36*13.1/4.6
c.dof.use_dof=True;c.dof.focus_distance=12.8;c.dof.aperture_fstop=1.4
sc.render.engine='CYCLES';sc.cycles.samples=S;sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.03;sc.cycles.max_bounces=6
sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.exposure=.1
sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.filepath=out;bpy.ops.render.render(write_still=True)
