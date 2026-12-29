"""Depot 9. Model in cm, bake via dress_maps.py, emit the usual metre-space FBXs."""
import bpy, sys, json, random, math
from math import pi, tau, sin, cos, radians as rd
from mathutils import Vector as V, Matrix, Euler
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import wckit as w, scenery_io as io
S=(-1,1)
O=(0,0,0)
Z=V((0,0,1))
assets={}
def part(size):
    def reg(f):
        assets[f.__name__]=(f,size)
        return f
    return reg
def put(o,k):
    bits.append((o,k))
    return o
def B(k,p,d,b=.28,r=O,n=1,t=None):
    return put(w.box(d,p,None,b,n,tuple(map(rd,r)),t),k)
def C(k,p,a,h,axis='Z',n=12,end=None,b=0):
    return put(w.cyl(a,h,p,None,axis,n,b,end),k)
def L(k,p,prof,axis='Z',n=20):
    return put(w.lathe(prof,None,n,axis,p),k)
def P(k,pt,d,p=O,plane='YZ',b=.12):
    return put(w.poly(pt,d,None,plane,p,b,1),k)
def R(k,p,q,r,n=8,rect=None):
    v=V(q)-V(p);mid=(V(q)+V(p))*.5
    o=C(k,mid,r,v.length,n=n) if rect is None else B(k,mid,(*rect,v.length),r)
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    return o
def mesh(k,v,f):
    m=bpy.data.meshes.new(k);m.from_pydata(v,[],f);m.update()
    return put(w._obj(k,m,None),k)
def hose(k,pts,r,n=8):
    # Parallel transport along sampled centreline, including the two end caps.
    pts=list(map(V,pts));vs=[];fs=[];u=None
    for i,p in enumerate(pts):
        axis=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        if u is None:u=axis.orthogonal()
        u=(u-axis*axis.dot(u)).normalized();v=axis.cross(u)
        for j in range(n):
            a=tau*j/n;vs.append(p+r*(cos(a)*u+sin(a)*v))
            if i:
                l=i*n+j;h=i*n+(j+1)%n;fs.append((l-n,h-n,h,l))
    fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
    return mesh(k,vs,fs)
def curve(k,pts,r,n=8,steps=4):
    from mathutils.geometry import interpolate_bezier
    a=list(map(V,pts));out=[]
    for i in range(len(a)-1):
        p,q=a[i:i+2];out+=interpolate_bezier(p,p+(q-a[max(i-1,0)])/6,q-(a[min(i+2,len(a)-1)]-p)/6,q,steps+1)[:-1]
    hose(k,out+[a[-1]],r,n)
def group(i,p,ang=0):
    m=Matrix.Translation(p)@Matrix.Rotation(rd(ang),4,'Z')
    for o,k in bits[i:]:
        o.matrix_world=m@Matrix.LocRotScale(o.location,o.rotation_euler,o.scale)
def bolt(p,a='X',r=.82,k='silver'):
    C(k,p,r,.65,a,6)
def plate(k,x,y,z,width,height,angle=0):
    # The label is a mapped face. Direction +X, screen right +Y.
    B('@'+k,(x,y,z),(.13,width,height),0,(angle,0,0))
def wheel(p,r=5,axis='Y',width=3):
    x,y,z=p
    C('black',p,r,width,axis,18,b=.35)
    C('steel',p,.64*r,width+.4,axis,14)
    C('silver',p,.27*r,width+.9,axis,8)
def feet(x,y,z):
    for s in S:
        for t in S:
            B('green',(x*s,y*t,z/2+1),(5,5,z-2),.5)
            B('black',(x*s,y*t,1),(6,6,2),.3)
            for h in [z-6,21]:bolt(((x+2.5)*s,y*t,h))
def can(x,y,z,ang=0):
    i=len(bits)
    B('olive',(0,0,9),(16,32,18),.8,n=2)
    for h in [1,17.8]:B('green',(0,0,h),(16.7,32.7,1.5),.3)
    B('olive',(0,0,19.1),(16.5,32.4,1.4),.45)
    for d in S:
        B('steel',(0,16.45*d,15),(7,1,8))
        C('silver',(0,17*d,16),.65,8,'X',12)
        for j in S:bolt((j*2,17*d,12),'Y',.52)
        for j in S:B('olive',(8*d,j*12,9),(1,1.5,11))
    hose('steel',[(0,-6,19),(0,-6,21),(0,-5,22),(0,5,22),(0,6,21),(0,6,19)],.52,6)
    plate('empty',8.08,0,10,19,7)
    group(i,(x,y,z),ang)
