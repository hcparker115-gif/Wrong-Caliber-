"""Truck shop. All stations in Blender-local cm (positive Y is driver left).
The matrices are baked BEFORE subtracting the socket, hence every export is rigid."""
from math import *
from mathutils import Vector as V, Matrix as M
import bpy,bmesh
from match_build import pack
from match_common import io
I=M.Identity(3)
X,Y,Z=[V(a) for a in [(1,0,0),(0,1,0),(0,0,1)]]
axes=dict(X=X,Y=Y,Z=Z)
def rot(a,d):return M.Rotation(radians(d),3,a)
def align(a):return Z.rotation_difference(axes[a] if isinstance(a,str) else V(a).normalized()).to_matrix()
G='teal';S='secondary';D='blued';F='iron';H='steel';A='yellow';B='brass';K='rubber';P='patina';O='shadow'
sides=(-1,1)
registry={}
class Part:
    def __init__(self,name,socket,origin,desc,limit=6000,size=1024,motion='Fixed'):
        self.name='TK_'+name;self.socket=socket;self.origin=V(origin);self.desc=desc
        self.limit=limit;self.size=size;self.motion=motion
        self.vertices=[];self.faces=[];self.maps=[];self.charts={}
        registry[name]=self
    def face(self,k,ids,custom=None):
        p=[self.vertices[i] for i in ids]
        if not custom:
            normal=(p[1]-p[0]).cross(p[2]-p[0])
            ax=max(range(3),key=lambda i:abs(normal[i]))
            u,v=[j for j in range(3) if j!=ax]
            a,b=[min(q[j] for q in p) for j in (u,v)]
            w,h=[max(q[j] for q in p)-t for j,t in ((u,a),(v,b))]
            assert min(w,h)>1e-6,(self.name,k,p)
            uv=[((q[u]-a)/w,(q[v]-b)/h) for q in p]
            if (normal[ax]<0)^(ax==1):uv=[(1-x,y) for x,y in uv]
            kind='plane'
        else:kind,w,h,uv=custom
        if k in ('serial','notice','badge16','dial') and min(w,h)<1:k=F
        if h>w and k not in ('serial','notice','badge16','dial'):
            w,h=h,w;uv=[(y,1-x) for x,y in uv]
            if kind=='roll':kind='upright'
        group=0 if w<6 else 1 if w<32 else 2
        aspect=min(5,max(-2,round(log2(w/h))))
        mul=[.24,.61,1.48][group]
        if k in ('dial','serial','notice','badge16'):mul=1.42
        if kind=='cap':mul*=1.18
        if k in ('teal','secondary','vinyl','grip') and group==2:mul*=1.29
        key=(k,kind,group,aspect)
        self.charts[key]=(mul,mul/2**aspect)
        self.faces.append(ids);self.maps.append((key,uv))
    def mesh(self):
        layout=pack(self.charts,self.size,False)
        uv=[]
        for key,pts in self.maps:
            x,y,w,h=layout[key]
            uv.extend([((x+u*w)/self.size,1-(y+(1-v)*h)/self.size) for u,v in pts])
        o=io.mesh(self.name,[(p-self.origin)*.01 for p in self.vertices],self.faces,uv,36)
        bm=bmesh.new();bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bmesh.ops.triangulate(bm,faces=list(bm.faces),ngon_method='EAR_CLIP')
        bm.to_mesh(o.data);bm.free();o.data.update()
        o.data.uv_layers[0].name='UV0';o.data.materials.append(bpy.data.materials.new('M_'+self.name))
        return o,[[*key,*rect] for key,rect in layout.items()]
def start(*args,**kw):
    global part
    part=Part(*args,**kw)
