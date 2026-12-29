"""Static first-person gloves. All placements in existing exported component space.
Bucket pivot = pintle axis, spades and pistol = ground centres. -- --final [asset]"""
import os,sys,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parts2 import *
from hopper import mesh,pack
from math import pi,tau,sin,cos,radians,exp
X,Y,Z=[V(v) for v in ((1,0,0),(0,1,0),(0,0,1))]
def fabric(name,colour,wear,rough=.76,weave=False):
    m=k.mat(name,colour,rough,wear=wear,wear_metal=0,wear_rough=.65,wear_amt=.31,dirt_amt=.76,
        edge=.00085,scale=11,patina=.52,bump=.33,var=.32,scratch=.32,streaks=.05)
    if weave:
        nt=m.node_tree;N=nt.nodes;L=nt.links
        coord=N.new('ShaderNodeTexCoord').outputs['Object']
        mix=N.new('ShaderNodeMath');mix.operation='MULTIPLY'
        for i,axis in enumerate(('X','Y')):
            wave=N.new('ShaderNodeTexWave');wave.bands_direction=axis;wave.inputs['Scale'].default_value=184+i*68
            wave.inputs['Distortion'].default_value=2.8;L.new(coord,wave.inputs[0]);L.new(wave.outputs[0],mix.inputs[i])
        bump=next(n for n in N if n.type=='BUMP')
        L.new(mix.outputs[0],bump.inputs['Height'])
        bc=N['BC'];a=N.new('ShaderNodeMixRGB');a.blend_type='MULTIPLY';a.inputs[0].default_value=.32
        L.new(bc.inputs[0].links[0].from_socket,a.inputs[1]);L.new(mix.outputs[0],a.inputs[2])
        L.new(a.outputs[0],bc.inputs[0]);L.new(a.outputs[0],next(n for n in N if n.type=='BSDF_PRINCIPLED').inputs['Base Color'])
    return m
def skin(rows,m,cap=True,loop=True):
    n=len(rows[0]);l=len(rows)
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(l-1) for i in range(n-1+int(loop))]
    if cap:faces.extend([tuple(range(n)),tuple(range(n*(l-1),n*l))])
    return mesh([p*.001 for row in rows for p in row],faces,m)
def tube(path,r,m,n=6,guide=Y):
    rows=[]
    for i,q in enumerate(path):
        axis=(path[min(len(path)-1,i+1)]-path[max(0,i-1)]).normalized()
        v=axis.cross(guide)
        if v.length<.05:v=axis.cross(X)
        v.normalize();u=v.cross(axis)
        rows.append([q+(u*cos(j*tau/n)+v*sin(j*tau/n))*(r[i] if isinstance(r,list) else r) for j in range(n)])
    return skin(rows,m)