@part(2048)
def Bench():
    feet(29,82,85)
    for s in S:
        B('green',(29*s,0,81),(5.4,170,9))
        B('steel',(0,82*s,81),(60,5,9))
        B('green',(29*s,0,21),(5.2,165,5))
    for j in range(5):B('oak'+str(j%3),((j-2)*14.4,0,88),(14.18,182,6),.55,n=2)
    for j in range(4):B('oak1',((j-1.5)*12,0,23),(11.8,160,3))
    for j in range(3):can(-2,-53+j*38,24.5,(-3,4,-2)[j])
    B('steel',(-30,0,96),(3,180,10))
    for y in [-78,-55,55,78]:
        bolt((29,y,91),'Z',1.3);bolt((-29,y,91),'Z',1.3)
    # Bench vice with swivel plate, moving jaw and sliding tommy bar
    for h,r,k in [(92,12,'steel'),(94,10,'blue'),(97,8,'blue')]:C(k,(20,-61,h),r,3,n=22)
    B('blue',(20,-61,102),(27,14,10),1.6,n=2)
    C('steel',(27,-61,102),3.8,33,'X',18)
    for x in [12,32]:
        B('blue',(x,-61,108),(6,18,13),1,n=2)
        B('silver',(x+(3 if x==12 else -3),-61,112),(1.4,18,4),.25)
    C('blue',(44,-61,102),4.4,5,'X',18)
    R('silver',(44,-69,92),(44,-52,117),.83)
    for y,z in [(-69,92),(-52,117)]:C('steel',(44,y,z),1.65,2.8)
    # Stripped action lies on a rubber mat. Empty magazine well and separated fore-end.
    B('black',(5,17,91.3),(42,107,.6))
    P('walnut',[(-32,18),(-31,5),(-12,5),(-4,2),(5,3),(5,10),(-7,10),(-24,16)],4,(0,0,93.6),'XY',.6)
    B('black',(-31.7,11,94),(2.3,14,4),.55)
    B('walnut',(-19,10,96),(13,6,1.4),.67,(0,0,-6),2)
    for i in range(7):B('steel',(-32.6,6+i*1.7,94),(.8,.34,3.3),.1)
    B('gun',(16,6,94),(31,8,5),.7,n=2)
    B('steel',(17,5,96.5),(18,3.6,.8))
    B('black',(20,5,97),(10,2.8,.3))
    for x in [3,7,25,29]:bolt((x,8.5,96.6),'Z',.45)
    for x in [9,11,13,15]:B('gun',(x,2.3,97),(.46,1.5,1.2),.1)
    C('silver',(16,4.8,97.2),.55,7,'X')
    hose('gun',[(14,9,94),(14,10,94),(13,12,94)],.32)
    P('walnut',[(5,8),(10,9),(8,19),(3,20)],3.5,(0,0,94),'XY')
    hose('gun',[(10,9,94),(11,14,94),(17,14,94),(18,9,94)],.48)
    for y in [4.5,7.4]:C('gun',(47,y,94),1.06 if y<6 else .63,39 if y<6 else 31,'X')
    for x in [32,54,62]:C('steel',(x,4.5,94),1.66,2,'X')
    B('gun',(61,3,94),(2.3,5,1.6))
    B('walnut',(41,-8,93.8),(23,6,4.8),1.6,(0,0,5),3)
    for i in range(6):B('black',(34+i*2.5,-8.5+i*.2,96.2),(.8,3,.2),.07)
    # Rotate the rifle components from the long X direction onto the bench.
    for i,(o,k) in enumerate(bits):
        if k=='walnut':group(i,(12,1,0),90);break
    for j in range(3):
        y=28+j*2.4
        C('silver',(24+j*4,y,92.15),.49,16,'Y')
        C('red' if j==1 else 'ochre',(24+j*4,y-7,92.78),1.42,7,'Y',12,b=.36)
    for j in range(2):
        C('cream',(-17,63+j*12,100),4.4,18,n=18)
        C('steel',(-17,63+j*12,109.6),3.9,1.4)
        C('red',(-17,63+j*12,111),1.4,2.3)
    plate('repair',31.8,0,81,47,7)
    for i in range(5):
        x=-22+(i%2)*5;y=-50+i*7
        L('steel',(x,y,91),[(.63,0),(1.4,0),(1.4,.46),(.63,.46),(.63,0)],n=10)
    for i in range(7):
        x=-17-i*.54;y=22+4*i
        B('silver',(x,y,91.5),(8,.73,.68),.13,(0,0,9+i*1.8))
        C('gun',(x-4,y-1,91.7),.88,1.4,n=8)