def loft(k,rings,closed=False,caps=True,roll=False):
    n=len(rings[0]);base=len(part.vertices)
    for ring in rings:part.vertices.extend(map(V,ring))
    for j in range(len(rings)-1+closed):
        a=base+n*j;b=base+n*((j+1)%len(rings))
        t=k[j] if isinstance(k,list) else k
        if roll:
            length=(V(rings[j][0])-V(rings[(j+1)%len(rings)][0])).length
            arc=n*(V(rings[j][1])-V(rings[j][0])).length
        for i in range(n):
            e=(i+1)%n;uv=None
            if roll:uv=('roll',arc,length,[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)])
            part.face(t,[a+i,a+e,b+e,b+i],uv)
    if not closed and caps:
        for j in (0,len(rings)-1):
            ids=[base+n*j+i for i in range(n)]
            t=k if isinstance(k,str) else k[0 if j==0 else -1]
            if roll:
                d=(V(rings[j][n//2])-V(rings[j][0])).length
                part.face(t,ids,('cap',d,d,[(.5+.5*cos(tau*i/n),.5+.5*sin(tau*i/n)) for i in range(n)]))
            else:part.face(t,ids)
def rect(w,h,c=0):
    x,y=w/2,h/2;c=min(c,x*.9,y*.9)
    if not c:return [(-x,-y),(x,-y),(x,y),(-x,y)]
    return [(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c),(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c)]
def box(k,p,d,c=0,r=I,bevel=0):
    w,h,l=d;p=V(p)
    b=min(bevel,min(d)*.28)
    levels=[(-l/2,0),(l/2,0)] if not b else [(-l/2,b),(-l/2+b,0),(l/2-b,0),(l/2,b)]
    loft(k,[[p+r@V((x,y,z)) for x,y in rect(w-2*t,h-2*t,max(c-t*.45,.05) if c else 0)] for z,t in levels])
def panel(k,pts,y,th):
    loft(k,[[(x,y+t*th/2,z) for x,z in pts] for t in sides])
def turned(k,p,profile,ax='Z',n=20,loop=False):
    r=align(ax);p=V(p)
    loft(k,[[p+r@V((rad*cos(tau*i/n),rad*sin(tau*i/n),z)) for i in range(n)] for z,rad in profile],loop,True,True)
def cyl(k,p,rad,l,ax='Z',n=12):
    turned(k,p,[(-l/2,rad),(l/2,rad)],ax,n)
def rim(k,p,out,inside,l,ax='Z',n=24):
    turned(k,p,[(-l/2,out),(l/2,out),(l/2,inside),(-l/2,inside)],ax,n,True)
def rod(k,a,b,r,n=10):
    a,b=V(a),V(b);cyl(k,(a+b)/2,r,(b-a).length,b-a,n)
def beam(k,a,b,w,h,c=0):
    a,b=V(a),V(b);d=b-a
    # Local X runs along the stock. Keep transverse Y fixed for side elevations.
    r=rot('Y',-degrees(atan2(d.z,d.x))) if abs(d.y)<.0001 else X.rotation_difference(d.normalized()).to_matrix()
    box(k,(a+b)/2,(d.length,w,h),c,r)
def pipe(k,pts,r,n=8):
    pts=list(map(V,pts));rings=[];u=None
    for i,p in enumerate(pts):
        v=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        if u is None:u=v.orthogonal().normalized()
        u=(u-v*v.dot(u)).normalized();w=v.cross(u)
        rings.append([p+r*(u*cos(tau*j/n)+w*sin(tau*j/n)) for j in range(n)])
    loft(k,rings,roll=True)
def nut(p,ax='Z',r=1.12,k=H,washer=False):
    if washer:cyl(F,p,r*1.42,.46,ax,10)
    cyl(k,p,r,r*1.18,ax,6)
def rail(k,points,r=1.6):
    # Tangent transitions at elbows.
    ps=list(map(V,points));path=[ps[0]]
    for a,b,c in zip(ps,ps[1:],ps[2:]):
        d=min(3*r,(b-a).length*.42,(c-b).length*.42)
        q=b+(a-b).normalized()*d;t=b+(c-b).normalized()*d
        path.extend([q,q*.25+b*.5+t*.25,t])
    pipe(k,path+[ps[-1]],r)
def lamp(x,y,z,r=10,lens=False):
    if lens:cyl('lamp',(x+.2,y,z),r*.82,.8,'X',20);return
    cyl(D,(x-4,y,z),r,7,'X',20);rim(B,(x,y,z),r+.35,r*.84,2,'X',20)
    for j in (-.38,.38):rod(F,(x+1.4,y+j*r,z-.92*r),(x+1.4,y+j*r,z+.92*r),.49,6)
    rod(F,(x+1.8,y-r,z),(x+1.8,y+r,z),.58,6)
def frame(i):
    rear=[-182,-196,-237][i]
    axles=[[111,-124],[111,-144],[111,-99,-195]][i]
    start(['Frame_Tube','Frame_Rail','Frame_Tandem'][i],'Root',(0,0,0),
          ['Lightest, quick turn-in','Longer wheelbase steadies a load','Extra driven axle for heavy loads'][i],8000,2048)
    for s in sides:
        y=42*s
        if i==0:
            for z in (35,45):rail(D,[(rear,y,z),(rear+14,y,z-2),(140,y,z-2),(165.5,y,z)],3.25)
            for x in range(-160,145,30):rod(P,(x,y,34),(x+13,y,45),1.65,8)
        else:
            box(G,((rear+166)/2,y,39),(166-rear,9,16),2,bevel=.24)
            for z in (31,47):box(D,((rear+166)/2,y,z),(166-rear,12,1.4),1)
            for x in range(rear+10,161,26):nut((x,47*s,39),'Y',1.21)
        for a in axles:
            for dz,dx in ((0,33),(2,26),(4,19)):
                for sign in sides:beam(P,(a,53*s,40+dz),(a+sign*dx,53*s,46+dz),5,1.45)
            for sign in sides:
                cyl(F,(a+sign*33,52*s,46),3,10,'Y')
                nut((a+sign*33,57.5*s,46),'Y',1.64)
            rod(D,(a-19,57*s,66),(a,57*s,35),3.8,10)
            rod(H,(a-24,57*s,74),(a-13,57*s,56),2.2,10)
            for j in range(4):
                cyl(A if j in (0,3) else P,(a-8-j*2.5,57*s,48+j*4),4.55,1.55,(-.62,0,1),8)
            box(F,(a,47*s,63),(49,6,29))
            # Flat wheelhouse caps above the full travelling circle.
            box(G,(a,80*s,77.4),(65,51,3),3)
            box(S,(a,104*s,76),(66,3,5),1)
            for sign in sides:
                beam(G,(a+sign*31,80*s,77.4),(a+sign*46,80*s,63),51,3)
                beam(S,(a+sign*31,104*s,76),(a+sign*46,104*s,62),3,5)
                beam(D,(a+sign*46,80*s,63),(a+sign*46,80*s,56),51,2)
                box('safety',(a+sign*46,95*s,61),(2.4,15,3))
                nut((a+sign*26,98*s,79.1),'Z',1.25)
                nut((a+sign*27,106*s,76),'Y',1.1)
        for x in (49,150,-57,-170):
            box(D,(x,y,62.8),(13,13,28.8),1)
            box(P,(x,y,77.95),(18,21,1.9),2)
        for x in (43,55):
            rod(F,(x,43*s,42),(x,84*s,39),2)
            rod(F,(x,84*s,39),(x,84*s,74),1.65)
        for z in (39,58,74):
            box('deck',(48,84*s,z),(24,30,2),2)
            box('safety',(48,99*s,z+.1),(23,2,2.2),.4)
            for j in range(4):box('rung',(40+j*5,85*s,z+1.2),(1.8,21,.7))
    for x in (rear+7,-166,-56,37,90,159):box(D,(x,0,40),(10,83,11),1)
    for x in (-36,24):box(P,(x,0,48.4),(9,148,1),1)
    for a in axles:
        cyl(D,(a,0,36),7,138.16,'Y',16);turned(F,(a,0,36),[(-17,8),(-10,14),(10,14),(17,8)],'Y',12)
        for s in sides:cyl(P,(a,64*s,36),10,9,'Y',12)
    rod(F,(axles[-1],0,36),(111,0,36),4.5)
    for s in sides:
        panel(F,[(-180,77),(-178,72),(-164,75),(-165,83),(-174,83),(-180,81)],s*65,6)
        cyl(P,(-176,s*66,81.1),3.5,7,'Y',10)
    if i==2:
        box(S,(-211,0,79.8),(45,133,3),3)
        for y in range(-60,65,12):box('rung',(-212,y,81.7),(36,3,1))
    for x in (-168,-64):
        box(G,(x,0,83.35),(8,132,9.1),1)
    box(G,(rear+4,0,53),(8,135,21),2)
    for s in sides:
        box('stripe',(rear-.2,49*s,53),(1,30,12))
        box('red',(rear-1,59*s,61),(2,13,5),.7)
        box(D,(159,46*s,62),(14,13,27),2)
    box(F,(162,0,50),(8,146,23),1)
    box(S,(100,0,77.95),(130,110,1.9),4)
    if i:
        for s in sides:
            box(S,(rear+13,0+s*30,69),(25,57,10),2)
            for y in range(9,60,7):box('rung',(rear+13,y*s,74.3),(21,2,1))

def seat(y):
    box(F,(78,y,87),(42,43,11),3)
    for z in (84,87,90):box(K,(78,y,z),(44,46,1.6),4)
    box('vinyl',(81,y,98),(50,47,11),5,bevel=2.2)
    for s in sides:
        box('walnut',(81,y+s*21,102),(46,7,9),3,bevel=1)
        box('vinyl',(62,y+s*20,124),(13,8,46),3,rot('Y',-10),1.5)
        beam('rope',(61,y+s*14,144),(70,y+s*12,104),4,1)
        box(P,(70,y+s*12,110),(2,5,5),.55)
        box('red',(95,y+s*24,104),(5,3,3),.55)
    box('walnut',(58,y,124),(10,43,49),3,rot('Y',-10),1.8)
    for j in range(6):box('vinyl',(66-j*1.23,y,109+j*6.9),(6,33,6.5),1.2,rot('Y',-10),1)
    for s in sides:rod(H,(54,y+9*s,141),(54,y+9*s,156),1)
    box('vinyl',(54,y,157),(11,34,17),3,bevel=2)
def cab(i):
    name=['Cab_Cage','Cab_Deck','Cab_Plate'][i]
    start(name,'Cab',(100,0,79),['Open sight lines, very little protection','Weatherproof, best view of the scoop','Protected cheeks and a clear central sight line'][i],14000,2048)
    box(S,(101,0,81.5),(126,146,5),5,bevel=.35)
    for s in sides:
        box('floor',(115,s*32,84.5),(58,50,1),3)
        for y in range(12,57,5):box('rung',(116,s*y,85.25),(50,2,.65))
        seat(31*s)
        box(G,(101,72*s,88),(122,5,8),1)
        for x in range(48,163,20):nut((x,75*s,88),'Y')
        rail(B,[(47,s*73,96),(47,s*81,96),(47,s*81,146),(47,s*73,146)],1.5)
        for z in (96,146):cyl(F,(47,s*74,z),3.3,4,'Y')
        rail(D,[(42,s*66,84),(42,s*66,189),(51,s*66,196.5),(126,s*66,196.5),(157,s*66,135),(158,s*66,86)],3.3)
        for x,z in ((42,97),(42,178),(157,111)):cyl(P,(x,s*66,z),3.85,9)
        if i:
            box(G,(43,s*71,139),(10,6,111),1,bevel=.22)
            panel(G,[(126,92),(160,92),(160,136),(130,195),(126,195)],s*70,6)
            if i==2:
                panel(S,[(134,95),(164,95),(164,121),(151,139),(134,135)],s*74,3)
                for z in (102,113,124):box(D,(146,s*76,z),(19,1.8,3),.6)
            for z in (103,132,177):nut((130,s*74,z),'Y')
        else:
            rod(G,(44,s*64,102),(106,s*64,88),2)
            rod(P,(125,s*66,115),(157,s*66,128),2.5)
        box(F,(126,70*s,117),(6,4,51),1)
        for z in (100,132):cyl(B,(124,75*s,z),1.95,14)
    for s in sides:
        # Two common landing pads accept the lamp rail with any nose.
        box(F,(165.8,s*56,116),(10.4,8,7),1)
        if i==0:
            for z in (99,105,111,117):
                rod(A if z==99 else P,(162,60*s,z),(162,53*s,z+3),1.35,8)
            rod(P,(42,62*s,175),(72,62*s,196),2.2)
            rod(D,(44,62*s,121),(55,62*s,91),1.9)
            rail(G,[(158,62*s,93),(164,62*s,94),(164,62*s,125),(155,62*s,131)],1.8)
        if i==1:
            rail(B,[(134,74*s,132),(134,81*s,136),(134,81*s,162),(134,74*s,162)],1.35)
        if i==2:
            for x in range(55,120,14):nut((x,72*s,191),'Y',1.12)
    for x,z in ((43,193),(125,196),(158,131),(43,111)):cyl(D,(x,0,z),3.25,134,'Y')
    for y in (-25,25):box(F,(94,y,196),(85,8,6),1)
    box(G,(94,0,198),(70,75,4),8,bevel=.5)
    if i:
        box(G,(90,0,196),(110,151,8),8,bevel=1)
        box(F,(139,0,193),(21,151,4),4,rot('Y',9),.35)
        box(A if i==1 else S,(149,0,191.5),(2,144,3),.5)
        box(S,(41,0,110),(5,139,52),2)
        for s in sides:
            box(G,(41,s*60,163),(5,21,55),1)
            beam(D,(157,s*62,134),(128,s*62,192),5,6)
            beam(H,(156,s*59,135),(128,s*59,191),1.2,1.4)
            for z in (143,161,179):nut((157-(z-134)*.5,64*s,z),'X',.85)
            # Park the wipers below the driver's eye.
            rod(F,(157,s*53,137),(154,s*27,144),.72)
            rod(K,(155,s*49,142),(155,s*9,142),.83)
            cyl(P,(158,s*53,137),2,3,'X')
        box(G,(41,0,187),(5,102,11),1)
        box(G,(41,0,139),(5,102,6),1)
    if i==2:
        beam(G,(162,0,126),(167,0,93),142,6)
        for s in sides:
            for j in range(4):box(D,(169-j*.9,s*31,97+j*4.2),(3,40,2.4),.65,rot('Y',-9))
            for z in (97,120):nut((170-(z-97)*.18,s*59,z),'X',1.4,H,True)
        beam(S,(151,0,178),(132,0,196),149,4)
        for y in range(-64,70,16):nut((144,y,188),'Z',1.3)
    elif i==1:
        box(G,(158,0,109),(9,144,47),3,bevel=.5)
        box(S,(163,0,101),(1.3,47,21),.4)
        for y in (-20,20):
            for z in (94,108):nut((164,y,z),'X')
        for y in (-69,69):rail(B,[(166,y,91),(170,y,91),(170,y,133),(158,y,133)],1.45)
    else:
        for s in sides:rod(D,(158,s*66,88),(158,0,128),2.3)
        box(D,(157,0,119),(7,126,17),2)
    # Recessed instrument binnacle, actual switch levers and telltales.
    box(D,(145,0,119),(21,126,24),4,bevel=1)
    box(K,(142,0,131),(25,131,4),3,bevel=.65)
    box(G,(133.5,0,120),(2.7,116,18),.8)
    for j,(y,r) in enumerate([(32,7.4),(15,5.5),(48,5.4),(-1,4.7)]):
        cyl(F,(131.5,y,121),r+1,3,'X',24)
        rim(B,(129.7,y,121),r+.55,r-.18,1,'X',24)
        cyl('dial',(129.55,y,121),r-.25,.35,'X',28)
        t=j*1.36+.56
        rod('red',(129.23,y,121),(129.23,y+cos(t)*r*.8,121+sin(t)*r*.8),.21,6)
        nut((129,y,121),'X',.63,F)
    box(S,(131,-34,120),(3,42,15),1)
    box('serial',(129,-34,120),(1.2,23,6))
    for y in (-51,-17):
        for z in (115,125):nut((129,y,z),'X',.62)
    for y in (-9,-3,3,9,15):
        cyl(F,(131,y,111),1.6,3,'X')
        rod(H,(130,y,111),(127,y,112),.48,6);cyl('red' if y==-9 else K,(126.9,y,112),.94,1.9,'X',8)
    rod(D,(134,31,108.4),(118,31,117.2),3.55,16)
    rod(P,(123,31,114.45),(118,31,117.2),4.15,16)
    for y in (16,31,46):
        rod(F,(137,y,100),(124,y,89),1.3)
        box('grip',(124,y,90),(9,8,2),1,rot('Y',-22))
        for x in (-2,0,2):box(P,(123.45+x,y,91+x*.4),(.6,7,.45))
    box(D,(95,0,91),(45,12,13),2)
    for j,x in enumerate((84,103)):
        turned(K,(x,0,98),[(0,5),(3,4),(4,4.6),(6,3),(7,3.6),(9,2)],n=12)
        rod(H,(x,0,106),(x-5,0,119+j*5),1.1)
        turned(B if j else 'red',(x-5,0,120+j*5),[(-3,2),(-1,3.5),(2,3.5),(3,2.25)],n=12)
    rail(B,[(132,-16,108),(125,-16,108),(125,-53,108),(132,-53,108)],1.16)
    rail(K,[(130,-56,98),(140,-57,90),(153,-59,91),(153,-59,118)],1.25)
    if i:
        for s in sides:
            box(D,(87,s*69,189),(79,4,5),1)
            box(P,(85,s*69,186),(73,2,1.4))
            if i==2:
                panel(G,[(48,142),(69,142),(79,152),(79,188),(48,188)],71*s,5)
                for z in (150,178):nut((57,s*74,z),'Y',1.4,H,True)
                box(S,(100,s*72,182),(51,5,13),.8)
                for x in (83,112):nut((x,s*75,182),'Y',1)
                for y in (-31,31):
                    if s==1:rail(P,[(55,y,200),(55,y,204),(66,y,204),(66,y,200)],1.2)
            else:
                box(F,(61,69*s,162),(3,3,48),.5)
                for z in (144,179):nut((61,71*s,z),'Y',.85)
            for x in (49,116):
                box(P,(x,70*s,194),(6,9,3),.7)
                nut((x,75*s,194),'Y',.85)
        start(name+'_Glass','Cab',(100,0,79),'Windscreen, side glass and rear light',size=1024)
        beam('lens16',(156,0,133),(126.9,0,191.2),120,1.1)
        box('lens16',(41,0,162),(1,99,40))
        for s in sides:box('lens16',((101 if i==2 else 87),s*68,162),((45 if i==2 else 76),.8,47))
def cockpit():
    start('Steer','Column',(114,31,119.4),'Shared three-spoke wheel and brass horn',motion='Local X ±155° after column tilt')
    # Apply tilt in scene so the local pivot is a true shaft axis.
    c=V((114,31,119.4))
    rim('grip',c,18,15.2,3.3,'X',48)
    for j in range(3):
        r=rot('X',j*120+30)
        box(P,c+r@V((0,0,9)),(1.1,3.6,14),.45,r)
        for z in (7,10,13):cyl(D,c+r@V((-.65,0,z)),.85,.4,'X',8)
    cyl(F,c,5,9,'X',24);cyl(B,c-X*4.7,3.9,1.3,'X',24);cyl(G,c-X*5.6,2.8,.8,'X',16)
    for j in range(6):nut(c+V((-5.35,3.25*cos(j*tau/6),3.25*sin(j*tau/6))),'X',.42)
    for s in sides:
        side='L' if s==1 else 'R'
        start('Door_'+side,'Door'+side,(124,s*75,116),'Common removable half door',motion='Yaw '+('0 to +64°' if s==1 else '0 to −64°'))
        y=75*s
        panel(G,[(54,97),(59,94),(121,94),(122,132),(112,137),(62,137),(54,129)],y,4)
        panel(S,[(60,102),(66,99),(114,99),(114,127),(108,131),(61,131)],77.55*s,1.2)
        for z in (100,132):
            rim(D,(124,y,z),2.8,2.12,9,'Z',12)
            box(F,(116,78.5*s,z),(13,3,5),1)
            for x in (111,119):nut((x,80*s,z),'Y',.94)
        for x in (64,107):
            for z in (105,126):nut((x,s*78.6,z),'Y')
        rail(B,[(64,78*s,124),(64,84*s,124),(83,84*s,124),(83,78*s,124)],1.25)
        rail('grip',[(65,73*s,116),(65,67*s,116),(90,67*s,116),(90,73*s,116)],1.44)
        box('serial',(88,s*78.6,110),(30,1.2,8))
        box(K,(87,s*75,137),(49,6,3),1)

def wheels():
    for i,name in enumerate(('Balloon','Road','Block','Rib')):
        start('Wheel_'+name,'Hub',(0,0,0),['Soft ground flotation','Low rolling loss','Resists sharp debris','Steering grip on hardpack'][i],3000,1024,'Local Y continuous')
        w=[16,13.8,16,12][i]
        turned(K,(0,0,0),[(-w,18),(-w,26),(-w+2,31),(-w+4,33.9),(w-4,33.9),(w-2,31),(w,26),(w,18)],'Y',24,True)
        count=[18,26,16,28][i]
        for j in range(count):
            r=rot('Y',360*j/count)
            for s in sides:
                q=r@V((0,s*(w-3)*.51,34.5))
                box(K if i!=2 else 'grip',q,([8.7,5.2,11.6,4.1][i],w-3.4,2.6),0,r@rot('Z',s*[23,11,0,28][i]))
        cyl(F,(0,0,0),18.8,20,'Y',24)
        rim(G,(0,0,0),19.5,15.6,w*2+.8,'Y',24)
        rim(P,(0,w+.45,0),19.6,18.9,.95,'Y',24)
        cyl(S if i!=2 else G,(0,11,0),14.9,4,'Y',24)
        cyl(D,(0,14,0),8,4,'Y',16)
        cyl(P,(0,16,0),6,2,'Y',12)
        for j in range(8):
            a=tau*j/8
            nut((10.4*cos(a),13.6,10.4*sin(a)),'Y',1.48,H)
            if i!=2:cyl(O,(13.34*cos(a+.39),13.15,13.34*sin(a+.39)),1.4,.5,'Y',8)
        if i==2:
            rim(D,(0,14,0),15.3,12.3,2,'Y',24)
            for j in range(12):nut((14*cos(j*pi/6),15.3,14*sin(j*pi/6)),'Y',1.1,B)
        cyl(F,(0,-13.5,0),10,8.8,'Y',12)
        rim('grip',(0,w,0),25,24.2,.64,'Y',28)
        rim('grip',(0,w,0),21.7,21.1,.58,'Y',28)
        for j in range(12):
            r=rot('Y',j*30)
            box('grip',r@V((0,w,23)),(2,.72,1.45),0,r)
    start('Track','Hub',(0,0,0),'Short independent crawler for loose ammunition',6000,1024,'Fixed carrier, skid steer')
    outline=[(-44,-15),(-39,-27),(-29,-34),(29,-34),(39,-27),(44,-15),(44,-5),(32,15),(14,29),(-14,29),(-32,15),(-44,-5)]
    for j,(a,b) in enumerate(zip(outline,outline[1:]+outline[:1])):
        p=V((a[0],0,a[1]));q=V((b[0],0,b[1]));d=q-p;n=V((d.z,0,-d.x)).normalized()
        beam(K,p-n*2,q-n*2,30,4)
        count=ceil(d.length/6.8)
        for t in range(count):
            u=p+d*((t+.5)/count)
            beam(P,u-d*.4/count+n*.6,u+d*.4/count+n*.6,32,2.3)
            rod(F,u+n*1.4-Y*14,u+n*1.4+Y*14,.85,6)
    for x,z,r in [(-26,-15,14),(0,-18,11),(26,-15,14),(0,9,16)]:
        cyl(F,(x,0,z),r,24,'Y',20)
        rim(P,(x,12,z),r,r-2,3,'Y',20)
        cyl(G,(x,13,z),r*.68,3,'Y',16)
        nut((x,15,z),'Y',3)
        for j in range(6):nut((x+r*.47*cos(j*pi/3),15,z+r*.47*sin(j*pi/3)),'Y',1)
    for s in sides:beam(D,(0,0,8),(s*27,0,-15),16,8)
    cyl(P,(0,-13,0),10,9.8,'Y',16)
def engine(i):
    start(['Motor_Open','Motor_Cassette','Motor_Heavy'][i],'Motor',(-6,0,49),
          ['Low mass, exposed cylinders','Enclosed economical drive','Extra torque, heavier casing'][i],6000,2048,'Slide UE +Y 0 to 192 cm')
    box(D,(-6,0,51),(73,144,4),3)
    for x in (-36,24):box(P,(x,0,54),(7,147,3),.6)
    box(F,(-6,0,73),(49,110,38),4,bevel=1)
    for s in sides:
        for j in range(4):
            y=s*(8+13*j)
            for d in sides:
                rod(D,(-6,y,66),(-6+d*25,y,89),5.8,10)
                for m in range(3 if i==0 else 1):
                    cyl(P,(-6+d*(19+m*3),y,84+m*2.6),6.4,1.4,(d,0,.95),8)
            rod('drawn',(18,y,80),(25,y,79),2.1)
        box(G,(-6,s*28,96),(23,54,9),3,bevel=.45)
        for x in (-14,2):
            for y in (7,47):nut((x,s*y,100.7))
        rail('red',[(-28,0,83),(-34,s*52,87),(-29,s*68,75),(5,s*68,65),(18,s*60,82)],1.55)
        rail(K,[(11,0,96),(18,49*s,98),(19,65*s,88),(6,70*s,85),(-15,65*s,74)],2.4)
        cyl(D,(-13,58*s,76),17,6,'Y',20)
        rim(P,(-13,62*s,76),16,12,2,'Y',20)
        nut((-13,64*s,76),'Y',5.3,B)
        for j in range(6):
            a=tau*j/6;nut((-13+9*cos(a),62*s,76+9*sin(a)),'Y',1.2)
        if i==0:
            box(D,(15,s*66,77),(19,8,43),1)
            for x in range(8,24,2):box(P,(x,s*70.5,77),(.8,1.8,38))
            for z in (58,96):box(B,(15,s*71,z),(19,2,2))
            if s==1:cyl('oxide',(-36,0,70),4,137,'Y',10)
        else:
            box(G,(-6,72*s,77),(73,4,49),1.6,bevel=.32)
            box(D,(-5,74.2*s,79),(55,1,29),.45)
            for z in range(68,94,5):
                box(S if i==1 else G,(-5,75.5*s,z),(53,3.8,3),.65,rot('X',s*24))
            for x in (-38,26):
                for z in (58,96):nut((x,s*74.5,z),'Y',1.3,H,True)
            rail(B,[(-17,s*74,59),(-17,s*80,59),(6,s*80,59),(6,s*74,59)],1.13)
            if i==2:
                for x in (-28,17):box(F,(x,s*78,80),(5,4,37),.7)
                for y in (28,52):box(S,(-6,s*y,100),(66,18,5),3,bevel=.6)
    cyl(B,(-6,0,99),5,5)
def bed(i):
    name=['Tray','Cage','Hopper','Skip'][i]
    start('Bed_'+name,'Bed',(-176,0,88),['Quick to load from three sides','Keeps bulky salvage aboard','Tips ammunition into the sorter','Protects cargo against side hits'][i],6000,2048,'UE pitch 0 to +38°')
    box(G,(-115,0,85),(132,156,8),5,bevel=.4)
    for y in range(-65,70,13):box('deck',(-115,y,89.5),(123,12,1.2),.5)
    for s in sides:
        y=75*s
        cyl(D,(-176,y,81),5,10,'Y',16)
        cyl(P,(-176,81*s,81),3,3,'Y',12)
        nut((-176,83*s,81),'Y',1.6)
        if i<2:
            box(S,(-115,y,99),(130,4,20),1.6)
            box(A,(-115,y,110),(131,5,2.3),1)
            for x in (-176,-136,-95,-54):
                box(F,(x,s*78,98),(6,3,23),.6)
                for z in (91,105):nut((x,s*80,z),'Y')
                if i:rod(D,(x,y,109),(x,y,158),2)
            if s==1:
                for x in (-179,-51):box(G,(x,0,99),(4,146,20),1)
            if i:
                for z in (126,142,158):
                    rod(P if z<158 else G,(-178,y,z),(-52,y,z),1.8)
                    rod(G,(-115+s*63,-75,z),(-115+s*63,75,z),1.8)
                for x in range(-166,-51,14):rod(F,(x,y,110),(x,y,158),.9,8)
                rod(P,(-176,y,110),(-54,y,158),1.65)
            else:
                for x in (-169,-64):rail(P,[(x-5,y,110),(x-5,y,116),(x+5,y,116),(x+5,y,110)],1.2)
        else:
            h=164 if i==2 else 145
            # Four individual folded, open-topped walls.

            lower=[(-163,56*s,92),(-67,56*s,92),(-51,79*s,h),(-179,79*s,h)]
            loft(G,[[V(v)+Y*d*s for v in lower] for d in (-1.7,1.7)])
            box(A if i==2 else P,(-115,79*s,h),(133,6,5),1.2,bevel=.35)
            for x in (-156,-116,-74):
                rod(D,(x,60*s,93),(x,82*s,h-1),3,8)
                for z in (98,h-6):nut((x,(62+22*(z-93)/(h-93))*s,z),'Y',1.4)
            panel(S,[(-173,90),(-151,90),(-133,114),(-143,123),(-158,112)],s*69,7)
            cyl(F,(-147,s*75,109),9,9,'Y',16);nut((-147,s*81,109),'Y',4,B)
            for xx in (-162,-132,-99,-68):
                for z in (h-6,h-16):
                    yy=56+(z-92)*23/(h-92)
                    nut((xx,(yy+2.2)*s,z),'Y',1.24,H,True)
            if i==3:
                for x in (-143,-101):
                    panel(S,[(x-10,103),(x+19,103),(x+25,133),(x+19,140),(x-10,140),(x-14,130)],s*81,3)
                    for t in (-7,15):nut((x+t,83*s,132),'Y',1.2)
            end=[(-115+s*48,-56,92),(-115+s*48,56,92),(-115+s*64,79,h),(-115+s*64,-79,h)]
            loft(G,[[V(v)+X*d for v in end] for d in (-1.8,1.8)])
            box(A if i==2 else P,(-115+64*s,0,h),(6,157,5),1)
    if i>=2:
        box(F,(-115,0,91),(100,117,3),3)
        for y in (-38,38):box('stripe',(-181,y,h-1),(2,52,5))
    else:
        for y in (-52,52):
            box(D,(-182,y,97),(3,9,21),.5)
            box(B,(-184,y,101),(3,6,10),.5)

    for v in part.vertices:v.z+=7
def scoop(i):
    name=['Shovel','Split'][i];w=58 if not i else 97
    start('Lift_'+name,'Lift',(166,0,42),['Light two-pin linkage','Braced heavy linkage'][i])
    for s in sides:
        y=(48 if i else 36)*s
        beam(G,(168,y,35),(190,y,44),8,10,1)
        beam(D,(168,y,55),(190,y,48),5,6,1)
        rim(F,(195,y,46),7,4.15,12,'Y',16)
        rim(B,(195,y+6.6*s,46),5.6,4.14,1.2,'Y',12)
        rod(P,(169,y-7*s,57),(188,y-7*s,50),2)
        rod(H,(187,y-7*s,50),(189,y-7*s,50),1.3)
    cyl(D,(182,0,41),3.4,96 if i else 72,'Y',16)
    start('Blade_'+name,'Blade',(195,0,46),['Low drag general scoop','Wide reinforced twin cutting edge'][i],6000,2048,'UE pitch 0 to +62°')
    cyl(P,(195,0,46),3.65,2*w,'Y',20)
    for s in sides:
        y=s*(w-4)
        panel(G,[(191,47),(196,53),(215,48),(238,13),(232,9),(205,24)],y,5)
        cyl(D,(195,y,46),7,7,'Y',16);nut((195,y+s*4,46),'Y',3.6,H)
        # Rolled bowl built from tangent sheet segments and a sacrificial edge.
        pts=[(209,55),(209,39),(213,26),(222,15),(238,9),(251,6)]
        for j,((x,z),(xx,zz)) in enumerate(zip(pts,pts[1:])):
            beam([G,S,S,P,H][j],(x,s*w/2,z),(xx,s*w/2,zz),w,3.1)
        box(A,(209,s*w/2,54),(5,w,4),.5)
        for j in range(5):
            nut((211.7,s*(5+j*(w-10)/4),54),'X',1,F)
            nut((216.1,s*(5+j*(w-10)/4),24.6),'X',1.1,P)
        for yy in (w*.21,w*.84):
            beam(D,(204,yy*s,46),(209,yy*s,25),3.5,3)
            rod(P,(195,yy*s,46),(207,yy*s,37),2.55)
        beam('safety',(237,s*w/2,8),(254,s*w/2,5),w,3)
        for j in range(6):nut((246,s*(5+j*(w-10)/5),8.55),'Z',1.26,F)
        for d in ([.05,.54,.97] if i else [.94]):
            panel(D,[(205,54),(211,54),(216,31),(243,10),(230,10),(209,23)],w*d*s,2.4)
        if i:
            for y0 in (4,93):panel(G,[(209,51),(217,48),(253,6),(235,9),(212,29)],s*y0,3)
            for j in range(7):box(P,(253,(j*13+8)*s,5),(9,7,5),1,rot('Y',9))
        else:
            for j in range(4):box(D,(211,s*(j*11+9),46),(1.4,6,4),.6)
def gear():
    start('GunRing','Gun',(94,0,200),'Recessed rotating race for Auto_Base and Auto_Yoke',motion='Yaw continuous')
    cyl(D,(94,0,201.05),32,1.9,'Z',40)
    rim(G,(94,0,204),32,24,5,'Z',40)
    rim(P,(94,0,206.5),31.8,29,1.2,'Z',40)
    cyl(F,(94,0,202.5),23.6,1,'Z',36)
    for j in range(16):
        a=j*pi/8;nut((94+27*cos(a),27*sin(a),207),'Z',1.1,H,True)
    start('RoofRack','Rack',(94,0,200),'Low tie-down bays outside the gun bearing')
    for s in sides:
        for y in (38,64):
            box(D,(94,s*y,202.05),(94,4,3.9),1)
            for x in (52,136):nut((x,s*y,204),'Z',1.2)
        rail(G,[(51,65*s,203),(51,65*s,212),(137,65*s,212),(137,65*s,203)],1.65)
        for x in range(54,140,12):box(P,(x,s*51,204),(6,29,1.5),.5)
        for x in (52,136):rod(B,(x,s*38,205),(x,s*65,211),1.1)
    for lens in (False,True):
        start('LampBar'+('_Lens' if lens else ''),'Lights',(163,0,116),'Guarded work lights' if not lens else 'Warm lamp override')
        if not lens:
            box(F,(174,0,116),(5,136,5),1)
            for y in (-56,56):box(D,(172.6,y,116),(2.8,6,5),.8)
            for y in range(-24,28,6):box(P,(176,y,116),(2,2,6))
        for s in sides:lamp(182,s*46,116,11,lens)
    start('Winch','Winch',(166,0,70),'Cable recovery drum with four-roller fairlead')
    box(G,(179,0,66),(26,80,5),3,bevel=.5)
    for s in sides:
        panel(S,[(168,68),(190,68),(188,84),(182,90),(172,90)],s*33,5)
        cyl(D,(179,29*s,78),12,4,'Y',20)
        cyl(B,(179,37*s,78),6,6,'Y',12)
        nut((179,41*s,78),'Y',3)
        rod(P,(192,s*26,69),(192,s*26,86),2,12)
    for j in range(24):cyl('rung',(179,-25.3+j*2.2,78),9.2,2.05,'Y',16)
    for z in (71,85):cyl(P,(192,0,z),2.2,54,'Y',12)
    rod(K,(187,0,78),(197,0,78),1.4)
    rim(B,(198,0,76),4.9,2.8,3,'Y',14)
    start('Bumper','Buffer',(166,0,49),'Dock rubber and towing eyes')
    for s in sides:
        box(G,(172.1,74*s,51),(12,29,27),2,bevel=.7)
        box(K,(182,74*s,51),(12,25,24),4,bevel=1.6)
        for y in (68,80):
            for z in (44,58):nut((188,s*y,z),'X',1.35,H,True)
        rim(B,(176,79*s,36),6,3.4,4,'X',16)
    start('Snorkel','Intake',(29,50,104.5),'Raised intake above flying grit')
    box(F,(28,51,107),(12,13,5),1)
    rail(D,[(27,52,109),(27,65,115),(27,65,183),(21,65,188)],4.5)
    for z in (116,160,179):
        cyl(P,(27,65,z),5.3,3)
        box(F,(32,65,z),(12,5,3),.5)
    cyl(G,(24,65,189),8,10,'Z',16)
    for z in (186,189,192):cyl(F,(24,65,z),8.5,1.4,'Z',16)
    cyl(A,(24,65,195),9,2,'Z',16)
    start('CanRack','Fuel',(-9,0,126),'Reserve range with two strapped cans')
    for s in sides:
        box(D,(-197,35*s,77),(24,45,4),2)
        box(F,(-197,35*s,64),(8,7,24),1)
        box(G,(-198,35*s,101),(17,35,44),3,bevel=1)
        for a in sides:beam(P,(-207,35*s-13*a,84),(-207,35*s+13*a,116),2,2)
        for y in (24,46):box('rope',(-207,s*y,101),(2,4,45),.5)
        rail(F,[(-198,30*s,123),(-198,30*s,130),(-198,45*s,130),(-198,45*s,123)],1.4)
        cyl(B,(-198,22*s,125),3.6,4)
        rail(P,[(-186,s*15,90),(-211,s*15,90),(-211,s*55,90),(-186,s*55,90)],1.45)
    for v in part.vertices:v+=V((183,0,52))
    for s in sides:
        box(D,(10,35*s,109),(56,8,5),.5)
        box(P,(35,35*s,111),(6,13,12),1)
        for y in (30,40):nut((32, s*y,112),'X',1)
    start('Skirts','Skirt',(0,0,40),'Bolt-on cheek plates and lower sill protection')
    for s in sides:
        panel(G,[(-46,31),(-39,32),(23,32),(32,33),(32,44),(-46,44)],s*77,4)
        for x in (-37,22):
            box(F,(x,s*62.5,38),(6,27,7),.6)
            nut((x,s*80,36),'Y',1.5,H,True)
        for x in (111,-124):
            panel(S,[(x-31,85),(x-28,80),(x+28,80),(x+32,85),(x+25,93),(x-25,93)],s*104,3)
            for a in sides:nut((x+22*a,s*106,86),'Y',1.45,H,True)
            if x>0:box(F,(x,s*103,79.55),(38,3,1.14))
            else:
                for y in (91,102):box(F,(x+2,s*y,79.55),(8,4,1.14))
def make_all():
    for i in range(3):frame(i);cab(i);engine(i)
    for i in range(4):bed(i)
    for i in range(2):scoop(i)
    cockpit();wheels();gear()
    return registry

