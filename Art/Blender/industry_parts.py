"""Industry | rigid modular scenery in model centimetres. Y is port until export."""
from haul_parts import *
import haul_parts as h
from industry_spec import *
from types import SimpleNamespace
s=SimpleNamespace(city=1,lod=0,parts={},p=None)
S='slate';C='slab';W='wall';T='tin';L='lamp';Q='cream';R='red';J='glass';VY='stripe';U='turquoise';E='oxide';N='wood'
class Piece(h.Part):
    def face(self,k,ids,custom=None):
        super().face(k,ids,custom)
        key,uv=self.maps[-1]
        # Sign front is the +X or +Y face in model coordinates. Use the real world vertical.
        if k.startswith('sign'):
            a,b,c=[self.vertices[j] for j in ids[:3]]
            n=(b-a).cross(c-a).normalized()
            if abs(n.z)<.01 and (abs(n.x)>.99 or abs(n.y)>.99):
                d=Z.cross(n).normalized()
                coords=[(self.vertices[j].dot(d),self.vertices[j].z) for j in ids]
                us,vs=zip(*coords)
                if max(us)-min(us)>5:
                    uv=[((x-min(us))/(max(us)-min(us)),(y-min(vs))/(max(vs)-min(vs))) for x,y in coords]
                else:k=F
            else:k=F
        elif k in ('brick','tin','tile','panel','wall') and not custom:
            points=[self.vertices[j] for j in ids]
            normal=(points[1]-points[0]).cross(points[2]-points[0])
            ax=max(range(3),key=lambda j:abs(normal[j]))
            a,b=[j for j in range(3) if j!=ax]
            if max(v[b] for v in points)-min(v[b] for v in points)>max(v[a] for v in points)-min(v[a] for v in points):uv=[(1-y,x) for x,y in uv]
        self.maps[-1]=(k,uv)
    def mesh(self):
        uv=[]
        for tag,pts in self.maps:
            x,y,w,t=atlas[tag]
            uv.extend([((x+u*w)/4096,1-(y+(1-v)*t)/4096) for u,v in pts])
        o=io.mesh(self.name,[p*.01 for p in self.vertices],self.faces,uv,36)
        bm=bmesh.new();bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bmesh.ops.triangulate(bm,faces=list(bm.faces),ngon_method='EAR_CLIP')
        bm.to_mesh(o.data);bm.free();o.data.update();o.data.uv_layers[0].name='UV0'
        key=f'M_C{s.city}_Trim';o.data.materials.append(bpy.data.materials.get(key) or bpy.data.materials.new(key))
        return o
def start(key,note,cap=8000):
    p=Piece(key,'Ground',(0,0,0),note,cap,4096);p.name=f'C{s.city}_'+key
    p.boxes=[];p.routes=[];s.parts[key]=p;h.part=s.p=p
def xyz(p):return [round(float(p[0]),3),round(-float(p[1]),3),round(float(p[2]),3)]
def hit(label,p,d,pitch=0,yaw=0):
    s.p.boxes.append(dict(label=label,center=xyz(p),half=[round(float(x)/2,3) for x in d],height=round(d[2],3),pitch=pitch,yaw=yaw))
def solid(k,p,d,label='solid',c=0,bevel=0):
    box(k,p,d,c,bevel=bevel if s.lod==0 else 0);hit(label,p,d)
def route(name,p,d):
    s.p.routes.append(dict(name=name,center=xyz(p),size=list(d)))
def pier(x,y,w,d,top,k=C,base=-320,label='pier'):
    solid(k,(x,y,(base+top)/2),(w,d,top-base),label)
def floorplate(w,d,k=C,z=0,x=0,y=0):
    pier(x,y,w,d,z,k,label='floor')
def sign(i,p,width,height,side='X',depth=5):
    box('sign'+str(i),p,(depth,width,height) if side=='X' else (width,depth,height))
def bolts(a,b,n,axis='Y',r=1.5):
    if s.lod:return
    for j in range(n):nut(V(a).lerp(V(b),j/max(1,n-1)),axis,r,H)
def guard(a,b,height=99,step=148,col=A):
    d=V(b)-V(a);n=ceil(d.length/step)
    for i in range(n+1):
        if s.lod==2 and 0<i<n:continue
        p=V(a)+d*(i/n);cyl(col,p+Z*(height*.5),2.5,height+3,n=6)
    for j in ([height] if s.lod==2 else [height*.47,height]):rod(col,V(a)+Z*j,V(b)+Z*j,2.55,6)
def ladder(x,y,z,top,axis='Y',w=50):
    d=X if axis=='Y' else Y
    for t in sides:rod(F,V((x,y,z))+d*w*t/2,V((x,y,top))+d*w*t/2,3,6)
    if s.lod<2:
        for i in range(int(z)+18,int(top),31 if not s.lod else 62):rod(H,V((x,y,i))-d*w/2,V((x,y,i))+d*w/2,1.9,6)
def sash(p,w,hh,axis='Y',cols=4,rows=2,color=F):
    def stock(k,x,z,a,b,t):
        pos=V(p)+(X if axis=='Y' else Y)*x+Z*z
        box(k,pos,(a,t,b) if axis=='Y' else (t,a,b))
    stock(J,0,0,w,hh,5)
    if s.lod==2:return
    for t in sides:
        stock(color,0,t*hh/2,w+8,7,12);stock(color,t*w/2,0,7,hh,12)
    if not s.lod:
        for i in range(1,cols):stock(color,(i/cols-.5)*w,0,3,hh,8)
        for i in range(1,rows):stock(color,0,(i/rows-.5)*hh,w,3,8)
def truss(a,b,high,steps,t=11,k=F):
    a,b=V(a),V(b)
    for dz in (0,high):beam(k,a+Z*dz,b+Z*dz,t,t)
    for i in range(steps):
        p=a.lerp(b,i/steps);q=a.lerp(b,(i+1)/steps)
        beam(k,p+Z*(i%2*high),q+Z*((1-i%2)*high),t*.65,t*.65)
        if s.lod==0:beam(k,p,p+Z*high,t*.5,t*.55)
def lockers(x,y,z=0,count=3):
    solid(G,(x,y,z+96),(count*58,54,192),'lockers')
    if s.lod==2:return
    for j in range(count):
        a=x+(j-(count-1)*.5)*58
        box(S,(a,y+27,z+96),(54,4,184));box(B,(a-15,y+30,z+95),(5,5,22))
        if not s.lod:
            for k in range(4):box(D,(a,y+29,z+150+k*6),(31,3,2.6))