@part(2048)
def Chest():
    for x in [-19,19]:
        for y in [-32,32]:
            wheel((x,y,5));B('steel',(x,y,10),(8,5,5))
    B('red',(0,0,49),(50,76,74),1.6,n=3)
    B('black',(25,0,49),(1,70,69))
    for j,(z,h) in enumerate([(23,16),(39,14),(52,10),(62,8),(71,8),(80,8)]):
        x=25+(8 if j==3 else 0)
        B('scarlet',(x,0,z),(4,67,h-1),.42,n=2)
        if j==3:
            B('steel',(29,0,58),(8,66,1))
            for s in S:B('red',(29,33*s,62),(9,1,7))
            for u in range(6):C('silver',(29,u*5,60),1.55,4,n=10)
        B('steel',(x+2,0,z+h*.5-2),(3,61,2.3),.4)
        B('silver',(x+3.6,0,z+h*.5-2),(1,59,.85))
        plate('tab',x+2.13,-24,z-1.5,9,2.6)
    for t in S:
        B('steel',(24,36*t,49),(3,3,70))
        for h in [19,47,80]:bolt((25.7,36*t,h))
        curve('silver',[(-14,37*t,76),(-13,44*t,76),(13,44*t,76),(14,37*t,76)],1.35)
    B('black',(0,0,87),(52,78,3),.8,n=2)
    B('steel',(0,0,89),(49,75,1.2))
    for j in range(9):
        x=-14+j*3.7;r=1.7-j*.085
        L('silver',(x,23,89.6),[(0,0),(r,0),(r,4),(r*.68,4),(r*.68,2),(0,2)],n=12)
    for j in range(3):
        x=-13+j*10
        B('silver',(x,-8,90.4),(1.8,19,.9))
        for s in S:L('steel',(x,-8+s*10,89.6),[(1.3,0),(2.4,0),(2.4,1.6),(1.3,1.6),(1.3,0)],n=10)
    plate('tag',27.1,14,23,22,8,-4)
@part(2048)
def Cans():
    for i,(x,y,z,a) in enumerate([(-10,-18,0,0),(10,-18,0,-3),(-10,18,0,5),(10,18,0,2),(0,-14,22,87),(0,13,22,93)]):can(x,y,z,a)
def crate(x,y,z,a,broken=False):
    start=len(bits)
    for j in range(4):B('oak'+str(j%3),(-17.7+11.8*j,0,2),(11.6,84,4))
    for s in S:
        for j in range(3):
            h=9+j*10
            B('oak'+str((j+1)%3),(0,s*40,h),(42,3.6,9.9))
            if broken and s==1 and j>0:
                for t in S:
                    P('oak'+str(j),[(t*42,h-4.8),(t*42,h+4.8),(t*15,h+4.8),(t*23,h+1),(t*9,h-.6),(t*18,h-2),(t*12,h-4.8)],3.7,(22,0,0))
            else:B('oak'+str(j),(s*22,0,h),(3.8,84,9.8))
        for t in S:
            B('oak1',(s*25,t*31,19),(3.4,7,30))
            for h in (7,19,30):bolt((s*26.7,t*31,h),'X',.76,'steel')
            B('steel',(s*18,t*42,19),(6,1,29))
        hose('rope',[(-10,s*42,24),(-9,s*46,21),(0,s*47,18),(9,s*46,21),(10,s*42,24)],1.12)
        if not broken:
            for j in range(2):B('oak'+str(j),(s*(6+12*j),0,35.6),(11.9,84,3.2))
            for t in S:B('steel',(s*25,t*31,33),(4.4,3.6,8))
            B('green',(0,s*31,37.5),(53,3.5,.6),.1)
        else:
            for j in range(3):B('oak'+str(j),(s*12,j*3-6,7+j*4),(7,61,2.6),.2,(3,j*4,(-1)**j*12))
    if not broken:plate('crate',23.97,0,19,47,9.3)
    else:plate('lot',23.97,0,9,46,7)
    group(start,(x,y,z),a)
@part(2048)
def Crates():
    crate(-28,0,0,0);crate(28,0,0,-1);crate(1,-5,37.8,5)
@part(1024)
def Broken():
    crate(0,0,0,0,True)
