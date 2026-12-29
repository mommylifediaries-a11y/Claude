import json,math,random
from shapely.geometry import *
from shapely.ops import unary_union as U
from shapely.affinity import *
R=random.Random(4);L=[]
def add(name,g,d,col,t=5,foil=0):
    ps=[g] if g.geom_type=='Polygon' else [p for p in g.geoms if p.geom_type=='Polygon']
    L.append(dict(name=name,d=d,col=col,t=t,foil=foil,polys=[[list(p.exterior.coords)[:-1]]+[list(i.coords)[:-1] for i in p.interiors] for p in ps if p.area>3]))
C=lambda x,y,r:Point(x,y).buffer(r,24)
def ln(p,w):return LineString(p).buffer(w/2,8)
def arch(hw,top,spring,bot,n,r):
    # pointed arch side curve
    c=[]
    for i in range(61):
        a=i/60;x=hw*math.cos(a*math.pi/2)**.86;y=spring-(spring-top)*(math.sin(a*math.pi/2)**1.0*.86+.14*a**3);c.append((x,y))
    pts=[(540+x,y) for x,y in c]+[(540-x,y) for x,y in c[::-1]]
    base=Polygon([(540+hw,bot)]+pts+[(540-hw,bot)]);l=LineString(pts)
    return U([base]+[C(*l.interpolate((i+.5)/n,normalized=True).coords[0],r) for i in range(n)])
def petal(x,y,r,a,w=.3):return rotate(translate(scale(C(0,0,1),r/2,r*w/2),x+r*.62,y),a,origin=(x,y))
def rose(x,y,r,n=8,w=.42):return U([petal(x,y,r,i*360/n,w) for i in range(n)]+[C(x,y,r*.13)])
sheet=box(-160,-160,1240,1510)
cols=['#15297F','#4A2380','#9A2478','#DD3F62','#F9764A','#FFA843']
A=[(430,120,470,925,17,34),(386,172,490,1300,15,31),(342,222,510,1300,15,28),(300,270,530,1300,13,26),(260,316,550,1300,13,23)]
op=[arch(*a) for a in A]
front=sheet.difference(op[0])
# jaali cut-outs in the two upper corners
cuts=[]
safe=box(44,44,1036,900).difference(op[0].buffer(26))
def tryc(g):
    if safe.contains(g) and all(g.distance(c)>7 for c in cuts):cuts.append(g)