def bench(x,y,z=0):
    hit('bench',(x,y,z+45),(235,81,90))
    box('plank',(x,y,85+z),(235,81,10))
    for t in sides:
        for j in sides:box(F,(x+t*104,y+j*32,z+40),(8,8,83))
    box('wood',(x,y,z+26),(208,68,6))
    if s.lod<2:
        box(R,(x+50,y,z+105),(65,35,30),3)
        box(D,(x+50,y,z+118),(67,37,4))
        cyl(F,(x-60,y,z+106),14,32);cyl(B,(x-60,y,z+123),9,3)
        if not s.lod:rail(H,[(x+39,y,z+120),(x+39,y,z+128),(x+61,y,z+128),(x+61,y,z+120)],1.55)
def downlight(x,y,z):
    cyl(D,(x,y,z-34),2,70,n=6)
    turned(F,(x,y,z-70),[(-14,24),(-11,24),(3,9),(14,8)],n=12)
    cyl(L,(x,y,z-85),15,4,n=10)
def stair(x,y,z,run,rise,width,n):
    # Ascending along +X, one ramp collision proxy.
    for i in range(n):
        dx=run/n;dz=rise/n
        box('tread',(x-run/2+dx*(i+.5),y,z+dz*(i+1)-3),(dx+1,width,6))
    for t in sides:
        a=(x-run/2,y+t*(width/2-6),z);b=(x+run/2,y+t*(width/2-6),z+rise)
        beam(F,V(a)-Z*9,V(b)-Z*9,11,25);guard(a,b)
    hit('stairs',(x,y,z+rise/2-7),(hypot(run,rise),width,14),degrees(atan2(rise,run)))
def stores():
    for opened in (False,True):
        start('StoreOpen' if opened else 'StoreClosed','Forced leaf and broken lock. Walk in from +X.' if opened else 'Locked store. Swap the complete room at the same transform.')
        floorplate(450,440)
        for t in sides:
            pier(0,t*210,450,20,305,'brick' if s.city==1 else T if s.city==2 else W,label='return')
            pier(211,t*150,28,120,265,C,label='jamb')
            box(F,(227,t*87,128),(14,12,256))
        pier(-214,0,22,410,305,W,label='back')
        solid(C,(211,0,280),(28,205,50),'header')
        solid('slab',(0,0,316),(450,440,24),'roof')
        sign(6,(227,0,281),201,40)
        box(VY,(222,0,1),(38,171,2))
        if opened:route('foot',(45,0,110),(442,112,214))
        for t in sides:
            # Open leaves fold back against the exterior facade.
            y=t*(136 if opened else 43)
            xp=243 if opened else 221
            solid(R,(xp,y,124),(9,87,248),'leaf',1,1)
            for j in range(-3,4):box(E,(xp+5,y+j*11,123),(5,3,224))
            for z in (14,126,231):
                box(F,(xp+8,y,z),(5,88,7))
                cyl(H,(233,88*t,z),5,22,n=10);bolts((xp+11,y-38,z),(xp+11,y+38,z),4,'X',1.5)
            box(B,(xp+12,y-t*34,116),(9,5,29))
        if not opened:
            box(D,(239,0,121),(8,53,12))
            rim(H,(246,0,116),10,6,6,'X',12);box(A,(248,0,105),(12,21,19),2)
        else:box(A,(242,105,87),(10,21,19),2,rot('X',24))
        box(F,(232,-153,204),(16,39,53));cyl(L,(244,-153,206),13,34,n=12)
        for dz in (-19,19):cyl(F,(244,-153,206+dz),16,5)
        for j in (-10,0,10):rod(F,(257,-153+j,187),(257,-153+j,225),1,6)
        lockers(-96,-165,0,3);bench(-40,157)
        downlight(-22,0,305)
    start('UpgradeCrate','Place on the floor in the open store at (−88,0,0). Lens uses the shared emission mask.')
    solid(G,(0,0,36),(100,67,72),'case',6,1.4)
    box(S,(0,0,69),(102,70,13),5,bevel=1)
    for t in sides:
        box(F,(0,t*24,36),(103,5,74))
        for u in sides:
            box(D,(t*51,u*22,56),(3,9,24),1);box(B,(t*53,u*22,54),(3,6,13))
            nut((t*55,u*22,54),'X',1.3)
        rail(H,[(-11,t*33,43),(-11,t*40,43),(11,t*40,43),(11,t*33,43)],1.55)
        box('tread',(0,22*t,4),(106,12,8),2)
    cyl(D,(0,0,78),15,6,n=18)
    turned(L,(0,0,81),[(0,11),(14,11),(19,8),(21,3)],n=18)
    for j in range(4):
        r=rot('Z',45*j);rail(B,[r@V((x,0,z)) for x,z in [(-13,80),(-13,96),(-7,104),(7,104),(13,96),(13,80)]],.88)
    rim(F,(0,0,91),14,12,2,n=20)

def running(length,engine=False):
    # 150 cm centre gauge. A trim steel tyre, web, hub and axle box at every station.
    wheelbase=length*.31
    box(D,(0,0,106),(length,264,28),8)
    for side in sides:
        box(F,(0,side*135,111),(length,11,24))
        box(H,(0,side*140,120),(length,4,4))
        for x in (-wheelbase,wheelbase):
            box(D,(x,side*100,72),(300,18,45),5)
            for a in ([-98,0,98] if engine else [-87,87]):
                xx=x+a
                if side==1:cyl(F,(xx,0,44),10,201,'Y',8)
                n=[22,14,8][s.lod]
                cyl(F,(xx,side*75,44),44,17,'Y',n)
                if s.lod<2:
                    rim(H,(xx,side*75,44),44.6,40,18,'Y',n)
                    cyl(D,(xx,side*66,44),47,3,'Y',n)
                    cyl(S,(xx,side*86,44),20,7,'Y',12)
                box(F,(xx,side*110,50),(44,23,42),4)
                cyl(S,(xx,side*123,48),14,8,'Y',10)
                if not s.lod:
                    bolts((xx-11,side*127,49),(xx+11,side*127,49),2,'Y',2.6)
                    for z in range(65,89,6):cyl(H,(xx,side*113,z),11,4,n=8)
            if s.lod<2:
                for j in (-1,1):beam(S,(x+j*118,side*115,90),(x+j*40,side*115,42),10,10)
        for j in sides:
            box(R,(j*length/2,side*88,90),(13,75,31))
            cyl(F,(j*(length/2+16),side*88,92),11,31,'X')
            cyl(D,(j*(length/2+32),side*88,92),21,6,'X')
            if s.lod<2:
                bolts((j*length*.48,141*side,107),(j*length*.33,141*side,107),8,'Y',1.75)
                rail(H,[(j*(length/2-64),side*137,113),(j*(length/2-64),side*150,72),(j*(length/2-16),side*150,72),(j*(length/2-16),side*137,113)],2)
        box(F,(side*(length/2+19),0,86),(55,16,16));box(D,(side*(length/2+43),0,91),(16,35,26),4)
    for x in [-wheelbase,wheelbase]:hit('bogie',(x,0,49),(300,244,98))
    hit('frame',(0,0,106),(length+65,289,34))