@part(2048)
def Tarp():
    # A draped superellipse with radiating folds and compressed rope channels.
    random.seed(92)
    for x in [-47,0,47]:B('oak0',(x,0,5),(11,98,10))
    for j in range(7):B('oak1',(0,(j-3)*14,11.5),(120,13.5,3))
    B('olive',(0,0,48),(96,73,70),1)
    v=[];f=[];count=112
    def pos(a,h,rad):
        x=math.copysign(abs(cos(a))**.31,cos(a));y=math.copysign(abs(sin(a))**.31,sin(a))
        fold=sin(33*a+.055*h)+.66*sin(56*a-.1*h)+.44*cos(13*a+.17*h)
        edge=(1-h/99);d=rad*(1+.028*fold*(.32+edge)+.037*edge)
        return (58.8*x*d,47*y*d,h+edge*(2.1*sin(7*a)+1.2*cos(23*a))+1.15*rad*sin(4*a+.06*h))
    rows=[(14,1),(15,1.01),(17,1),(23,1),(32,1),(43,1),(54,1),(63,1),(72,1),(80,1),(86,.99),(90,.96),(92,.90),(93,.8),(93,.6),(93,.36),(93,.16)]
    for j,(h,r) in enumerate(rows):
        for i in range(count):
            v.append(pos(tau*i/count,h,r))
            a=j*count+i;b=j*count+(i+1)%count
            if j:f.append((a-count,b-count,b,a))
    f+=[tuple(range(len(v)-count,len(v))),tuple(reversed(range(count)))]
    mesh('canvas',v,f)
    for x in [-37,37]:
        curve('rope',[(x,-46,9),(x,-49,16),(x,-48,62),(x,-48,81),(x,-46,89.8),(x,-36,94),(x,0,93.8),(x,36,94),(x,46,89.8),(x,48,81),(x,48,62),(x,49,16),(x,46,9)],1.13,8,4)
    for y in [-28,28]:
        curve('rope',[(-55,y,7),(-62,y,16),(-60,y,63),(-60,y,80),(-57,y,90.5),(-47,y,94),(-34,y,95),(0,y,94),(34,y,95),(47,y,94),(57,y,90.5),(60,y,80),(60,y,63),(62,y,16),(55,y,7)],1.13)
        for j in range(4):C('rope',(62,y,25+2*j),2.3,2,n=10)
    plate('tag',63.4,21,22,13,9,-12)
    R('rope',(63,28,28),(63.4,24,25),.4)

@part(2048)
def Generator():
    for s in S:
        for t in S:B('black',(26*s,39*t,3.5),(8,10,7))
        curve('steel',[(28*s,0,7),(28*s,-40,7),(28*s,-47,12),(28*s,-47,63),(28*s,-40,70),(28*s,40,70),(28*s,47,63),(28*s,47,12),(28*s,40,7),(28*s,0,7)],2.4,10)
        for h in [9,69]:R('steel',(-28,41*s,h),(28,41*s,h),2.2,12)
        B('green',(0,32*s,11),(57,7,5))
    B('ochre',(0,0,60),(52,81,17),3,n=3)
    B('rust',(0,0,58),(53,82,1.5))
    C('steel',(8,-26,70),7,3,n=24,b=.45)
    for j in range(8):
        a=tau*j/8;C('black',(8+6.4*cos(a),-26+6.4*sin(a),70.5),.8,2,n=6)
    B('red',(0,-19,33),(38,35,39),4,n=3)
    C('black',(20,-19,33),16,5,'X',32,b=.6)
    C('red',(22.6,-19,33),14.4,1,'X',32)
    for j in range(17):
        a=tau*j/17;B('black',(23.2,-19+10*cos(a),33+10*sin(a)),(.6,7,1.7),.22,(j*360/17+19,0,0))
    C('cream',(23.5,-19,33),5,.5,'X',20)
    C('grey',(0,19,32),17,35,'Y',28)
    for j in range(7):C('steel',(0,5+j*3.5,32),18.7,1.5,'Y',22)
    B('green',(21,20,36),(10,37,28),1.4,n=2)
    B('black',(26,20,36),(1.2,34,25))
    for j in [11,26]:
        C('ochre',(27,j,32),5,2,'X',16)
        C('steel',(28,j,32),4,3,'X',16)
        for d in S:C('black',(29.6,j+d*1.6,32),.68,.6,'X',8)
    B('cream',(27,12,43),(2,12,6));B('red',(28,26,43),(3,5,5))
    plate('power',26.2,0,63,55,8)
    curve('black',[(30,11,32),(35,11,32),(41,18,11),(44,28,2.2),(40,49,1.7),(27,53,1.4),(9,47,1.6),(4,57,1.6),(12,69,1.8)],1.26)
    C('black',(31,11,32),3.6,5,'X')
    R('ochre',(12,69,1.9),(16,73,1.9),1.9)
    B('steel',(-17,1,41),(14,23,18),1.2)
    curve('rust',[(-21,2,43),(-31,2,46),(-32,-8,49),(-32,-26,49)],2.2,12)
