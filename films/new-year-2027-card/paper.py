import bpy,sys,math,random,json
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:];W,H,S,out,D=int(A[0]),int(A[1]),int(A[2]),A[3],A[4]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;R=random.Random(3)
def lin(h):return tuple(((c/12.92) if c<.04045 else ((c+.055)/1.055)**2.4) for c in [int(h[i:i+2],16)/255 for i in(1,3,5)])+(1,)
M={}
def mat(col,foil=0,em=0):
    k=(col,foil,em)
    if k in M:return M[k]
    m=bpy.data.materials.new(col);m.use_nodes=True;t=m.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=lin(col);b.inputs['Metallic'].default_value=.45*foil;b.inputs['Roughness'].default_value=.34 if foil else .85;b.inputs['Specular IOR Level'].default_value=.25
    if em:b.inputs['Emission Color'].default_value=lin(col);b.inputs['Emission Strength'].default_value=em
    g=t.nodes.new('ShaderNodeNewGeometry');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=9 if foil else 70;n.inputs['Detail'].default_value=6;n.inputs['Roughness'].default_value=.7
    u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.12 if foil else .32;u.inputs['Distance'].default_value=.02
    t.links.new(g.outputs['Position'],n.inputs[0]);t.links.new(n.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal']);M[k]=m;return m
def link(n,d,loc=(0,0,0)):
    o=bpy.data.objects.new(n,d);o.location=loc;sc.collection.objects.link(o);return o
J=json.load(open(D+'/shapes.json'));up=(math.pi/2,0,0)
glow={'rays':.35,'sun2':.5,'sun':1.0,'foil':.45}
for l in J['layers']:
    c=bpy.data.curves.new(l['name'],'CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=l['t']/500;c.bevel_depth=.0025;c.bevel_resolution=1
    for poly in l['polys']:
        for ring in poly:
            s=c.splines.new('POLY');s.points.add(len(ring)-1);s.use_cyclic_u=True
            for q,(x,y) in zip(s.points,ring):q.co=((x-540)/250,(675-y)/250,0,1)
    c.materials.append(mat(l['col'],l['foil'],glow.get(l['name'],0)));link(l['name'],c,(0,l['d'],0)).rotation_euler=up
bpy.ops.mesh.primitive_plane_add(size=12,location=(0,1.62,0),rotation=up);bpy.context.object.data.materials.append(mat('#FF9A3C',0,.3))
def text(s,x,y,size,font,ma,d,off=0,ext=.02):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=bpy.data.fonts.load(D+'/f/'+font);c.size=size;c.align_x='CENTER';c.offset=off;c.extrude=ext;c.bevel_depth=.004;c.materials.append(ma);link('t',c,((x-540)/250,d,(675-y)/250)).rotation_euler=up
Y='YesevaOne-Regular.ttf'
text('2027',540,672,1.0,Y,mat('#FFF7E2',0,.2),1.12,.04);text('2027',540,672,1.0,Y,mat('#CF1450'),1.05,0,.03)
text('Happy New Year',540,1068,.56,Y,mat('#FFCF66',1,.3),-.05,.002,.025)
# marigolds: ruffled stacked petals
def flower(r,n,k):
    v=[(0,0,.0)];N=n*6
    for i in range(N):
        a=i/N*2*math.pi;q=r*(.8+.2*abs(math.cos(a*n/2)));v.append((q*math.cos(a),q*math.sin(a),.3*r*(1 if i%2 else .4)))
    me=bpy.data.meshes.new('f');me.from_pydata(v,[],[(0,i+1,(i+1)%N+1) for i in range(N)]);me.materials.append(mat(k));return me
F={k:[flower(r,n,k) for r,n in[(.062,11),(.047,9),(.031,7)]] for k in('#FF8A00','#FFC21A')}
for i,(x,y) in enumerate(J['flowers']):
    k='#FF8A00' if i%2 else '#FFC21A'
    for j,me in enumerate(F[k]):link('f',me,((x-540)/250+R.uniform(-.006,.006),-.04-j*.018,(675-y)/250)).rotation_euler=(math.pi/2+R.uniform(-.15,.15),R.uniform(0,6),0)
# light
def area(loc,tgt,sx,sy,pw,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=pw;l.color=col;o=link('a',l,loc);o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-4,-5.5,5),(0,.4,0),1.1,1.1,520,(1,.95,.88));area((4,-7,1),(0,0,0),5,5,260,(.85,.88,1))
p=bpy.data.lights.new('p','POINT');p.energy=16;p.color=(1,.72,.35);p.shadow_soft_size=.25;link('p',p,(0,.86,.95))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;bg=next(n for n in t.nodes if n.type=='BACKGROUND');e=t.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(D+'/studio.hdr');t.links.new(e.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.35
c=bpy.data.cameras.new('c');co=link('c',c,(0,-9,0));co.rotation_euler=up;sc.camera=co;c.sensor_fit='HORIZONTAL';c.lens=36*9/4.32
r=sc.render;r.engine='CYCLES';sc.cycles.samples=S;sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.03;sc.cycles.max_bounces=5
sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.exposure=.42
r.resolution_x=W;r.resolution_y=H;r.filepath=out;bpy.ops.render.render(write_still=True)