def smooth(path,steps=3):
    p=[V(q) for q in path];out=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
        for h in range(steps):
            t=h/steps;out.append(b+((c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3)*.5)
    return out+[p[-1]]
def glove(name):
    k.reset();bucket=name=='Hand_Bucket';mg='762' in name;left=name.endswith('_L')
    rng=random.Random(741+left*12+mg)
    knit=fabric('Tar knit','#403e39','#7d705d',.82,True)
    hide=fabric('Split cowhide','#79573e','#926f4f',.63)
    dark=fabric('Oiled binding','#36291f','#735b47',.56)
    thread=fabric('Wax thread','#a68a60','#dabc8a')
    olive=fabric('Drill','#57563c','#847653',.82,True)
    hem=fabric('Folded edge','#474431','#736a50')
    def seam(path,r=.81,stitches=True):
        tube(path,r,dark,5)
        if stitches:
            for a,b in zip(path,path[1:]):
                l=max(1,round((b-a).length/4))
                for j in range(l):
                    tube([a.lerp(b,(j+.09)/l),a.lerp(b,(j+.77)/l)],r*1.13,thread,4)
    D=0 if bucket else 6
    # palm, dorsal box gusset and knuckle roll, in grip-centred millimetres
    spec=[(-80,-12,13,31,22),(-69,-10,15,34,24),(-53,-7,18,38,24),(-38,-4,21,41,23),(-24,-2,24,44,20),(-12,0,27,45,17),(-1,0,28,45,16),(8,0,27,44,15),(15,1,24,41,12),(20,1,21,36,7)]
    def palm(i,a,bias=0):
        x,y,z,w,h=spec[i];u=cos(a);v=sin(a)
        def soft(q):return math.copysign(abs(q)**.69,q)
        yy=y+soft(u)*w;zz=z+soft(v)*h+D
        zz+=max(0,v)*(1.9*cos((yy-11)*.285)*exp(-((x-4)/17)**2)+.8*sin(3*a+i))
        return V((x-6*max(0,-u)**2,yy+bias*u,zz+bias*v))
    skin([[palm(i,j*tau/40) for j in range(40)] for i in range(len(spec))],knit)
    for a in (.51,2.63):seam([palm(i,a,.49) for i in range(1,9)])
    for i in (3,7):seam([palm(i,.51+2.12*j/22,.62) for j in range(23)])
    # Narrow raised seams where the leather is turned under the back fabric.
    for angle in (1.18,1.57,1.96):
        tube([palm(i,angle+.039*(i-6),.13) for i in range(4,9)],[.3,.82,1,.82,.22],knit,6)
    # Opposed thumb and separate rolled finger shells. Angled 7.62 grip gets its own trigger pose.
    def digit(path,radii,isthumb=False):
        p=smooth(path);rs=[v.x for v in smooth([(r,0,0) for r in radii])]
        rows=[];n=16
        for i,q in enumerate(p):
            axis=(p[min(len(p)-1,i+1)]-p[max(0,i-1)]).normalized()
            v=axis.cross(Y).normalized();u=v.cross(axis)
            row=[]
            for j in range(n):
                a=j*tau/n
                row.append(q+rs[i]*(u*cos(a)*.97+v*sin(a)*(1+.045*sin(3*a+i*.6))))
            rows.append(row)
        skin(rows,hide)
        for j in (1,7):tube([row[j] for row in rows[2:-2]],.64,dark,5)
        for i in (6,8,14):
            if i<len(rows)-2:tube(rows[i][1:8],.39 if i!=8 else .54,dark,4,X)
    for j,y in enumerate((33,11,-11,-31)):
        d=(0,2,0,-4)[j];tip=(0,3,1,-4)[j];r=(11.6,12,11.4,10.4)[j]
        path=[(-11,y,28+D),(7+d,y,28+D),(19+d+D,y,18+D),(23+D,y,3),(21+D,y,-10-D),(11+D,y-1,-20-D),(-3,y-2,-21-D),(-13-tip,y-2,-17-D),(-17-tip,y-2,-12-D)]
        if mg:
            path=[(x*1.12,h,z) for x,h,z in path]
            if j==0:path=[(-11,31,34),(11,34,33),(32,36,29),(48,37,23),(62,37,12),(66,37,2),(63,37,-6),(58,37,-11),(54,37,-12)]
        digit(path,[r*.82,r*1.1,r,r*.96,r,r*.91,r*.92,r*.73,2])
    digit([(-65,5,13+D),(-52,19,11+D),(-39,29,5+D),(-32-D,36,-6),(-25-D,37,-18-D),(-14-D,33,-27-D),(-4,27,-32-D),(2,23,-33-D)],
          [18,21,18,15,13.8,13,10,3],True)
    # Skew the forearm away from the sight line. Variable radial pleats follow the elbow.
    origin=V((-64,-9,14+D));axis=V((-1,-.66,-.34) if bucket else (-1,-.47,.46)).normalized()
    up=axis.cross(-Y).normalized();side=axis.cross(up).normalized()
    def ring(t,a,r,cloth=0):
        q=sin(a);u=cos(a)
        wr=cloth*(2.2*sin(7*a+t*.041)+1.65*sin(4*a-t*.055)+1.22*cos(11*a+t*.054))
        return origin+axis*(t+cloth*(4*sin(a*3+t*.065)+2*sin(5*a-t*.04)))+(side*q+up*u*.88)*(r+wr)
    def band(levels,m,cloth=0,n=40):
        skin([[ring(t,i*tau/n,r,cloth) for i in range(n)] for t,r in levels],m)
    band([(-17,31),(-10,37),(1,39),(13,40),(32,42),(38,39),(49,37)],knit)
    band([(-8,37),(-6,39),(9,41),(12,40)],hide)
    for t,r in [(-5,39.3),(9,41.1)]:seam([ring(t,i*tau/48,r) for i in range(49)],.69)
    # Rounded strap end and pressed three-part blackened brass snap.
    bandtab=[[ring(t,.12+i*.067,41.9-max(0,abs(t-2)-6)*.36) for i in range(15)] for t in (-7,-4,2,8,11)]
    skin(bandtab,dark,False,False)
    for j in (0,-1):seam(bandtab[j],.47)
    seam([row[0] for row in bandtab],.58)
    normal=(up*cos(.33)+side*sin(.33)).normalized()
    for z,r,m in [(0,7,dark),(1,6,k.lib('brass',.0006,6)),(2,4.7,k.lib('gunmetal',.0006,7))]:
        tube([ring(2,.33,41)+normal*z,ring(2,.33,41)+normal*(z+1.4)],r,m,16,X)
    for j in range(54):
        a=j*tau/54
        tube([ring(t,a,r) for t,r in [(12,39.9),(24,41),(33,41.9),(37,39)]],.87,knit,5)
        if rng.random()<.48:tube([ring(31,a,42),ring(35,a+.02,43),ring(rng.uniform(34,42),a+rng.uniform(-.1,.1),rng.uniform(41,46))],[.62,.47,.13],rng.choice([knit,thread,dark]),4)
    levels=[(38,39),(40,46),(44,50),(50,51),(55,49),(60,47),(67,50),(75,51),(81,49),(86,52),(96,57),(102,56),(109,51),(115,53),(122,59),(131,61),(139,57),(146,57),(154,61),(166,62),(181,63),(195,65),(205,65)]
    band(levels,olive,1,48)
    band([(39,43),(41,48),(45,51),(50,52),(53,50)],hem,1,48)
    # Double-turned jacket edge, with displaced cord at the fold.
    for t,r in [(45,50.9),(50,51.85)]:
        tube([ring(t,i*tau/48,r,1) for i in range(49)],.84,olive,5,axis)
    for a in (.84,3.82):seam([ring(t,a,r+.21,1) for t,r in levels[4:]],.91,False)
    a=pack(name)
    P=V((-.17*sin(radians(24)),0,.17*cos(radians(24)))) if bucket else V((-.139,0,.555)) if mg else V((-.452,.112 if left else -.112,1.209))
    if not bucket:
        a.data.transform(Matrix.Rotation(pi/2,4,'X'))
        if mg:
            for v in a.data.vertices:
                v.co.x+=.20*v.co.z*max(0,min(1,(.045-v.co.x)/.025))
        if left:a.data.transform(Matrix.Diagonal((1,-1,1,1)));a.data.flip_normals()
    a.data.transform(Matrix.Translation(P));a.data.update()
    deliver(a,25000 if bucket else 20000,4096 if bucket else 2048)
    ref=loadmesh('Bucket_Handle' if bucket else 'MG762_Gun' if mg else 'HeavyGun_Body')
    if bucket:
        body=loadmesh('Bucket');body.location.z=-.222
    objs=[a,body,ref] if bucket else [a,ref]
    shot(objs,name,103 if bucket else (163 if left else 17),28,P+V((-.11,-.05 if not left else .05,-.03)),.176)
    shot(objs,name,118 if bucket else (201 if left else -19),39 if bucket else 11,P+V((-.025,0,.014)),.082,True)
if __name__=='__main__':
    names=['Hand_Bucket','Hand_Turret_L','Hand_Turret_R','Hand_Turret762_R']
    for n in [n for n in names if n in sys.argv] or names:glove(n)