@part(1024)
def Coil():
    pts=[]
    for j in range(131):
        a=tau*j/32;r=18+j*.092
        pts.append((r*cos(a),r*sin(a)*.79,1.81+.12*sin(2*a)))
    hose('black',pts,1.26,8)
    for i in [0,-1]:
        a=V(pts[i]);v=(a-V(pts[1 if not i else -2])).normalized()
        R('brass',a,a+v*5,1.8);R('steel',a+v*5,a+v*8,1.55)
    for t in S:B('ochre',(0,t*19,3.18),(2.5,12,.4),.1)
@part(2048)
def Jack():
    for t in S:
        y=21*t
        P('ochre',[(-55,6),(-55,28),(-42,28),(-29,12),(56,12),(70,9),(73,6)],16,(0,y,0),'XZ',.7)
        B('rust',(10,y,6),(76,12,1))
        for x in [52,61]:
            wheel((x,y,4),4,'Y',11)
            for d in S:bolt((x,y+8.1*d,8),'Y',1.35)
        B('ochre',(-45,y,23),(6,17,30),.7,(0,14,0),2)
        wheel((-60,7*t,9),9,'Y',6)
        R('steel',(-63,7*t,10),(-52,7*t,27),.45,rect=(5,7))
        C('steel',(-46,y,30),2.5,18,'Y',12)
    B('ochre',(-47,0,33),(13,56,13),1.3,n=2)
    B('steel',(-57,0,20),(16,27,6),.8)
    C('steel',(-59,0,30),7.6,20,n=20,b=.6)
    C('silver',(-59,0,43),4.6,13,n=18)
    C('steel',(-59,0,48),4.2,19,'Y',18)
    for d in S:bolt((-59,9.8*d,48),'Y',2.8)
    R('black',(-59,0,45),(-78,0,101),2.25,14)
    curve('black',[(-78,0,101),(-79,-15,105),(-81,-17,118),(-82,-13,123),(-82,13,123),(-81,17,118),(-79,15,105),(-78,0,101)],1.8,12)
    C('grey',(-82,0,123),2.35,21,'Y',16)
    B('grey',(-78,0,102),(6,7,8),1.3,n=2)
    C('silver',(-78,0,104),1.6,8,'X',12)
    R('red',(-78,0,104),(-81,7,117),1.2)
    for i in range(10):C('steel',(-68-i*.8,0,71+i*2.4),2.6,.95,n=12)
    plate('jack',-40.4,0,33,30,8)
@part(2048)
def Chair():
    for j in range(5):
        i=len(bits)
        for s in S:wheel((29,2.2*s,3.6),3.6,'Y',2.6)
        C('steel',(29,0,8),1.6,4)
        R('black',(29,0,9),(0,0,15),.62,rect=(5,4))
        group(i,O,72*j)
    L('black',O,[(0,7),(6,7),(6,15),(5,17),(5,26),(0,26)])
    C('silver',(0,0,31),3.6,16,n=22)
    B('steel',(0,0,38),(26,22,6),1)
    B('black',(0,0,43),(47,50,6),2,n=3)
    B('vinyl',(0,0,48),(49,52,10),4,n=5)
    B('olive',(0,0,48),(49.2,52.2,1),.44,n=2)
    R('steel',(-13,0,37),(-27,0,43),.52,rect=(9,5))
    R('black',(-27,0,42),(-33,0,83),1,rect=(8,5))
    B('black',(-29,0,76),(6,47,44),2,(0,-9,0),3)
    B('vinyl',(-24,0,76),(10,49,43),4,(0,-9,0),5)
    for s in S:
        curve('black',[(-12,s*20,42),(-12,s*28,44),(-10,s*28,63),(14,s*28,65)],1.65)
        B('black',(1,s*28,66),(33,6,4),1.8,n=3)
        for j in range(3):bolt((-19.2-(j-1)*1.9,s*12,76+(j-1)*12),'X',1.1,'olive')
    for y in [-16,-11]:B('duct',(0,y,53.1),(42,5,.22),.08,(0,0,5))
    R('silver',(0,0,38),(7,30,35),.6);C('black',(7,29,35),1.7,9,'Y')