def boxcar(tipped=False):
    start('Derailed' if tipped else 'Boxcar','Grounded wreck. Do not raise onto track.' if tipped else 'Two sliding panels and a raised interior. Set rail stock at Z +18.',25000)
    running(1260)
    box('plank',(0,0,125),(1240,279,12))
    for t in sides:
        for j in sides:
            solid('rust' if tipped else 'red',(j*380,t*139,267),(464,12,276),'flank')
            for k in range(5):
                x=j*(159+111*k);box(E,(x,t*148,267),(9,9,282))
                bolts((x,t*153,144),(x,t*153,391),6,'Y')
            beam(E,(j*160,t*149,146),(j*593,t*149,399),9,8)
        solid(E,(t*612,0,265),(18,280,280),'end')
        box(F,(0,t*151,400),(1215,16,14))
        x=300 if t==1 else 0
        solid(R,(x,t*158,262),(306,12,267),'slider')
        for j in (-1,1):
            box(D,(x+j*143,t*167,262),(7,8,263))
            beam(E,(x-141,t*166,262),(x+141,t*166,262+j*124),6,7)
        if s.lod<2:
            rail(H,[(x-108,t*163,200),(x-108,t*176,200),(x-108,t*176,265),(x-108,t*163,265)],2.2)
            ladder(t*565,t*164,121,416);sign(7,(-357,t*147,308),161,49,'Y')
            for z in (155,380):box(F,(t*565,t*154,z),(56,24,6))
    for t in sides:box('tin',(0,t*76,419),(1250,157,14),r=rot('X',-t*10))
    hit('roof',(0,0,421),(1250,308,40))
    if tipped:
        r=rot('X',-21);v=[r@p for p in h.part.vertices]
        dz=-min(q.z for q in v)-30
        h.part.vertices=[q+Z*dz for q in v]
        s.p.boxes=[]
        bb=[[f(u[j] for u in h.part.vertices) for j in range(3)] for f in (min,max)]
        hit('wreck',(V(bb[0])+V(bb[1]))*.5,V(bb[1])-V(bb[0]))
def wagons():
    boxcar();boxcar(True)
    start('FlatWagon','Stake pockets, chain stops and timber deck. Add 18 on track.',25000)
    running(1390)
    solid('plank',(0,0,126),(1380,287,13),'deck')
    for t in sides:
        for x in range(-600,601,150):
            box(F,(x,t*144,108),(22,17,28))
            if s.lod<2:rim(H,(x,t*151,119),9,6,5,'Y',10)
        for j in sides:box(A,(j*630,t*142,120),(70,8,12))
    start('TankWagon','Riveted petroleum car. Add 18 on track.',25000)
    running(1350)
    for x in (-415,415):box(D,(x,0,162),(111,217,88),8)
    turned('blue',(0,0,266),[(-628,46),(-619,89),(-596,121),(-568,136),(568,136),(596,121),(619,89),(628,46)],'X',[36,24,14][s.lod])
    hit('tank',(0,0,264),(1254,274,278))
    for x in (-553,-402,-187,187,402,553):rim(F,(x,0,266),140,135,12,'X',24)
    cyl(D,(0,0,407),51,32);cyl(S,(0,0,427),60,9)
    for t in sides:
        box('grate',(0,t*61,404),(298,57,8));guard((-143,t*88,406),(143,t*88,406),81)
        ladder(0,152*t,123,409)
        if s.lod<2:
            for j in sides:rail(H,[(j*25,t*152,401),(j*25,t*152,432),(j*25,t*82,432),(j*25,t*82,404)],3)
            sign(7,(293,t*136,273),180,50,'Y')
def locomotive():
    start('Locomotive','Cinderhook 283. Sealed cab, paired three-axle bogies. +X is the chevron end. Add 18 on track.',60000)
    running(1760,True)
    solid(G,(0,0,137),(1754,324,29),'walkway',14)
    solid(G,(-225,0,273),(1200,218,246),'hood',12,3)
    solid(G,(469,0,298),(328,306,296),'cab',22,4)
    solid(G,(727,0,231),(244,273,165),'nose',28,5)
    box(S,(467,0,448),(365,332,19),31,bevel=3)
    for t in sides:
        sash((635,t*70,376),118,105,'X',2,1)
        sash((460,t*154,374),170,101,'Y',2,1)
        box(D,(363,t*155,271),(90,9,215),3);box(G,(363,t*161,269),(81,6,204),3)
        sash((363,t*166,329),61,62,'Y',1,1)
        box(B,(389,t*166,255),(6,6,22))
        for j in range(6):
            x=-724+j*163
            box(S,(x,t*111,273),(157,8,218),2)
            box(G,(x,t*116,208),(147,6,77),2)
            box('grate',(x,t*117,314),(141,6,116))
            if s.lod<2:
                for z in range(264,369,10 if not s.lod else 22):
                    box(D,(x,t*124,z),(137,8,5),r=rot('X',t*19))
                bolts((x-61,t*119.5,185),(x+61,t*119.5,185),4,'Y')
                box(H,(x+54,t*121,224),(4,5,21))
        guard((-846,t*156,149),(299,t*156,149),103,118,'cream')
        guard((640,t*156,150),(856,t*156,150),89,110,Q)
        sign(7,(196,t*119,220),143,56,'Y')
        for j in sides:
            box(F,(j*820,t*163,140),(85,19,12));ladder(j*820,t*169,49,155)
            rail(H,[(j*786,t*166,141),(j*786,t*166,269),(j*857,t*166,269),(j*857,t*166,141)],3)
        for z in (198,266):beam(A,(851,0,z-27),(851,t*112,z+27),19,24)
        lamp(854,t*94,162,13);lamp(854,t*94,162,13,True)
        if not s.lod:
            rod(F,(642,t*38,327),(642,t*100,392),1.7)
            rail(K,[(878,t*31,107),(907,t*31,108),(941,t*40,77),(919,t*56,40)],4)
        box(VY,(866,t*105,117),(10,87,21))
        box(F,(-57,t*79,58),(355,62,65),10,bevel=3)
    for x in (-673,-410):
        cyl(D,(x,0,404),87,17,n=24)
        cyl('grate',(x,0,414),79,6,n=24)
        if s.lod<2:
            for j in range(4):rod(H,V((x,0,419))+rot('Z',45*j)@X*81,V((x,0,419))-rot('Z',45*j)@X*81,2)
    for x in (-100,68):
        cyl(F,(x,0,411),26,40);cyl(O,(x,0,432),21,4)
        rim(H,(x,0,431),30,24,7,n=16)
    box(G,(640,0,431),(54,75,43),8)
    for y in (-17,17):lamp(670,y,431,14);lamp(670,y,431,14,True)
    if not s.lod:
        rail(B,[(256,0,395),(256,0,432),(281,0,432)],5)
        turned(B,(284,0,432),[(-4,4),(18,6),(34,15)],'X',16)
    box(D,(0,0,69),(533,139,76),16)
    hit('fuel',(0,0,62),(541,224,82))