for s in(1,-1):
    f=lambda x:540+s*(x-540)
    for x,y,r in[(118,118,58),(262,92,34),(92,262,34)]:tryc(rose(f(x),y,r))
    for x in range(60,540,33):
        for y in range(60,470,33):
            k=((x+y)//33)%2;tryc(rotate(box(-8,-8,8,8),45).buffer(0) and translate(rotate(box(-8,-8,8,8),45),f(x),y) if k else C(f(x),y,6))
for y in range(500,900,40):
    for x in(66,1014):tryc(translate(scale(rotate(box(-9,-9,9,9),45),.8,1.2),x,y))
front=front.difference(U(cuts))
b=1306
front=front.difference(U([translate(rotate(box(-7,-7,7,7),45),x,b) if i%2 else C(x,b,5) for i,x in enumerate(range(60,1030,32))]))
add('front',front,0,cols[0],4);add('foil',sheet.difference(op[0].buffer(9)),.05,'#FFC858',2,1)
for i in range(1,5):
    g=sheet.difference(op[i]);add('a%d'%i,g,.05+i*.24,cols[i]);
    add('t%d'%i,op[i].buffer(0).difference(op[i].buffer(-5)).intersection(box(0,0,1080,900)),.05+i*.24-.03,'#FFCB66',2,1)
# sun and rays
sx,sy=540,560
rays=U([Polygon([(sx,sy),(sx+520*math.cos(a-.052),sy+520*math.sin(a-.052)),(sx+520*math.cos(a+.052),sy+520*math.sin(a+.052))]) for a in[i*math.pi/14 for i in range(28)]])
add('rays',rays,1.52,'#FFC04F');add('sun2',C(sx,sy,232),1.44,'#FFD36B');add('sun',C(sx,sy,200),1.36,'#FFF0B5')
# clouds
def cloud(x,y,s):return U([C(x-46*s,y,20*s),C(x-14*s,y-14*s,30*s),C(x+26*s,y-4*s,24*s),box(x-64*s,y,x+58*s,y+20*s).buffer(3)]).difference(box(x-200,y+16*s,x+200,y+200))
# skylines
def win(x,y,w,h):return U([box(x-w/2,y,x+w/2,y+h),C(x,y,w/2)])
def dome(x,y,r):
    p=[(x-r*.86,y),(x-r,y-r*.45),(x-r*.8,y-r*.95),(x-r*.35,y-r*1.3),(x,y-r*1.62),(x+r*.35,y-r*1.3),(x+r*.8,y-r*.95),(x+r,y-r*.45),(x+r*.86,y)]
    return U([Polygon(p).buffer(4).buffer(-2),ln([(x,y-r*1.5),(x,y-r*2.05)],3.5),C(x,y-r*1.85,4)])
def chhatri(x,y,w):
    return U([dome(x,y-w*.62,w*.4),box(x-w*.58,y-w*.68,x+w*.58,y-w*.58),box(x-w*.5,y-w*.6,x-w*.38,y),box(x+w*.38,y-w*.6,x+w*.5,y),box(x-w*.06,y-w*.6,x+w*.06,y),box(x-w*.55,y-w*.12,x+w*.55,y+2)])
def bld(x0,x1,y,top=None,rows=2,ww=15):
    g=box(x0,y,x1,1300);m=(x0+x1)/2;w=x1-x0
    g=U([g,box(x0-6,y,x1+6,y+9)]+[box(x,y-9,x+7,y+1) for x in range(int(x0),int(x1)-5,14)] )
    if top=='d':g=U([g,dome(m,y+1,w*.33)])
    if top=='c':g=U([g,chhatri(m,y+1,w*.52)])
    n=max(1,int(w//36));h=[]
    for r in range(rows):
        for i in range(n):h.append(win(x0+w*(i+.5)/n,y+36+r*52,ww,20))
    return g,h
def city(spec,d,col):
    g=[];h=[]
    for s in spec:a,b_=bld(*s);g.append(a);h+=b_
    add('city%s'%d,U(g).difference(U(h)),d,col)
city([(270,350,740,'c',4),(350,430,790,None,3),(430,500,745,'d',4),(500,590,800,None,2),(590,662,752,'d',4),(662,740,795,None,3),(740,820,735,'c',4)],.98,cols[4])
city([(200,300,800,'d',3),(300,392,850,None,2),(392,470,815,'c',2),(610,690,820,'c',2),(690,786,856,None,2),(786,890,795,'d',3)],.74,cols[3])
city([(130,262,850,'c',2),(262,350,893,None,1),(735,820,893,None,1),(820,950,846,'c',2)],.5,cols[2])
# rooftop + family (seen from behind)
roof=U([box(60,905,1020,1300)]+[box(x,893,x+16,907) for x in range(70,1010,30)])
def person(x,y,h,kind,arm=None):
    u=h/100;g=[C(x,y-90*u,9.2*u),box(x-3*u,y-83*u,x+3*u,y-74*u)]
    if kind=='mum':
        g+=[C(x+1*u,y-99*u,5.6*u),Polygon([(x-9*u,y-71*u),(x+9*u,y-71*u),(x+7*u,y-50*u),(x+16*u,y),(x-16*u,y),(x-7*u,y-50*u)]).buffer(4*u),Polygon([(x+4*u,y-75*u),(x+15*u,y-72*u),(x+27*u,y-20*u),(x+16*u,y-26*u)]).buffer(1.5*u)]
    else:
        g+=[Polygon([(x-10*u,y-71*u),(x+10*u,y-71*u),(x+9*u,y-30*u),(x-9*u,y-30*u)]).buffer(5*u),ln([(x-7*u,y-32*u),(x-8*u,y)],10*u),ln([(x+7*u,y-32*u),(x+8*u,y)],10*u)]
        if kind=='girl':g+=[C(x-9*u,y-95*u,5*u),C(x+9*u,y-95*u,5*u),Polygon([(x-13*u,y-55*u),(x+13*u,y-55*u),(x+21*u,y-22*u),(x-21*u,y-22*u)]).buffer(2*u)]
    for p in arm or []:g.append(ln([(x+a*u,y+b*u) for a,b in p],7*u))
    return U(g).buffer(1.1*u).buffer(-2.2*u).buffer(1.1*u).union(g[0])
fam=U([person(462,900,150,'mum',[[(-12,-70),(-19,-50),(-13,-35)],[(12,-70),(20,-55),(29,-40)]]),person(622,900,162,'dad',[[(14,-70),(21,-50),(20,-32)],[(-14,-70),(-22,-52),(-29,-40)]]),person(540,900,102,'girl',[[(-13,-70),(-22,-62),(-34,-59)],[(13,-70),(19,-90),(14,-112)]])])
add('fam',U([roof,fam]),.26,'#2A1552')
# fireworks
def burst(x,y,r,n,d,c1,c2):
    def ray(a,r0,r1,w):
        ca,sa=math.cos(a),math.sin(a);return U([Polygon([(x+r0*ca,y+r0*sa),(x+r1*ca-w*sa,y+r1*sa+w*ca),(x+(r1+w*1.6)*ca,y+(r1+w*1.6)*sa),(x+r1*ca+w*sa,y+r1*sa-w*ca)])])
    add('fw',U([ray(i*2*math.pi/n,r*.2,r*.86,r*.05) for i in range(n)]+[C(x+r*1.06*math.cos(i*2*math.pi/n),y+r*1.06*math.sin(i*2*math.pi/n),r*.045) for i in range(n)]),d,c1,3)
    add('fw2',U([ray((i+.5)*2*math.pi/n,r*.14,r*.56,r*.045) for i in range(n)]+[C(x+r*.74*math.cos((i+.5)*2*math.pi/n),y+r*.74*math.sin((i+.5)*2*math.pi/n),r*.035) for i in range(n)]),d-.05,c2,3)
burst(716,386,92,14,.42,'#FFF3D8','#E4264F');burst(368,424,74,12,.66,'#E4264F','#FFF3D8');burst(540,292,66,12,.84,'#FFF3D8','#C81E8B')
# marigold garlands on front
g=[]
def gar(p0,p1,sag,n):
    for i in range(n+1):
        a=i/n;g.append((p0[0]+(p1[0]-p0[0])*a,p0[1]+(p1[1]-p0[1])*a+sag*4*a*(1-a)))
for s_ in(1,-1):
    f=lambda x:540+s_*(x-540)
    for i in range(20):g.append((f(106),412+i*24))
    for i in range(14):g.append((f(148),312+i*24))
json.dump(dict(layers=L,flowers=g),open('shapes.json','w'))