@part(2048)
def Board():
    for s in S:
        B('green',(-3,s*57,101),(6,6,201),.6)
        B('steel',(-3,s*57,3),(39,15,6),.6)
        for x in [-16,11]:
            bolt((x,57*s,6),'Z',1.47)
            R('steel',(x,s*57,6),(-3,s*57,31),.2,rect=(3.5,3.5))
    B('cork',(1,0,149),(4,143,99),1)
    for s in S:
        B('oak2',(2,s*71,149),(6,5,103))
        B('oak1',(2,0,149+49*s),(6,143,5))
        for t in S:bolt((5,71*s,149+48*t),'X',1.3)
    B('green',(5,0,201),(27,154,4),.6,(0,7,0))
    B('steel',(18,0,198),(2,154,4))
    plate('official',3.2,0,184,128,18)
    for i,(y,z,a,width,h,k) in enumerate([(-43,141,4,40,55,'memo'),(1,141,-3,39,55,'rota'),(44,147,3,38,43,'lost'),(49,115,-6,28,14,'tag')]):
        plate(k,3.4,y,z,width,h,a)
        for s in S:
            C('red' if i%2 else 'ochre',(3.9,y+s*(width/2-3)-sin(rd(a))*h*.44,z+h*.43+s*sin(rd(a))*width*.42),.77,.9,'X',10,b=.16)
    B('steel',(7,0,99),(16,146,3))
    for j in range(4):C('cream',(9,j*21-30,101.5),1,13,'Y',8)
    for j in range(9):bolt((5.2,-60+j*15,100))
    for s in S:
        C('steel',(0,67*s,205),3,4,n=16,b=.45)
        B('green',(0,67*s,207),(8,8,2),.75,n=2)
        for j in range(3):bolt((6,s*71,115+32*j),'X',1.1)
@part(1024)
def Sign():
    B('steel',(0,0,84),(5.6,5.6,168),.45)
    B('grey',(0,0,4),(40,40,8),1.4,n=2,t=(.76,.76))
    for x in [-11,11]:
        for y in [-11,11]:bolt((x,y,8),'Z',1.8)
    for j in range(8):C('black',(2.88,0,17+j*9),.61,.3,'X',8)
    for z in (120,162):B('rust',(3,0,z),(3,68,4))
    B('cream',(5.2,0,141),(1.6,84,65),.6,n=2)
    plate('safe',6.1,0,141,82,63)
    for s in S:
        for t in S:bolt((6.2,38*s,141+27*t),'X',1)
@part(2048)
def Tea():
    for s in S:
        for t in S:
            R('grey',(-29*s,t*58,3),(29*s,t*58,73),1.8,12)
            C('black',(s*29,t*58,2.5),2.3,5,n=12)
        C('steel',(0,s*58,38),3.7,6,'Y',16)
        R('steel',(s*22,-58,12),(s*22,58,12),1.45)
        B('green',(s*29,0,72),(4,140,5))
    B('cream',(0,0,76),(71,153,5),1.45,n=3)
    B('steel',(0,0,75),(71.2,153.2,1.6),.65,n=2)
    # Enamel kettle and chipped mugs, tea surface and wire handles.
    L('blue',(-10,-41,78.5),[(0,0),(11,0),(13,2),(13,9),(11,15),(8,18),(8,19),(0,19)],n=36)
    C('black',(-10,-41,98),9,1.5,n=26,b=.32)
    C('black',(-10,-41,100),2.6,3,n=16)
    curve('black',[(-10,-52,89),(-10,-55,102),(-10,-49,110),(-10,-33,110),(-10,-27,102),(-10,-30,89)],1.45,10)
    curve('blue',[(0,-41,84),(6,-41,87),(10,-41,96),(15,-41,97)],2.5,12)
    C('black',(15.1,-41,97),1.9,.4,'X',12)
    for x,y,k in [(18,-27,'cream'),(12,42,'blue'),(20,11,'cream')]:
        L(k,(x,y,78.5),[(0,0),(4.1,0),(4.6,1),(4.6,10),(4.15,10),(4.15,1),(0,1)],n=20)
        L('black',(x,y,88.5),[(4.07,-.2),(4.73,-.2),(4.73,.2),(4.07,.2),(4.07,-.2)],n=20)
        C('rust',(x,y,87.55),4.09,.2,n=20)
        curve(k,[(x,y+4,86.5),(x,y+8,86.2),(x,y+8,82),(x,y+4,81)],.62,7)
    B('black',(-17,45,91),(18,41,25),1.65,n=3)
    B('green',(-8,45,91),(2,39,23),.8,n=2)
    C('black',(-6.7,38,91),9.7,1,'X',28)
    for j in range(-6,7):B('grey',(-6,38,91+j*1.4),(.5,2*math.sqrt(89-(j*1.4)**2),.54),.08)
    for y in [53,60]:C('silver',(-6,y,86),2.65,3,'X',16,b=.24)
    plate('dial',-6.85,56,96,14,6)
    R('silver',(-19,61,101),(-21,66,137),.36)
    hose('black',[(-17,30,103),(-17,30,111),(-17,60,111),(-17,60,103)],1.2)
    for j in range(3):B('paper',(0,-4,78.65+j*.13),(25,17,.12),0,(0,0,j*8))
    plate('break',35.75,0,75,58,4)