def tracks():
    for split in (False,True):
        d=2000 if split else 1000
        start('Switch' if split else 'Track10','20 m, straight plus parallel exit at UE Y +450. Use a 20 m pitch.' if split else '10 m pitch. Rail head at +18. Locked ballast footing.',25000 if split else 8000)
        for j in range(d//250):
            x=-d/2+125+250*j
            dy=450*(.5+.5*sin(pi*x/d)) if split else 0
            pier(x,-dy/2,250.0,325+dy,-4,'stone',label='ballast')
        for i in range(d//50):
            x=-d/2+25+50*i;dy=450*(.5+.5*sin(pi*x/d)) if split else 0
            box('timber',(x,-dy/2,0),(24,274+dy,10),1 if not s.lod else 0)
            if not s.lod:
                for y in [-75,75]:
                    box(F,(x,y,5),(18,32,3))
                    for j in sides:box(H,(x,y+12*j,8),(8,6,5))
        for y in [-75,75]:
            for z,w,hh,k in [(11,6,13,F),(16,12,4,H),(6,17,3,F)]:
                box(k,(0,y,z),(d,w,hh))
                if split:
                    def pt(i):return V((-1000+100*i,y-225*(1-cos(pi*i/20)),z))
                    for j in range(1,20):
                        a,b=pt(j),pt(j+1);v=(b-a).normalized()*.5
                        beam(k,a-v,b+v,w,hh)
        if split:
            box(D,(-340,177,20),(128,54,41))
            rod(F,(-340,177,39),(-364,177,102),4);cyl(R,(-364,177,104),12,11,'Y')
            hit('lever',(-340,177,51),(128,57,108))
    start('BufferStop','Mount at track datum. Stop face towards +X.')
    for t in sides:
        pier(0,75*t,36,34,23,F)
        beam(E,(-138,t*75,19),(18,t*75,104),18,21)
        beam(E,(90,t*75,19),(18,t*75,104),18,21)
        box(F,(-18,t*75,23),(277,19,14))
        cyl(D,(52,t*75,94),21,19,'X');cyl(K,(69,t*75,94),27,17,'X')
    box(VY,(28,0,97),(31,286,54));hit('stop',(0,0,63),(260,288,126))
    for t in sides:bolts((45,t*112,83),(45,t*112,111),3,'X',3)
def shed(port=False):
    start('Warehouse' if port else 'EngineShed','24 m open workshop. Clear central route at grade. Room socket on south service aisle.',25000 if port else 60000)
    wall=T if port else 'brick';frame='blue' if port else E
    floorplate(2400,1540,'slab')
    for t in sides:
        for j in range(6):
            x=-1000+j*400
            box(wall,(x,751*t,389),(400,38,778))
            box(C,(x,728*t,62),(400,24,124))
            sash((x,730*t,495),305,251,'Y',5,3)
            sash((x,772*t,495),305,251,'Y',5,3)
            if s.lod<2:
                box(A,(x,360*t,1),(384,10,2))
                box('tread',(x,175*t,1),(399,17,2))
        hit('outer wall',(0,749*t,389),(2400,85,778))
        for j in (-1,1):
            pier(t*1179,527*j,42,486,777,wall,label='end return')
            box(S,(t*1207,448*j,251),(20,288,502))
            for a in range(4):box(F,(t*1218,j*(313+88*a),247),(12,10,484))
            for a in range(3):box(F,(t*1218,448*j,42+a*207),(11,286,9))
            box(VY,(t*1222,293*j,192),(17,15,384))
            box(Q,(t*1206,j*692,318),(20,86,636))
        solid(wall,(t*1179,0,658),(42,597,240),'lintel')
        box(F,(t*1214,0,524),(24,1184,24))
        for j in range(14):
            y=(j-6.5)*42;box('stone',(t*1208,y,573-.00032*y*y),(19,44,53),r=rot('X',-y*.036))
        sign(0,(t*1202,0,680),750,117,depth=10)
        loft(wall,[[(x,y,z) for y,z in [(-770,774),(770,774),(0,1067)]] for x in (t*1160,t*1196)])
        # Crown skylights on a continuous metal saddle.
        length=hypot(808,303)
        for j in range(6):
            x=-1000+j*400
            box(T,(x,t*404,920),(400.2,length+3,23),r=rot('X',-t*degrees(atan(.375))))
            box(J,(x,t*332,963),(317,245,14),r=rot('X',-t*degrees(atan(.375))))
            if s.lod<2:
                for idx in range(-2,3):box(F,(x+idx*78,t*332,971),(5,253,7),r=rot('X',-t*degrees(atan(.375))))
        box(F,(0,t*777,779),(2410,48,44))
        for j in range(7):
            x=-1180+j*393
            pier(x,t*704,34,41,788,frame,label='column')
            box(C,(x,t*704,64),(69,76,129));box(F,(x,t*704,137),(67,69,19))
            beam(frame,(x,745*t,759),(x,0,1046),21,26)
            beam(frame,(x,705*t,512),(x,405*t,773),18,21)
            if s.lod<2:
                bolts((x,t*682,139),(x,t*682,391),6,'Y',3)
                rod(F,(x,t*696,614),(x,t*696,765),6)
            if t>0:
                truss((x,-705,718),(x,705,718),78,12,12,frame)
                if j%2:downlight(x,0,718)
        # Catwalk and supported stair. The truck does not share this lane.
        if t==1:
            solid('grate',(220,606,349),(1550,194,21),'catwalk')
            guard((-548,515,360),(989,515,360),105,185)
            stair(-829,609,0,551,360,154,20)
            for x in (-509,-111,282,677,972):beam(F,(x,706,170),(x,530,343),14,17)
            for x in (-240,543):bench(x,642)
            lockers(857,659)
        else:
            lockers(770,-645,0,5);bench(-796,-611)
            if port:
                for j in range(3):rim('wood',(-864+j*110,-724,274),57,45,20,'Y',18)
            else:
                for j in range(3):cyl('blue',(-490+j*78,-649,49),35,98)
    box(F,(0,0,1067),(2425,42,32))
    hit('roof',(0,0,904),(2410,1610,390))
    sign(2,(166,730,270),333,57,'Y')
    route('truck',(0,0,200),(2500,406,392))
    route('foot to store',(464,-370,110),(102,520,212))
def railbuildings():
    shed()
    start('SignalTower','Enclosed elevated signal room and ground-level service alcove.',25000)
    floorplate(634,473)
    for t in sides:
        pier(t*226,0,40,415,515,'brick')
        box(F,(t*226,0,482),(66,430,70))
    solid(C,(0,0,514),(696,531,32),'balcony')
    solid('brick',(0,-38,602),(569,338,147),'cabin')
    solid('tin',(0,-38,885),(645,422,38),'roof')
    hit('windows',(0,-38,768),(568,338,204))
    for t in sides:
        sash((0,-38+t*166,770),563,193,'Y',8,2)
        sash((t*281,-38,770),334,193,'X',5,2)
        box(F,(t*285,132,771),(15,15,210))
    guard((-332,249,528),(334,249,528));ladder(-188,262,0,608)
    sign(4,(0,132,610),345,84,'Y')
    hit('signal',(188,0,1187),(260,38,570));rod(F,(188,0,905),(188,0,1471),9);cyl(D,(188,0,906),42,32)
    for j in range(3):
        z=1022+j*166
        box(F,(188,0,z),(197,14,14));box(R,(256,0,z+8),(156,14,31),r=rot('Y',-11 if j==0 else 11))
        cyl(L if not j else K,(162,12,z),17,19,'Y')
    lockers(-77,-153,0,2)
    start('WaterCrane','Fixed water spout. Swing end extends towards +Y in Unreal.')
    pier(0,0,138,138,28)
    cyl(F,(0,0,258),30,469);cyl(D,(0,0,62),54,69)
    pipe(F,[(0,0,448),(0,0,506),(0,-31,535),(0,-366,535),(0,-395,506),(0,-395,455)],20,12)
    for z in [84,123,419,474]:cyl(S,(0,0,z),38,15)
    for y in [-74,-268,-364]:cyl(D,(0,y,535),26,14,'Y')
    rod(H,(0,0,280),(0,-275,514),5)
    cyl(K,(0,-395,439),21,76)
    cyl(B,(52,0,159),9,56,'X')
    rim(R,(79,0,159),42,36,6,'X')
    for j in range(3):rod(R,V((79,0,159))+rot('X',60*j)@Y*39,V((79,0,159))-rot('X',60*j)@Y*39,3)
    hit('standpipe',(0,0,276),(98,98,507));hit('spout',(0,-190,488),(56,446,174))
    start('Platform10','10 m pitch. Walking surface +115. Canopy clearance 395.',25000)
    pier(0,0,1000,512,115,label='platform')
    for t in sides:
        box(A,(0,t*235,116),(1000,29,2))
        box(Q,(0,t*257,94),(1000,5,22))
        x=t*250
        pier(x,0,23,21,555,F)
        for u in sides:beam(F,(x,0,365),(x,u*234,523),12,16)
        box(T,(0,t*150,554),(1000,309,14),r=rot('X',-t*10))
        box(G,(0,t*301,520),(1000,13,36))
    hit('canopy',(0,0,556),(1000,611,102));sign(3,(0,0,464),219,60,'Y')
    for x in (-95,95):rod(F,(x,0,487),(x,0,575),3)
    for x in (-110,110):box(F,(x,-105,139),(9,60,48))
    box(N,(0,-105,164),(268,52,9));hit('bench',(0,-105,141),(270,65,53))
    for portal in (False,True):
        d=135 if portal else 1000
        start('Portal' if portal else 'Underpass10','Set centre 567.5 beyond end module centre. Dress both ends.' if portal else 'Level cut-and-cover tube. 10 m pitch, travel along X.')
        floorplate(d,826)
        for t in sides:
            pier(0,341*t,d,144,570,'brick' if portal else C,label='wall')
            box(F,(0,t*266,383),(d,14,22));box(Q,(0,t*268,141),(d,5,48))
            if portal:
                for x in sides:box(VY,(x*69,t*295,182),(9,53,364))
            else:
                for z in (326,343):cyl(F,(0,t*259,z),5,d,'X')
                for x in (-354,0,354):box(E,(x,t*254,234),(18,22,469))
        solid(C,(0,0,524),(d,826,111),'roof')
        if portal:
            for t in sides:box(VY,(t*69,0,495),(8,589,49))
        else:
            for y in (-178,178):box(L,(0,y,464),(177,15,9))
        route('truck',(0,0,214),(d,476,423))

def railmonuments():
    start('Gantry','Portal crane. Aligned to straddle the X lane.',25000)
    for t in sides:
        pier(0,752*t,526,118,40)
        for j in sides:
            beam(E,(j*212,752*t,42),(j*103,752*t,1070),45,49)
            box(D,(j*206,752*t,66),(105,92,68))
            if t<0:truss((j*109,-825,1060),(j*109,825,1060),151,14,18,E)
            
        for j in range(4):
            z=95+j*240;w=210-j*26
            beam(E,(-w,752*t,z),(w-26,752*t,z+240),14,16)
            beam(E,(w,752*t,z),(-w+26,752*t,z+240),14,16)
        hit('frame',(0,752*t,557),(490,104,1088))
    solid('grate',(0,0,1054),(289,1670,24),'bridge')
    for x in [-111,111]:guard((x,-806,1215),(x,806,1215))
    box(F,(0,201,1020),(220,307,61))
    for x in sides:rod(K,(x*30,201,1001),(x*30,201,666),3)
    cyl(A,(0,201,677),42,43,'Y');rim(F,(0,201,607),42,28,23,'Y')
    solid(G,(0,-594,951),(205,183,185),'cab');sash((105,-594,971),160,91,'X')
    ladder(0,808,41,1210)
    hit('hook',(0,201,770),(91,79,437))
    route('truck',(0,0,245),(600,785,480))
    start('WaterTower','Landmark. Tank diameter 11 m, top 42 m. Reserve a keep-out square around the bracing.',25000)
    for j in range(8):
        a=rot('Z',45*j);b=rot('Z',45*(j+1))
        q=a@X*462;p=b@X*462
        pier(q.x,q.y,105,105,93)
        box(F,q+Z*1559,(43,45,2950),r=a)
        hit('stanchion',q+Z*1560,(64,64,2940))
        for m in range(5):
            z=94+m*586
            beam(F,q+Z*z,p+Z*(z+586),11,14);beam(F,p+Z*z,q+Z*(z+586),11,14)
            beam(F,q+Z*z,p+Z*z,17,24)
        beam(F,q+Z*2663,a@X*588+Z*3035,22,23)
    cyl(D,(0,0,3040),633,41,n=32)
    cyl(R,(0,0,3510),550,917,n=40)
    cyl(Q,(0,0,3520),554,202,n=40)
    for z in (3102,3320,3650,3897,3954):rim(F,(0,0,z),563,546,17,n=40)
    for j in range(32):
        p=rot('Z',j*360/32)@X
        if s.lod<2:rod(E,p*554+Z*3070,p*554+Z*3956,6,6)
        rod(F,p*623+Z*3054,p*623+Z*3174,4,6)
    for z in (3115,3173):rim(F,(0,0,z),629,620,7,n=32)
    turned('rust',(0,0,3967),[(-7,593),(10,588),(188,38)],n=40)
    cyl(F,(0,0,4168),32,63)
    cyl(D,(0,0,1512),37,3026)
    hit('lattice',(0,0,1510),(946,946,3020));hit('riser',(0,0,1515),(80,80,3030));hit('tank',(0,0,3600),(1256,1256,1163))
    if s.lod<2:ladder(0,-480,0,3025)
def make(city,lod):
    s.city=city;s.lod=lod;s.parts={}
    if city==1:
        wagons();locomotive();tracks();railbuildings();railmonuments()
    elif city==2:portcity()
    else:mallcity()
    stores()
    return s.parts


# Greywake. All three cuts share the exact same section at x = +/-1200.
def freighter():
    for end in (-1,0,1):
        key=('Stern','Mid','Bow')[end+1]
        start('Freighter'+key,['Bridge and stack, snap at X -2400.','Drive across the beam along Y. Deck at +938.','Forecastle, snap at X +2400.'][end+1],60000)
        if end:
            # Plan section of each strake. The bottom leans back from the bow.
            stations=[(-1200,850),(-590,850),(0,779),(500,610),(920,347),(1200,38)] if end>0 else [(-1200,850),(-228,850),(450,833),(943,756),(1200,585)]
            for (x,w),(xx,ww) in zip(stations,stations[1:]):
                def shell(z,shrink):
                    a,b=(x*end,xx*end)
                    return [(a,(w-shrink),z),(a,-(w-shrink),z),(b,-(ww-shrink),z),(b,(ww-shrink),z)]
                loft([E,'rust','blue','blue','deck'],[shell(z,k) for z,k in [(-320,34),(55,0),(219,0),(557,0),(905,0),(938,0)]])
                hit('hull',((x+xx)*end*.5,0,309),(xx-x,w+ww,1258))
                for t in sides:
                    a=V((x*end,t*w,938));b=V((xx*end,t*ww,938))
                    guard(a-Y*t*18,b-Y*t*18,105,179,Q)
                    for z in (213,891):
                        beam(E if z==213 else F,a+Z*(z-938),b+Z*(z-938),17,14)
                    if s.lod<2:
                        for j in range(3):
                            p=a.lerp(b,(j+.5)/3)-Z*183
                            cyl(D,p,29,13,'Y',12);cyl(J,p+Y*t*7,21,5,'Y',12)
                            if s.lod==0:rim(H,p+Y*t*11,26,21,7,'Y',12)
            if end<0:
                for j in range(3):
                    z=938+j*269
                    w=[1132,1024,1390][j];d=[1048,882,635][j];x=[-137,-162,25][j]
                    solid(Q,(x,0,z+133),(d,w,269),'deckhouse',38)
                    solid(F,(x,0,z+265),(d+76,w+70,22),'gallery')
                    for t in sides:
                        sash((x,t*w/2,z+162),d-154,119,'Y',6,1)
                        sash((x+t*d/2,0,z+162),w-151,117,'X',10,1)
                        guard((x-d/2,t*(w/2+26),z+269),(x+d/2,t*(w/2+26),z+269),85,160,Q)
                        if s.lod<2:
                            for k in range(4):box(E,(x+t*(d/2+3),-w/2+108+k*138,z+48),(9,71,8))
                solid(E,(-716,0,1524),(355,385,1174),'funnel',76)
                box(D,(-716,0,2074),(368,397,115),76)
                for j in (-1,1):cyl(K,(-716,j*84,2132),72,46,n=20)
                cyl(F,(93,0,2010),13,551)
                for z,w in [(1882,469),(2044,298),(2186,176)]:
                    box(Q,(93,0,z),(18,w,12))
                    for t in sides:rod(K,(93,t*w*.48,z),(93,0,2272),2.6)
                for t in sides:sign(1,(792,t*851,627),666,114,'Y')
                hit('mast',(93,0,2014),(41,458,556))
            else:
                solid('grate',(-564,0,979),(1052,1181,86),'hatch',31)
                for j in range(8):box(F,(-1035+j*133,0,1027),(12,1182,16))
                for t in sides:
                    cyl(F,(369,259*t,978),79,84);cyl(D,(369,259*t,1021),91,13)
                    sign(1,(-866,851*t,613),552,96,'Y')
                    if not s.lod:
                        for z in range(135,745,38):box(Q,(-1150,850*t,z),(19 if z%76 else 31,5,6))
                cyl(F,(741,0,1269),11,671);box(F,(741,0,1495),(16,228,17))
                for t in sides:rod(K,(741,0,1589),(0,531*t,938),2.5)
                hit('post',(741,0,1272),(38,40,681))
        else:
            floorplate(2400,1700,'tread')
            for t in sides:
                for z,hh,k in [(109,222,E),(416,396,'blue')]:
                    solid(k,(t*796,0,z),(808,1700,hh),'hold wall')
                for y in (-850,850):
                    box(E,(t*796,y,213),(808,16,14));box(F,(t*796,y,891),(808,16,14))
                    box(VY,(t*399,y,216),(33,17,432))
                    beam(E,(t*402,y,427),(t*218,y,609),34,35)
                    box(F,(t*198,y,610),(399,27,25))
                    for a in range(6):
                        x=t*(466+135*a)
                        if s.lod==0:bolts((x,y*1.003,239),(x,y*1.003,583),8,'Y',6)
                    box('rust',(t*785,y,885),(810,21,12))
                    for j in range(4):box('rust',(t*(476+198*j),y,410),(8,7,790))
                for j in range(7):
                    y=-827+j*275
                    box(E,(t*385,y,302),(34,26,605))
                    beam(E,(t*383,y,423),(t*215,y,617),29,28)
                    if t>0:
                        box(F,(0,y,607),(787,28,22))
                        if j%2==1:downlight(0,y,610)
                box(A,(t*322,0,23),(38,1700,46))
                hit('kerb',(t*322,0,23),(38,1700,46))
                if s.lod<2:
                    for z in (105,135,365):rod(F,(365*t,-850,z),(365*t,850,z),6)
                    for x in (-641,641):cyl(D,(x,850*t,787),33,19,'Y')
                guard((-1188,t*832,938),(1188,t*832,938),105,169,Q)
                solid('deck',(625*t,0,977),(1043,1261,82),'hatch',17)
                for j in range(8):box(F,(t*(170+j*129),0,1021),(10,1257,14))
            solid('blue',(0,0,776),(2400,1700,324),'deckhead')
            route('truck across Y',(0,0,228),(555,1800,450))
def quaycrane():
    start('QuaysideCrane','45 m shear legs. The boom points +X over the water. Truck travels along Y between the bogies.',60000)
    for t in sides:
        for u in sides:
            x=t*934;y=u*713
            pier(x,y,225,798,54)
            box(D,(x,y,142),(187,693,184),33)
            for j in range(-2,3):
                cyl(F,(x,y+j*128,123),68,206,'X',18);cyl(S,(x,y+j*128,123),40,221,'X',12)
            a=V((x,y,207));b=V((t*643,u*351,2831))
            beam(R,a,b,133,156)
            if not s.lod:
                for side in sides:beam(E,a+X*side*66,b+X*side*66,168,13)
            for j in range(5):
                p=a.lerp(b,j/5)
                box(E,p,(186,168,55));box(F,p+Z*35,(164,158,15))
            hit('leg',(t*789,u*534,1488),(475,540,2810))
            hit('bogie',(x,y,145),(230,709,201))
            if not s.lod:
                for j in range(-2,3):bolts((x+t*98,y+j*128-33,163),(x+t*98,y+j*128+33,163),4,'X',5)
        for j in range(4):
            a=V((t*934,-713,207)).lerp(V((t*643,-351,2831)),j/4)
            b=V((t*934,713,207)).lerp(V((t*643,351,2831)),(j+1)/4)
            beam(E,a,b,41,48);beam(E,(a.x,-a.y,a.z),(b.x,-b.y,b.z),41,48)
        box(R,(t*834,0,998),(158,1305,122))
        hit('crossbeam',(t*834,0,998),(170,1305,122))
        truss((-1811,t*321,2870),(3750,t*321,2870),298,32,36,R)
        guard((-1811,t*321,3176),(3750,t*321,3176),104,208,Q)
        beam(R,(-645,t*327,3082),(326,t*327,4433),74,77)
        beam(R,(699,t*327,3064),(326,t*327,4433),84,88)
        for x in (-1738,1975,3306):
            rod(D,(326,t*327,4409),(x,t*327,3167),12,8)
            rod(F,(369,t*327,4416),(x+54,t*327,3167),8,8)
        for j in range(2):rod(K,(1833+j*383,t*194,2848),(1833+j*383,t*194,1332),5)
        hit('headstay',(185,t*327,3785),(1548,125,1397))
    solid(F,(973,0,2857),(5575,704,49),'boom')
    for j in range(17):
        x=-1791+j*345
        beam(E,(x,-333,3164),(x,333,3164),28,23)
        if not s.lod:beam(E,(x,-333,3164),(x+336,333,3164),17,18)
    box(R,(326,0,4440),(186,818,120))
    solid(E,(-1314,0,3395),(926,805,462),'machine room',26)
    for t in sides:
        sash((-1314,t*403,3432),790,129,'Y',8,2)
        sign(0,(-1314,t*404,3267),727,112,'Y')
    solid(A,(2025,0,2778),(556,514,171),'trolley')
    solid(Q,(1634,-259,2677),(255,233,350),'crane cab')
    sash((1762,-259,2692),203,221,'X')
    sash((1634,-376,2692),211,221)
    solid(A,(2025,0,1313),(633,486,81),'spreader')
    for t in sides:box(VY,(2025,t*244,1315),(604,11,54))
    route('truck along Y',(0,0,326),(850,2480,634))

def incline(run,rise,width,foundation=True):
    # Centre the collision plane half a thickness below the drivable face.
    a=degrees(atan2(rise,run));c=cos(radians(a));si=sin(radians(a))
    if foundation:panel(C,[(-run/2,-320),(run/2,-320),(run/2,rise),(-run/2,0)],0,width)
    else:beam(C,(-run/2,0,-13/c),(run/2,0,rise-13/c),width,26)
    hit('incline',(0,0,rise/2-13/c),(hypot(run,rise),width,26),a)
    if foundation:hit('plinth',(0,0,-171),(run,width,298))
    for t in sides:
        p=V((-run/2,t*(width/2-15),0));q=V((run/2,p.y,rise))
        beam(A,p+Z*14,q+Z*14,29,35);guard(p,q,105,160)
        hit('side rail',(0,p.y,rise/2+48),(hypot(run,rise),32,118),a)
        if not s.lod:beam('tread',(-run/2,108*t,0),(run/2,108*t,rise),36,2)
def quay():
    for corner in (False,True):
        start('Corner' if corner else 'Quay10','500 square turn. Exposed faces +X and +Y.' if corner else '10 m pitch. Fender side towards UE +Y. Top at zero.')
        w=500 if corner else 1000
        pier(0,0,w,500,0,C,-611,'wall')
        for j in range(1+int(corner)):
            q=rot('Z',90*j)
            box('stone',q@V((0,-214,-27)),(w,93,53),r=q)
            box(A,q@V((0,-186,1)),(w,13,2),r=q)
            for t in sides:
                a=t*w*.25
                box('timber',q@V((a,-263,-274)),(61,36,519),r=q)
                if s.lod<2:
                    rim(K,q@V((a,-293,-132)),66,33,43,q@Y,20)
                    for u in sides:rod(F,q@V((a+u*27,-303,-113)),q@V((a+u*77,-258,-13)),2)
                    for z in (-48,-218,-387):cyl(H,q@V((a,-285,z)),8,12,q@Y)
        if not corner:ladder(0,-264,-520,55)
        if not corner:
            for z in (-489,-204,-26):box(F,(0,-255,z),(61,28,7))
    start('Causeway','Climb 300 in 2000 along +X. Abut the high end to quay grade.')
    incline(2000,300,660)
    start('Bollards','Pair of cast mooring bitts on one anchored plate.')
    pier(0,0,196,82,9,F)
    for t in sides:
        turned(D,(51*t,0,8),[(0,34),(9,34),(18,24),(55,24),(61,35),(74,35)],n=20)
        cyl(A,(51*t,0,79),34,9,n=20)
        for j in sides:bolts((t*88,j*31,9),(t*15,j*31,9),3,'Z',4)
    hit('bitts',(0,0,45),(171,72,85))
    start('MooringRope','Coiled hawser with a loose eye. Orient away from the lane.')
    pts=[]
    for j in range(145):
        a=tau*j/18;r=45+8*sin(a*.25)
        pts.append((r*cos(a)*1.45,r*sin(a)+cos(a*.625)*5,5+j*.51))
    pipe('timber',pts,6,7)
    pipe('wood',[(61,0,5),(94,-32,5),(124,-27,5),(135,-9,5),(122,9,5),(88,-20,5)],5)
    for j in range(7):cyl(F,(80+j*2,-21,9),10,1.8,'X',8)
    hit('rope',(23,0,44),(201,106,88))
def boxes():
    for j,spec in enumerate([[(0,0,0)],[(0,-123,0),(0,123,0),(0,-123,259)],[(0,-123,0),(0,123,0),(0,123,259),(0,-123,259),(0,0,518)]]):
        start('Stack'+'ABC'[j],['Single 20 ft can. Door end +X.','Two below, one above.','Five cans in a stepped stack.'][j])
        for ix,(x,y,base) in enumerate(spec):
            z=base+129.5;k=['rust','blue',G,Q,E,'blue',S][ix+j]
            solid(k,(x,y,z),(605,242,259),'container',4)
            for t in sides:
                for zz in (-122,122):
                    box(D,(x,y+t*121,z+zz),(606,9,15))
                    for u in sides:box(H,(x+u*294,y+t*114,z+zz),(17,17,15))
                for u in sides:box(F,(x+u*298,y+t*119,z),(11,8,245))
                if s.lod<2:
                    for a in range(-265,266,27 if not s.lod else 54):box(k,(x+a,y+t*121,z),(12,7,230))
                    box(k,(x+304,y+t*58,z),(9,112,227))
                    for a in (23,89):
                        rod(H,(x+310,y+t*a,z-118),(x+310,y+t*a,z+118),2.8,6)
                        box(H,(x+314,y+t*a,z-38),(7,36,5))
                    sign(7,(x-153,y+t*124,z+61),174,47,'Y')
                box(F,(x+306,y+t*2,z),(11,5,234))
def stacker():
    start('ReachStacker','A stranded handler with a bent lifting head. Forks point +X.')
    solid(A,(-57,0,122),(598,237,149),'chassis',29,6)
    solid(E,(-273,0,214),(207,276,137),'counterweight',17)
    for t in sides:
        for x in (-243,180):
            cyl(K,(x,143*t,82),82,72,'Y',20)
            cyl(F,(x,179*t,82),49,11,'Y',18);cyl(A,(x,186*t,82),34,13,'Y',16)
            for j in range(16):
                r=rot('Y',j*22.5)
                box('tread',V((x,143*t,82))+r@Z*81,(16,68,5),r=r)
            hit('tyre',(x,144*t,83),(170,86,166))
        beam(A,(-185,t*88,188),(68,t*88,344),34,41)
        rod(H,(-112,t*94,195),(253,t*94,308),10)
        cyl(D,(-169,t*101,275),24,58,'Y')
        box(VY,(-275,t*138,232),(142,8,36))
    solid(G,(-57,-76,279),(163,137,190),'cab',7)
    sash((-57,-145,296),135,114,'Y',2,1)
    sash((26,-76,296),121,114,'X',1,1)
    box(A,(-57,-76,373),(185,155,19),9)
    beam(E,(-208,45,272),(351,45,407),81,95)
    beam(F,(326,45,399),(555,45,444),58,66)
    beam(A,(544,45,464),(606,0,242),44,44)
    solid(A,(611,0,246),(119,558,48),'spreader')
    for t in sides:box(F,(650,t*237,194),(39,38,102))
    hit('boom',(179,45,362),(829,112,115),12)
    hit('joint',(576,20,353),(109,100,226))
def portbuildings():
    shed(True)
    start('HarbourOffice','Pedestrian entrance at +X. Service counter, pigeonholes and roof aerial.',25000)
    floorplate(893,713,'tile')
    pier(-433,0,27,713,382,'brick',label='back')
    for t in sides:
        pier(0,t*343,891,29,385,W,label='side')
        pier(433,t*229,28,255,385,'brick',label='front')
        for u in sides:sash((0,t*(344+u*15),216),726,167,'Y',8,2,G)
        sash((449,t*233,199),181,158,'X',2,2)
        box(G,(450,93*t,133),(30,15,266))
        box(U,(0,t*356,57),(891,13,113))
    solid(W,(430,0,324),(34,227,128),'lintel')
    solid('slab',(0,0,396),(1004,794,39),'roof')
    sign(4,(449,0,324),465,74)
    solid(N,(-88,78,62),(80,429,124),'desk');box(Q,(-88,78,128),(96,447,11))
    lockers(-266,-281,0,4);bench(153,-251)
    for j in range(6):box('wood',(-391,40,47+j*42),(58,506,6))
    for j in range(8):box(N,(-391,-211+j*72,152),(54,5,210))
    hit('shelves',(-391,40,151),(58,516,216))
    downlight(130,0,381)
    rod(F,(-335,221,412),(-335,221,1006),6)
    for z in (920,960,1003):rod(H,(-442,221,z),(-228,221,z),4)
    hit('aerial',(-335,221,707),(21,21,604))
    route('foot',(257,0,117),(573,142,227))
    start('Silos','Twin cement silos. Loading pipes face +X.',25000)
    for t in sides:
        y=t*426
        pier(0,y,734,765,53)
        cyl('stone',(0,y,1223),355,2351,n=32)
        hit('bin',(0,y,1229),(711,719,2360))
        for z in range(118,2401,263):rim(F,(0,y,z),363,348,14,n=32)
        turned('tin',(0,y,2396),[(0,360),(125,76)],n=32)
        cyl(R,(0,y,2543),67,52)
        hit('cap',(0,y,2477),(694,694,171))
        pipe(G,[(445,y,47),(445,y,2442),(429,y,2476),(105,y,2540),(54,y,2540)],19,10)
        for z in range(131,2383,291):box(F,(385,y,z),(118,25,17))
        hit('pipe',(442,y,1254),(45,45,2449))
        if s.lod<2:
            ladder(-363,y,0,2398,'X')
            for z in range(67,2400,304):box(F,(-350,y,z),(37,56,6))
    solid('grate',(0,0,2392),(224,445,31),'bridge')
    for t in sides:guard((t*105,-217,2405),(t*105,217,2405))
    start('Beacon','Landmark. Striped harbour light with a double balcony and hooded lantern.',25000)
    pier(0,0,1024,1024,138,'stone')
    for j in range(7):
        z=132+j*491;a=427-30*j
        turned(Q if j%2==0 else R,(0,0,z),[(0,a),(492,a-30)],n=32)
        hit('tower',(0,0,z+245),(2*a,2*a,492))
        rim('stone',(0,0,z+12),a+13,a-11,21,n=32)
        for k in [0,180]:
            r=rot('Z',k+j*90);box(F,r@V((a-14,0,z+227)),(23,76,151),r=r)
            box(J,r@V((a-2,0,z+227)),(6,57,134),r=r)
    for z in (3571,3903):
        cyl(F,(0,0,z),342,37,n=32)
        for j in range(20):
            d=rot('Z',18*j)@X;rod(Q,d*327+Z*z,d*327+Z*(z+115),4,6)
        rim(Q,(0,0,z+112),333,322,9,n=20)
    cyl(Q,(0,0,3750),219,352,n=24)
    cyl(L,(0,0,4087),182,349,n=16)
    for j in range(16):
        d=rot('Z',22.5*j)@X;rod(F,d*185+Z*3903,d*185+Z*4269,8,6)
    turned(R,(0,0,4248),[(0,264),(40,264),(190,29)],n=24)
    cyl(F,(0,0,4526),10,186);hit('lantern',(0,0,4042),(642,642,978))
def portcity():
    quay();quaycrane();freighter();boxes();stacker();portbuildings()