@part(1024)
def Bin():
    L('green',O,[(0,0),(20,0),(23,3),(27,69),(28,69),(28,72),(25,72),(23,55),(0,55)],n=22)
    for j in range(14):
        a=tau*j/14;R('grey',(22.5*cos(a),22.5*sin(a),6),(26.5*cos(a),26.5*sin(a),67),.77,6)
    for z in [8,64]:C('steel',(0,0,z),23.8 if z==8 else 27.3,1.7,n=24)
    random.seed(12)
    for j in range(13):
        a=tau*j/13;h=random.uniform(20,42)
        B(['card','paper','oak1'][j%3],(16*cos(a),16*sin(a),62+h*.42),(random.uniform(11,19),2,h),.2,(random.uniform(-23,23),random.uniform(-24,24),j*360/13))
    B('card',(0,0,83),(24,22,24),.26,(12,8,4))
    plate('waste',27.2,0,49,23,14)
@part(1024)
def Sweep():
    L('ochre',O,[(0,0),(12,0),(16,28),(17,28),(17,30),(15,30),(11,2),(0,2)],n=22)
    C('grey',(0,0,15),13.6,.4,n=22)
    curve('steel',[(0,-16,26),(14,-12,16),(16,0,12),(14,12,16),(0,16,26)],.54,6)
    R('oak1',(23,3,8),(-6,3,134),1.55,12)
    B('green',(23,3,9),(7,36,5),.6)
    for j in range(12):B('rope',(23,3+(j-5.5)*3,3.7),(7,2.86,7.4),.24,t=(.7,.83))
    for j in range(3):C('green',(-5+j*.58,3,130-j*2.5),1.8,1.5,n=10)
@part(1024)
def Cone():
    B('black',(0,0,2.5),(38,38,5),1.4,n=3)
    for i,(h,r,z,q) in enumerate([(5,15,9,14),(9,14,25,10.8),(25,10.8,34,9),(34,9,43,7.2),(43,7.2,51,5.6),(51,5.6,62,3.4)]):
        L('cream' if i in (2,4) else 'orange',O,[(r,h),(q,z)],n=24)
    L('orange',O,[(3.4,62),(3.4,63),(2.4,63),(2.4,58),(0,58)],n=24)
    C('black',(0,0,58.2),2.4,.2,n=20)
    for s in S:
        for t in S:C('grey',(14*s,14*t,5.1),1.7,.45,n=10)
@part(1024)
def Drain():
    B('black',(0,0,.18),(46,78,.36),.14)
    for s in S:
        B('rust',(s*21,0,.53),(4,78,.56),.16)
        B('steel',(0,s*37,.53),(39,4,.56),.18)
        for t in S:bolt((s*21,t*36,.69),'Z',1.28)
    for i in range(15):B('steel',(0,(i-7)*4.7,.51),(38,2.5,.65),.2)
    B('steel',(0,0,.6),(3,72,.62))
@part(1024)
def Spill():
    random.seed(54)
    for j in range(36):
        a=random.random()*tau;d=random.uniform(.62,1.56) if j else 0
        r=random.uniform(.65,6) if j else 40
        m=68 if j==0 else 10
        p=[(0,0,0)]
        for i in range(m):
            t=tau*i/m;size=r*(1+.14*sin(5*t)+.11*cos(3*t)+random.uniform(-.07,.07))
            p.append((size*cos(t),size*.64*sin(t),0))
        o=mesh('oil' if j%4==0 else 'stain',p,[(0,i+1,(i+1)%m+1) for i in range(m)])
        o.location=(50*d*cos(a),31*d*sin(a),j*.0014)
@part(1024)
def Paint():
    random.seed(216)
    # Deliberate holes, worn lips and islands of surviving paint.
    def stroke(x,y,ln,w,a,k):
        u=-ln*.5
        while u<ln*.5-.6:
            h=min(random.uniform(2,19),ln*.5-u)
            if random.random()>.10 or k=='ivory':
                p=[(u,h1*w*.48,0) for h1 in (-1,1)]
                p+=[(u+h*.52,w*random.uniform(.28,.5),0),(u+h,w*.43,0),(u+h,-w*.46,0),(u+h*.45,-w*random.uniform(.26,.5),0)]
                o=mesh(k,p,[(5,4,3,2,1,0)]);o.location=(x,y,.015 if a else 0);o.rotation_euler.z=rd(a)
            u+=h+random.uniform(.05,.7)
    for s in S:stroke(0,34*s,173,6,0,'ochre')
    stroke(-5,0,82,10,0,'ivory')
    for s in S:stroke(30,9*s,29,10,-s*44,'ivory')

@part(2048)
def Brass():
    # Recover the six silhouette stations from the depot's own spent case.
    path=Path(w.EXPORT)/'Case_556'/'SM_Case_556.fbx'
    bpy.ops.import_scene.fbx(filepath=str(path),use_image_search=False)
    src,=bpy.context.selected_objects
    pts=[(src.matrix_world@p.co)*100 for p in src.data.vertices]
    bpy.data.objects.remove(src,do_unlink=True)
    rings={}
    for p in pts:
        z=round(p.z,4);rings.setdefault(z,set()).add(round(math.hypot(p.x,p.y),4))
    H=max(rings);assert 4.46<H<4.48
    profile=[(max(rings[h]),h) for h in (0,.365,3.65,3.96,H)]
    profile.append((min(rings[H]),H))
    random.seed(398)
    # Rejection against capsule spines prevents the flat, single-layer drift intersecting itself.
    accepted=[];vs=[];fs=[];inside=[];fi=[]
    for trial in range(14000):
        x=random.gauss(0,22);y=random.gauss(0,13);a=random.random()*pi
        if abs(x)>56 or abs(y)>32:continue
        u=V((cos(a),sin(a),0));v=V((-sin(a),cos(a),0));p=V((x,y,.48))-u*H/2
        line=[p+u*j*H/9 for j in range(10)]
        if any((x-xx)**2+(y-yy)**2<31 and any((q-r).length_squared<1.04 for q in line for r in test) for xx,yy,test in accepted):continue
        accepted.append((x,y,line));start=len(vs)
        for i,(r,h) in enumerate(profile):
            for j in range(6):
                t=tau*j/6+.5*pi
                vs.append(p+v*(r*cos(t))+Z*(r*sin(t))+u*h)
                if i:
                    l=start+i*6+j;g=start+i*6+(j+1)%6
                    fs.append((l-6,g-6,g,l))
        fs.append(tuple(reversed(range(start,start+6))))
        b=len(inside);inside.extend([vs[-6+j]-u*.05 for j in range(6)]);fi.append(tuple(range(b,b+6)))
        if len(accepted)==216:break
    assert len(accepted)==216
    mesh('brass',vs,fs);mesh('black',inside,fi)
def assemble(name):
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    keys=list(dict.fromkeys(k for o,k in bits));grid=math.ceil(math.sqrt(len(keys)))
    vertices=[];faces=[];uv=[]
    for o,k in bits:
        e=o.evaluated_get(dg);me=e.to_mesh();idx=len(vertices)
        pts=[v.co.copy() for v in me.vertices]
        vertices.extend([o.matrix_world@p*.01 for p in pts])
        mi=[min(p[j] for p in pts) for j in range(3)]
        width=[max(p[j] for p in pts)-mi[j] for j in range(3)]
        tile=keys.index(k);col=tile%grid;row=tile//grid
        for poly in me.polygons:
            f=list(poly.vertices);faces.append(tuple(idx+i for i in f))
            axis=max(range(3),key=lambda j:abs(poly.normal[j]))
            a,b=[j for j in range(3) if j!=axis]
            if k.startswith('oak') and width[a]<width[b]:a,b=b,a
            for i in f:
                p=pts[i];u=(p[a]-mi[a])/max(width[a],1.e-7);v=(p[b]-mi[b])/max(width[b],1.e-7)
                if (poly.normal[axis]<0) ^ (axis==1):u=1-u
                uv.append(((col+.04+.92*u)/grid,1-(row+.04+.92*(1-v))/grid))
        e.to_mesh_clear()
    for o,k in bits:bpy.data.objects.remove(o,do_unlink=True)
    a=io.mesh('Dress_'+name,vertices,faces,uv,38)
    a.data.materials.append(bpy.data.materials.new('M_Dress_'+name))
    import bmesh
    bm=bmesh.new();bm.from_mesh(a.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces),ngon_method='EAR_CLIP')
    bm.to_mesh(a.data);bm.free();a.data.update()
    bpy.context.view_layer.update()
    return a,keys
if __name__=='__main__':
    dest=HERE/'dress_inventory.json'
    book=json.loads(dest.read_text()) if dest.exists() else {}
    args=sys.argv[sys.argv.index('--')+1:]
    for name in args or assets:
        fn,size=assets[name];w.reset();bits=[];fn()
        a,keys=assemble(name)
        w.export(a);io.check(a,15000 if size==2048 else 2999)
        if size==2048:assert len(a.data.polygons)>=4000
        bb=[[round(f(p[i] for p in a.bound_box)*100,4) for i in range(3)] for f in (min,max)]
        book[name]=dict(tris=len(a.data.polygons),size=size,bounds=bb,tiles=keys)
        print('RESULT',name,len(a.data.polygons),bb,flush=True)
        dest.write_text(json.dumps(book,indent=2)+'\n')

