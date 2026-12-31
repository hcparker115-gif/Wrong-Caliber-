"""Industry expansion. Blender-space centimetres, +X forward, port to starboard converted at manifest write."""
from industry_parts import *
import industry_parts as b
from belt_spec import *
import random
cloth='clock'
def make(city,lod):
    assert city in sets
    s.city=city[1:];s.code=city;s.lod=lod;s.parts={}
    random.seed(147)
    {'CX':dress,'C4':airfield,'C5':depot,'C6':dam,'OP':homes}[city]()
    if city in ('C4','C5','C6'):stores()
    for key,p in s.parts.items():
        p.name=city+'_'+key
        if city=='CX':p.limit=4000
        if not p.boxes:
            bb=[V([f(v[j] for v in p.vertices) for j in range(3)]) for f in (min,max)]
            s.p=p;hit('assembly',(bb[1]+bb[0])*.5,bb[1]-bb[0])
    return s.parts
def pose(prev,r,p=(0,0,0),pivot=(0,0,0)):
    for j in range(prev,len(s.p.vertices)):s.p.vertices[j]=V(p)+r@(s.p.vertices[j]-V(pivot))
def mark():return len(s.p.vertices)
def soft(k,p,w,d,hgt,r=I,skew=1):
    # Compressed sack with pinched ends and a sewn ridge along the waist.
    p=V(p);n=12
    rings=[]
    for j,(z,f) in enumerate([(-.5,.74),(-.25,.95),(.01,1),(.27,.95),(.5,.71)]):
        v=[]
        for a in range(n):
            x,y=cos(tau*a/n),sin(tau*a/n)
            v.append(p+r@V((copysign(abs(x)**.54,x)*w*f*.5+sin(j*2+skew)*1.45,copysign(abs(y)**.59,y)*d*f*.5,(z+.033*sin(a*2+skew))*hgt)))
        rings.append(v)
    loft(k,rings)
def lantern(x,y,z):
    cyl(F,(x,y,z+3),12,6);cyl(B,(x,y,z+7),9,4)
    turned(L,(x,y,z+8),[(0,6),(5,8),(16,7),(21,5)],n=12)
    turned(D,(x,y,z+28),[(0,11),(3,11),(5,6),(9,6)],n=12)
    for t in sides:rail(B,[(x,y+9*t,z+4),(x,y+12*t,z+11),(x,y+12*t,z+31),(x,y+6*t,z+33)],1)
    rail(F,[(x,y-10,z+30),(x,y-9,z+42),(x,y,z+47),(x,y+10,z+42),(x,y+10,z+30)],.7)
def woodcase(x,y,z,w,d,hgt,lid=True):
    box(N,(x,y,z+2),(w,d,4))
    for t in sides:
        box('plank',(x,y+t*(d/2-2),z+hgt/2),(w,4,hgt))
        box(N,(x+t*(w/2-2),y,z+hgt/2),(4,d,hgt))
        for j in sides:
            box(F,(x+j*(w/2-5),y+t*d/2,z+hgt/2),(6,3,hgt))
            bolts((x+j*(w/2-5),y+t*(d/2+1.6),z+5),(x+j*(w/2-5),y+t*(d/2+1.6),z+hgt-5),3,'Y',1.1)
        box(D,(x+t*w/2,y,z+hgt*.68),(4,24,7))
    if lid:box('plank',(x,y,z+hgt-2),(w,d,5))
def seat(x,y,z,rotated=0):
    n=mark()
    for a in sides:
        for t in sides:box(F,(a*19,t*20,23),(4,4,46))
        box(H,(-20,a*20,62),(5,4,81))
    box(N,(0,0,46),(47,48,7),3);box(N,(-20,0,86),(6,45,22),2)
    pose(n,rot('Z',rotated),(x,y,z))
def motor(x,y,z):
    box(G,(x,y,z+31),(77,48,59),5,bevel=2)
    for t in sides:
        box(F,(x+5,y+24*t,z+30),(49,5,32))
        for j in range(7):box(H,(x+5,y+27*t,z+17+j*4),(41,3,1.6),r=rot('X',t*17))
    cyl(D,(x+40,y,z+32),19,8,'X',16);cyl('grate',(x+45,y,z+32),16,4,'X',16)
    rim(H,(x+47,y,z+32),17,15,3,'X',16)
    for j in range(4):rod(F,V((x+49,y,z+32))+rot('X',45*j)@Z*16,V((x+49,y,z+32))-rot('X',45*j)@Z*16,1.2,6)
    box(R,(x-10,y,z+65),(47,41,14),5,bevel=2);cyl(B,(x-18,y,z+73),5,4)
    pipe(F,[(x-37,y,z+45),(x-52,y,z+45),(x-52,y,z+75),(x-57,y,z+80)],3.4)
    cyl(D,(x-52,y,z+59),6,22)
    for t in sides:
        rail(A,[(x-55,y+30*t,z+3),(x-55,y+30*t,z+80),(x+54,y+30*t,z+80),(x+54,y+30*t,z+3),(x-55,y+30*t,z+3)],2.7)
        box(F,(x+41*t,y,z+4),(12,61,8))
        rod(A,(x+52*t,y+31,z+80),(x+52*t,y-31,z+80),2.7)
    for t in sides:
        bolts((x+38,y+20*t,z+9),(x+38,y+20*t,z+53),3,'X',2.1)
        for u in sides:box(F,(x+50*t,y+30*u,z+4),(17,11,9),2)
    pipe(K,[(x+21,y-25,z+54),(x+22,y-36,z+36),(x+1,y-39,z+12),(x-30,y-34,z+12),(x-32,y-23,z+44)],2)
def industrial():
    start('Pallets','Four skewed timber skids. Forks enter along X.')
    for j in range(4):
        n=mark()
        for a in (-45,0,45):
            box(N,(0,a,2),(132,14,4))
            for u in (-55,0,55):box('timber',(u,a,8),(15,14,9))
        for a in range(8):
            box('plank',(-58+a*16.6,0,14),(14,106,4))
            if j==3:
                for t in sides:cyl(F,(-58+a*16.6,45*t,16),1,1,n=6)
        pose(n,rot('Z',[0,6,-3,2][j]),((j%2)*4,0,16*j))
    start('BrokenCrates','Split lid and a crate full of loose battens.')
    woodcase(-33,0,0,86,76,76,False);woodcase(44,12,0,60,59,47,False)
    for j in range(7):
        box('timber',(-57+9*j,-3,50+j*3),(7,11,83+j*4),r=rot('Y',9+j*1.9))
    for j in range(3):box(N,(33,-28+j*20,53+j*3),(87,15,6),r=rot('Y',27-j*2))
    start('Tarp','Tied and patched waterproof cover over two uneven loads.')
    woodcase(0,0,0,155,109,63)
    rings=[]
    for j in range(16):
        a=-92+j*12.3;z=98+18*sin(.034*a)+4*cos(1.7*j);q=4*sin(j*2.3)
        rings.append([(a,y,zz) for y,zz in [(-73+q,6+q),(-65+q,60),(-56+q,z-6),(-36,z),(34,z-4),(55,z-9),(66+q,60),(73+q,12+q),(68+q,12+q),(53,z-15),(32,z-10),(-35,z-6),(-51+q,z-12),(-68+q,6+q)]])
    loft(G,rings)
    for t in sides:
        x=t*56;z=98+18*sin(.034*x)
        pipe('timber',[(x,-77,6),(x,-68,65),(x,-56,z-3),(x,-36,z+3),(x,36,z),(x,58,z-7),(x,69,65),(x,78,6)],3)
    start('CableReel','A trailing end marks the payout side.')
    for t in sides:
        cyl(N,(0,t*41,71),71,9,'Y',24);rim(F,(0,t*46,71),68,65,3,'Y',22)
        cyl(D,(0,t*48,71),21,8,'Y',16);cyl(K,(0,t*53,71),10,4,'Y')
        for j in range(8):cyl(H,V((0,t*48,71))+rot('Y',45*j)@Z*33,3,7,'Y',6)
    cyl(N,(0,0,71),39,84,'Y',16)
    for j in range(11):cyl(K,(0,-35+j*7,71),55+sin(j)*2,6.9,'Y',18)
    pipe(K,[(48,23,69),(59,21,37),(79,17,8),(118,-9,3),(132,-38,3),(119,-60,3)],3)
    start('Drums','Two fallen oil barrels wedged against an upright drum.')
    for j,(x,y,z) in enumerate([(-40,0,47),(40,-44,31),(46,24,31)]):
        n=mark()
        cyl([E,G,'blue'][j],(0,0,0),29,92,n=16)
        for a in [-45,-18,18,45]:cyl(F,(0,0,a),31,3,n=16)
        for t in sides:cyl(G,(0,0,t*46),27,2,n=16)
        cyl(B,(17,0,48),5,4,n=8)
        pose(n,rot('Z',j*5)@rot('Y',90 if j else 0),(x,y,z))
    start('Furniture','Overturned desks, two chairs and a door jammed across a lane.')
    woodcase(0,0,0,92,156,71)
    for t in sides:
        n=mark();seat(0,0,0);pose(n,rot('Y',90*t),(0,t*52,95))
    box('plank',(52,0,64),(9,232,93),r=rot('X',10));box('rust',(60,0,81),(5,207,8),r=rot('X',-24))
    box(F,(57,82,91),(7,9,26));cyl(B,(66,82,91),7,15,'X')
    start('Generator','Caged petrol set with side vents, pull guard and exhaust.')
    motor(0,0,0)
    start('FilingCabinet','Case on its back, drawers pulled up and papers spilt.')
    box(S,(0,0,32),(151,58,64),3,bevel=2)
    for j in range(4):
        x=-55+j*37;z=[78,101,63,85][j]
        box(F,(x,0,58),(34,52,15));box(G,(x,0,z),(36,57,6),2)
        for t in sides:box(H,(x,t*24,(z+56)/2),(33,3,z-51))
        rail(B,[(x,-10,z+2),(x,-10,z+8),(x,10,z+8),(x,10,z+2)],1.4)
        box(Q,(x+11,0,z+3),(7,27,2))
    for j in range(12):box(W,(random.uniform(-88,88),random.uniform(-94,-41),.35),(28,19,.8),r=rot('Z',j*37))
def defences():
    for j in range(2):
        start('SandbagCorner' if j else 'SandbagWall','Repaired hessian revetment. Run along X.' if not j else 'L return towards UE +Y.')
        for k in range(5):
            for a in range(4):
                soft(cloth,(-89+58*a+(k%2)*5,57*j,k*20+11),63,44,24,rot('Z',3*sin(k+a)),a+k)
            if j:
                for a in range(2):soft(cloth,(87,-a*57+6,k*20+11),64,46,24,rot('Z',88+k),a+k)
        if j:hit('return',(87,-24,51),(47,123,103));hit('wall',(0,57,51),(242,43,103))
    start('Wire','4 m barbed entanglement, X axis. Keep pedestrians clear.')
    for t in sides:
        pier(188*t,0,9,10,118,F)
        beam(F,(t*188,0,112),(t*188,24,151),7,8)
    for z in (46,89,119):rod(F,(-190,0,z),(190,0,z),1.2,6)
    pts=[(-190+380*j/126,33*sin(j*pi/7),65-34*cos(j*pi/7)) for j in range(127)]
    pipe('rust',pts,1.4,5)
    for j in range(26):
        p=V(pts[j*5])
        for t in sides:rod(F,p-V((6,2,6*t)),p+V((6,2,6*t)),.92,5)
    hit('wire',(0,0,72),(396,68,145))
    start('Boards','Mount the rear face to a wall. The sill is Z zero, front +X.')
    for j in range(6):
        z=18+j*27;angle=[-7,9,-3,7,1,-9][j]
        box('timber' if j%2 else N,(7+j%2*4,0,z),(8,202-j*4,20),r=rot('X',angle))
        for t in sides:cyl(H,(12+j%2*4,t*72,z+72*t*tan(radians(angle))),1.9,5,'X',8)
    for t in sides:box(F,(2,t*73,83),(7,9,171))
    box('plank',(17,0,81),(7,23,227),r=rot('X',52))
    start('HangingCable','Top anchors at X ±180, Z 0. Drop beneath a lintel, keep off drive lanes.')
    for t in sides:box(F,(180*t,0,-7),(22,36,15))
    for k in range(5):
        pts=[(x,-12+6*k,-8-(61+19*k)*(1-(x/180)**2)) for x in range(-180,181,18)]
        pipe(K if k!=3 else E,pts,2.7 if k%2 else 2,6)
    pipe(K,[(-140,-7,-39),(-82,-6,-73),(-74,-10,-174),(-81,-11,-195)],3)
    cyl(B,(-81,-11,-197),5,10)
    start('CeilingFall','Acoustic panels still hanging from curled channel and wire. Origin at ceiling.')
    for t in sides:
        beam(F,(-131,t*53,0),(124,t*53,-61),6,7)
        rod(K,(98,t*53,0),(98,t*53,-56),1.7)
        for j in range(4):box(W,(-99+j*64,26*t,-11-j*15-(22 if j==3 and t>0 else 0)),(62,51,6),r=rot('Y',14 if j!=3 or t<0 else 58))
    for x in (-126,-67,0,63,120):box(H,(x,0,-31-x*.24),(5,115,7))
    pipe('rust',[(-131,0,0),(-60,-3,-39),(34,0,-43),(62,1,-106)],2.6)
    box(D,(61,1,-106),(49,14,9));box(J,(61,1,-111),(43,11,5))
    for j in range(3):
        start('Rubble'+'ABC'[j],['Brick and timber','Reinforced concrete','Torn duct panels and masonry'][j]+'. Ground scatter.')
        for a in range(38):
            x=random.uniform(-136,136);y=random.uniform(-85,85)
            w=random.uniform(19,71);z=random.uniform(11,33)+45*max(0,1-hypot(x/145,y/90))
            n=mark()
            box([['brick','rust','stone'],['slab','stone','wall'],['tin','panel','slab']][j][a%3],(0,0,0),(w,w*.63,z),w*.17,rot('Z',a*44)@rot('Y',a*17))
            low=min(v.z for v in s.p.vertices[n:]);pose(n,I,(x,y,-low-2))
        for a in range(5):beam([N,F,T][j],(-75,21*a-52,1),(96-6*a,28-a*13,48+11*a),[14,5,27][j],6)
    start('TornBanner','Top rail is the mount, lettering faces +X.')
    box(F,(0,0,-3),(6,349,7))
    for a in range(22):
        y=-157+a*15
        poly=[(y-8,-2),(y+8,-2),(y+8,-102+18*sin(a*3.6)),(y-7,-106+31*sin(a*2))]
        loft('coral',[[(t+sin(a)*2,u,v) for u,v in poly] for t in (-1,1)])
    sign(4,(5,0,-36),285,59,depth=7)
    for t in sides:cyl(B,(0,t*165,-3),7,12,'Y')
    for j in range(4):
        start('Warning'+'ABCD'[j],words['CX'][j]+'. Hand-painted face +X.')
        pier(0,0,11,14,172+j*5,'timber')
        for z in (113,164):box(N,(7,0,z),(7,155,9))
        sign(j,(13,0,139),159,69,depth=8)
        for t in sides:
            for u in sides:cyl(H,(17,t*69,139+u*25),2.3,4,'X',8)
        box(F,(0,0,12),(17,19,25))
        for t in sides:beam('rust',(0,0,56),(-41,t*28,0),6,7)
        for t in sides:
            beam(F,(-3,0,79),(6,t*64,113),5,6)
            for z in (113,164):
                cyl(F,(-5,t*52,z),7,19,'X',8)
                box(F,(2,t*52,z),(7,21,13))
        hit('board',(11,0,139),(18,159,70))

def wheel(x,y,z,r,width,k=F,stud=True):
    n=16 if not s.lod else 12
    turned(K,(x,y,z),[(-width/2,r*.81),(-width*.34,r),(width*.34,r),(width/2,r*.81)],'Y',n)
    t=1 if y>=0 else -1
    cyl(k,(x,y+t*width/2,z),r*.64,9,'Y',n)
    cyl(D,(x,y+t*(width/2+5),z),r*.31,7,'Y',10)
    if stud and not s.lod:
        for j in range(6):cyl(H,V((x,y+t*(width/2+6),z))+rot('Y',j*60)@Z*r*.47,r*.066,4,'Y',6)
def kettle(x,y,z):
    cyl(F,(x,y,z+11),17,22,n=16);cyl(H,(x,y,z+23),18,3,n=16);cyl(K,(x,y,z+26),5,5)
    for t in sides:box(D,(x,y+t*19,z+18),(15,9,4))
def camp():
    start('ClosedBags','Three closed, strapped recovery bags. Keep horizontal.')
    for j in range(3):
        y=74*(j-1);x=j*9-8
        soft('shade',(x,y,19),201,71,38,rot('Z',j-1),j)
        pipe(K,[(x+a,y,39 if abs(a)<68 else 28) for a in (-90,-67,0,67,90)],2,6)
        for a in (-59,56):
            rail(K,[(x+a,y-30,5),(x+a,y-34,26),(x+a,y-24,39),(x+a,y+24,39),(x+a,y+34,26),(x+a,y+30,6)],3)
            box(F,(x+a,y+9,40),(9,12,3))
        box(W,(x+63,y-11,39),(14,12,2))
    start('FieldKitchen','Fold-out stove, welded stock pot and mismatched pans.')
    box(G,(0,0,58),(136,84,69),5,bevel=2)
    for t in sides:
        for a in sides:box(F,(t*58,a*34,17),(8,9,34))
        box(F,(70,t*20,58),(6,36,48))
        for j in range(5):box(D,(74,t*20,39+j*5),(4,26,3))
        box(B,(76,t*20,73),(7,19,4));kettle(27,21*t,94)
        box('plank',(0,t*67,91),(133,51,6))
        for a in sides:beam(F,(a*48,t*39,40),(a*48,t*85,89),5,5)
    box(D,(0,0,93),(139,86,6));cyl(F,(-43,0,156),12,131);cyl(D,(-43,0,198),14,11)
    turned(F,(-43,0,221),[(0,20),(9,5)])
    start('Cot','A field cot, rolled blanket, patched pillow and lantern.')
    for t in sides:
        rod(F,(-103,t*39,44),(103,t*39,44),3)
        for a in sides:rod(F,(a*74,t*36,2),(a*74,-t*38,44),3)
    box(cloth,(0,0,43),(200,77,7),3)
    soft(G,(-67,0,54),50,69,18);cyl('timber',(75,0,60),14,72,'Y')
    for t in sides:cyl(K,(75,24*t,60),15,5,'Y')
    lantern(15,-62,0)
    start('Radio','Valve field set on a packing case. Controls face +X.')
    woodcase(0,0,0,66,93,74)
    box(G,(0,0,94),(38,64,40),4,bevel=2)
    box(F,(20,0,94),(4,57,33),2);box('grate',(23,13,94),(4,25,28));box(W,(23,-13,101),(5,21,9))
    for j in range(2):cyl(K,(25,-8-j*12,86),4,7,'X')
    for j in range(11):box(D,(26,-22+j*1.8,103),(1,.58,4 if j%5==0 else 2))
    box(R,(26,-16,101),(1.4,1,8),r=rot('X',-20))
    for t in sides:
        bolts((22,26*t,80),(22,26*t,108),3,'X',1.25)
        box(B,(34,t*31,69),(4,9,18));box(D,(37,t*31,72),(3,6,5))
    rail(B,[(0,-15,113),(0,-15,124),(0,15,124),(0,15,113)],2)
    rod(H,(-12,25,113),(-36,33,201),1.3)
    pipe(K,[(0,-32,93),(13,-44,75),(37,-48,67),(39,-29,61),(32,-18,47),(33,-18,28)],2)
    box(D,(36,-18,30),(10,14,22),3)
    start('Floodlight','Service tripod. Aim along +X.')
    for j in range(3):
        p=rot('Z',120*j)@X*59
        rod(F,p,(0,0,114),3.7);rod(H,p*.64+Z*41,(0,0,53),2)
        box(D,p,(16,15,4))
    cyl(A,(0,0,115),4,134)
    box(S,(0,0,192),(28,81,51),5,bevel=2);box(L,(15,0,192),(7,72,43))
    for y in range(-36,37,9):rod(F,(19,y,169),(19,y,215),1.3)
    for z in (170,193,214):rod(F,(19,-39,z),(19,39,z),1.3)
    rail(A,[(0,-38,196),(0,-46,195),(0,-46,159),(0,46,159),(0,46,193),(0,38,193)],3)
    pipe(K,[(-10,0,174),(-28,0,136),(-9,-7,107),(-36,-24,3),(-85,-56,3)],2)
    start('CartDown','Bent wire basket resting on one side.')
    n=mark()
    for t in sides:
        rod(H,(-51,t*28,17),(53,t*28,17),2.2)
        rod(H,(-42,t*28,17),(-54,t*28,108),2.3)
        for j in range(7):rod(H,(-46,t*29,43+7*j),(53,t*29,43+7*j),1.1,6)
        for j in range(11):rod(H,(-45+j*9,t*29,43),(-45+j*9,t*29,86),1.1,6)
        for x in (-43,42):cyl(K,(x,t*28,8),8,6,'Y');box(F,(x,t*28,13),(6,7,12))
    box('grate',(3,0,44),(101,58,3))
    for z in range(44,88,7):rod(H,(52,-29,z),(52,29,z),1.2,6)
    rod(R,(-54,-31,108),(-54,31,108),3)
    pose(n,rot('X',92),(0,65,34))
    start('Hatchback','Burnt-out shell. Blown glass, charred seats and missing bonnet.')
    box('shade',(0,0,43),(374,151,36),19,bevel=4)
    for t in sides:
        for x in (-116,116):wheel(x,75*t,32,32,22,'rust',False)
        panel('rust',[(-185,54),(-188,92),(-136,101),(74,91),(177,76),(185,54)],t*75,8)
        box('shade',(-11,t*79,74),(133,5,43),4)
        for x,xx in [(-172,-111),(-53,-49),(72,23)]:beam('rust',(x,t*74,91),(xx,t*64,143),9,9)
        box(F,(t*181,0,61),(12,146,19));box(D,(t*171,0,72),(16,129,15))
        box(E,(-184,t*52,84),(11,26,12))
        box(K,(-18,t*35,72),(56,51,22),6);box('shade',(-47,t*35,103),(19,48,65),4,rot('Y',-12))
        box('rust',(141,t*35,71),(47,64,30),5)
        for z in range(82,108,6):rod(F,(104,t*16,z),(145,t*16,z),3,6)
        cyl(K,(186,t*55,75),12,8,'X')
    box('rust',(-45,0,144),(152,134,11),12,rot('Y',2))
    box(K,(58,0,87),(39,147,24),6)
    rod(F,(51,-39,89),(19,-39,106),3)
    rim(K,(20,-39,106),20,17,5,'X',16)
    for j in range(3):rod(H,(20,-39,106),V((20,-39,106))+rot('X',120*j)@Y*18,1.6)
    box(K,(-123,0,82),(65,141,46),6)
def dress():
    industrial();defences();camp()
def airfield():airport()
def depot():magazine()
def dam():hydro()
def homes():houses()

# Common arches and vehicle details.
def stepY(x,y,z,run,rise,w,n):
    p=mark();stair(0,0,z,run,rise,w,n);pose(p,rot('Z',90),(x,y,0))
    s.p.boxes[-1].update(center=xyz((x,y,z+rise*.5-7)),yaw=-90)
def hoop(k,p,ax,r,hgt,count=20):
    rim(k,p,r,r-6,hgt,ax,count)
def panelY(k,pts,x,d):
    loft(k,[[(x+t*d/2,y,z) for y,z in pts] for t in sides])
def head(k,x,y,z,w=34):
    cyl(F,(x,y,z),w*.6,19,'X',12);cyl(k,(x+11,y,z),w*.48,7,'X',12)
    rim(H,(x+14,y,z),w*.55,w*.47,6,'X',12)
def skylane(g):
    # Same ring section along every cabin cut. Cargo belly and dorsal spine block the ends of window bands.
    def ring(x,r,t,z=232):return [(x,r*cos(a),z+r*sin(a)) for a in [tau*j/40 for j in range(40)]]
    for j,key in enumerate(['Tail','Cabin','Nose']):
        start('Airliner'+key,['Fin, auxiliary intake and aft boarding steps.','Two swept wings and underslung engines. Walk along X.','Flight deck and forward boarding steps.'][j],60000)
        a,bv=[(-201,600),(-600,600),(-600,202)][j]
        l=bv-a;c=(a+bv)/2
        # Watertight crown, belly and interior aisle, with narrow panels at the doors.
        for k in range(24):
            theta=tau*(k+.5)/24
            z=250+188*sin(theta);y=188*cos(theta)
            if j!=1 and abs(y)>96 and 98<=z<=401:continue
            box(Q if z>208 else U if z>159 else 'slate',(c,y,z),(l,53,13),r=rot('X',degrees(theta)-90))
        box('deck',(c,0,134),(l,324,14))
        box(W,(c,0,374),(l,304,11))
        hit('cabin floor',(c,0,70),(l,322,142))
        hit('crown',(c,0,403),(l,327,72))
        for t in sides:
            intervals=[(a,bv)] if j==1 else [(a,-76),(76,bv)]
            for low,high in intervals:
                hlen=high-low;xc=(low+high)/2
                if j!=1:
                    for k in range(-4,4):
                        th=(k+.5)*pi/12
                        box(Q if k>=-1 else U,(xc,188*t*cos(th),250+188*sin(th)),(hlen,53,14),r=rot('X',t*degrees(th)-90))
                hit('cabin side',(xc,162*t,250),(hlen,65,230))
                box('coral',(xc,195*t,212),(hlen,5,17))
                box(U,(xc,194*t,193),(hlen,7,18))
                for q in range(int(hlen/86)):
                    x=low+44+q*86
                    box(F,(x,192*t,270),(43,12,58),9)
                    box(J,(x,198*t,270),(36,7,49),7)
                    if s.lod<2:
                        box(W,(x,t*173,273),(49,19,61),7);box(J,(x,t*162,273),(38,7,48),7)
                    if abs(x)>123 or j==1:
                        for yy in (75,121):
                            box(G,(x,yy*t,185),(49,43,14),6)
                            box('blue',(x-22,yy*t,218),(13,44,86),5,rot('Y',-6))
                            if not s.lod:box(Q,(x-23,yy*t,252),(15,36,18),4)
                        box(F,(x,98*t,162),(21,74,43))
                        hit('seats',(x,98*t,201),(63,90,120))
                box(W,(xc,t*116,337),(hlen,66,49),7)
                if s.lod<2:
                    for q in range(int(hlen/98)):box(B,(low+48+98*q,t*82,336),(24,3,4))
                box(L,(xc,t*54,366),(hlen,9,7))
            if j!=1:
                box(U,(0,t*142,114),(164,36,39))
                box(F,(0,t*171,136),(169,79,10))
                for x in [-78,78]:box(U,(x,167*t,249),(9,29,229))
                box(Q,(0,t*146,371),(164,86,54))
                box(Q,(0,t*117,393),(165,61,19))
            if j==1:
                sign(1,(0,t*175,335),643,65,'Y',34)
                loft('slate',[[(-235,113*t,175),(274,113*t,175),(256,113*t,214),(-244,113*t,219)],
                      [(-514,1338*t,272),(-364,1338*t,272),(-358,1338*t,288),(-517,1338*t,288)]])
                hit('wing',(-118,729*t,224),(502,1204,133),0,(-t)*16)
                box(F,(48,542*t,186),(222,34,115))
                turned(Q,(139,542*t,119),[(-237,51),(-134,81),(94,88),(133,78)],'X',24)
                cyl(D,(277,542*t,119),67,12,'X',24)
                rim(H,(277,542*t,119),78,67,23,'X',24)
                if s.lod<2:
                    for k in range(17):
                        u=rot('X',360*k/17);beam(S,V((286,t*542,119))+u@Y*11,V((286,t*542,119))+u@V((0,60,14)),6,5)
                cyl(H,(289,542*t,119),16,23,'X')
                hit('nacelle',(98,t*542,135),(409,176,208))
                for x in [-55,46]:wheel(x,t*245,53,53,47)
                cyl(F,(0,t*245,120),14,140)
                hit('landing gear',(0,t*245,91),(212,80,182))
        if j!=1:
            u=-1 if j==0 else 1
            stepY(0,-330,0,260,141,141,8)
            solid('grate',(0,-193,136),(145,83,10),'step')
            for x in (-61,61):box(F,(x,-190,68),(9,9,137))
            # Close the far side with a visible inset plug door.
            solid(Q,(0,173,250),(153,26,224),'plug')
            box(J,(0,189,275),(41,8,55),9)
            box(F,(0,189,223),(45,9,9))
            route('boarding',(0,-78,244),(104,248,198))
            x=-200 if j==0 else 200
            solid('panel',(x,0,251),(16,322,256),'bulkhead')
            turned(Q,(x,0,249),[(n*u,r) for n,r in [(0,195),(105,191),(246,164),(356,112),(400,43)]],'X',32)
            hit('end fairing',(x+u*199,0,242),(401,315,299))
            if j==0:
                panel(U,[(-575,281),(-630,753),(-500,753),(-229,343)],0,38)
                panel('coral',[(-628,718),(-630,755),(-496,755),(-521,718)],0,43)
                hit('fin',(-489,0,553),(269,44,410))
                for t in sides:
                    beam(Q,(-346,113*t,342),(-521,514*t,397),135,19)
                    hit('stabilizer',(-435,310*t,370),(302,424,65))
                    sign(7,(-516,t*21,551),128,51,'Y')
            else:
                for t in sides:
                    box(F,(477,t*66,327),(65,124,83),11,rot('Z',t*20)@rot('Y',-35))
                    box(J,(487,t*66,333),(65,118,68),10,rot('Z',t*20)@rot('Y',-35))
                    box(J,(393,144*t,332),(105,21,57),8)
                    wheel(265,t*21,35,35,22)
                cyl(F,(265,0,80),8,115)
                hit('nose gear',(265,0,62),(89,77,124))
        route('aisle',([(a+24+bv)/2,0,(a+bv-24)/2][j],0,249),(l-(24 if j!=1 else 0),92,210))
def airport():
    skylane(1);airbuild();airprops()

def airbuild():
    start('Hangar','Barrel vault, through doors, side workshops and light wells. Run X.',60000)
    floorplate(2860,3680)
    for t in sides:
        pier(0,t*1815,2860,50,956,T,label='side')
        for j in range(8):
            x=-1251.25+j*357.5
            for u in sides:sash((x,t*(1815+25*u),708),304,245,'Y',5,3)
            pier(x,t*1742,34,35,965,E)
            beam(F,(x,t*1742,586),(x,t*1455,1106),18,24)
            if t>0:truss((x,-1761,925),(x,1761,925),116,24,13,E)
            box(A,(x,t*503,1),(321,9,2))
            if j%2==1:downlight(x,t*1049,939)
        for u in sides:
            pier(u*1403,t*1612,54,456,897,T,label='return')
            box(G,(u*1440,t*1612,446),(35,451,894))
            box(VY,(u*1463,t*1396,278),(15,24,555))
            for y in range(1431,1821,73):box(F,(u*1461,t*y,449),(16,13,872))
            box(F,(u*1466,t*1616,80),(17,440,19))
        for j in range(10):
            def arc(j):return V((0,t*1842*sin(j*pi/28)/sin(10*pi/28),947+579*(cos(j*pi/28)-cos(10*pi/28))))
            a,v=arc(j),arc(j+1);d=v-a
            box(T,(a+v)*.5,(2860,d.length+9,34),r=rot('X',degrees(atan(d.z/d.y))))
            for x in (-1404,1404):
                panelY(T,[(a.y,877),(v.y,877),(v.y,v.z),(a.y,a.z)],x,54)
                beam(F,a+X*x,v+X*x,14,19)
            if s.lod<2:
                for x in range(-1250,1251,357):beam(F,a+X*x-Z*27,v+X*x-Z*27,17,29)
        hit('head',(t*1404,0,1074),(66,3640,403))
        box(E,(t*1430,0,890),(91,3677,42))
        sign(2,(t*1434,0,1057),478,103,depth=12)
        for x in (-876,181,853):bench(x,t*1641)
        lockers(-392,t*1642,0,6)
    hit('vault',(0,0,1093),(2860,3680,362))
    route('truck',(0,0,331),(3050,968,650))
    start('Terminal','12 m folded-roof bay with baggage queue, departure seats and service desk.',25000)
    floorplate(1200,2048,'tile')
    for t in sides:
        pier(0,t*997,1200,53,156,'stone',label='spandrel')
        sash((0,t*996,457),1200,614,'Y',12,5)
        hit('facade',(0,t*996,453),(1200,22,617))
        for x in (-563,563):
            pier(x,t*741,65,65,769,U)
            for z in (65,681):box(Q,(x,t*741,z),(79,79,67))
            beam(U,(x,t*741,561),(x,t*940,823),21,22)
        for y in (-758,758):beam(F,(0,y,963),(t*600,y,733),26,36)
        box(U,(t*300,0,857),(655,2134,26),r=rot('Y',t*21))
        for j in range(6):
            x=t*(46+99*j)
            box(F,(x,0,821-38*(j-1)),(13,2100,39),r=rot('Y',21*t))
        for j in range(6):
            x=-421+j*89
            box(F,(x,t*845,28),(9,48,56))
            box(G,(x,t*845,54),(79,65,16),6)
            box('blue',(x,t*878,93),(79,17,88),5,rot('X',-t*9))
            if not s.lod:rail(H,[(x-39,t*824,51),(x-39,t*825,76),(x-39,t*874,76)],3)
        hit('bench',(-198,t*851,70),(530,103,140))
        solid(U,(311,t*726,52),(268,98,104),'counter',8)
        box(Q,(311,t*726,108),(281,111,11))
        box(D,(311,t*715,136),(56,19,49))
        panelY(Q,[(-1012,722),(1012,722),(1012,759),(-1012,759)],t*584,32)
        panel(Q,[(-600,744),(600,744),(0,980)],996*t,32)
        sign(0,(0,t*1017,845),512,93,'Y',15)
        for y in (-406,406):downlight(260*t,y,858)
    hit('roof',(0,0,849),(1200,2134,271))
    route('truck',(0,0,305),(1200,796,602))
    start('JetBridge','Freestanding elevated connector. Foot deck +340, both ends open.',25000)
    solid('deck',(0,0,321),(1420,320,38),'deck')
    solid(G,(0,0,624),(1420,335,36),'roof')
    for t in sides:
        pier(353*t,0,108,222,307,F)
        solid(T,(0,151*t,470),(1420,19,286),'bellows')
        for x in range(-687,706,34):box(F,(x,t*163,475),(8,10,281))
        sash((0,t*168,494),773,119,'Y',8,1)
        guard((-703,t*133,340),(703,t*133,340))
        for j in (-1,1):box(K,(t*695,j*149,470),(27,32,282))
    route('foot',(0,0,467),(1420,209,246))
    start('ControlTower','Landmark. Flared control lantern, exterior balcony and striped VHF mast.',25000)
    pier(0,0,910,910,144)
    turned('stone',(0,0,140),[(0,417),(195,326),(2827,239),(3028,509)],n=12)
    hit('shaft',(0,0,1614),(682,682,3032))
    cyl(F,(0,0,3182),613,70,n=16)
    turned(J,(0,0,3210),[(0,445),(305,541)],n=12)
    for j in range(12):
        p=rot('Z',j*30)@X;q=rot('Z',(j+1)*30)@X
        beam(Q,p*444+Z*3211,p*545+Z*3511,23,21)
        guard(p*592+Z*3207,q*592+Z*3207)
        if j%3==0:
            for z in range(519,2920,209):box(J,p*(329-(z-335)*.031)+Z*z,(14,78,116),r=rot('Z',j*30))
    cyl(Q,(0,0,3530),602,67,n=12);cyl(D,(0,0,3590),364,74,n=12)
    hit('cab',(0,0,3381),(1212,1212,501))
    for j in range(8):cyl(R if j%2 else Q,(0,0,3671+j*108),16,111)
    for j in range(4):
        x=-253+152*j;rod(H,(x,0,3570),(x,0,3840+54*j),6)
        for k in range(4):box(F,(x,0,3750+54*j+k*27),(9,135,8))
    cyl(L,(0,0,4488),16,34);hit('antenna',(0,0,4040),(61,61,940))
def airprops():
    start('PropPlane','Short field high wing. Radial nose, fixed gear and stopped two-blade prop.',25000)
    turned(Q,(0,0,155),[(-475,19),(-302,43),(-80,71),(151,68),(237,51)],'X',16)
    box(J,(25,0,225),(171,136,81),19,rot('Y',8))
    for t in sides:
        box(U,(-109,62*t,165),(296,12,17))
        beam(F,(-29,55*t,157),(-29,65*t,271),8,8)
        box(Q,(-12,258*t,276),(196,519,17),31)
        beam(F,(0,t*47,127),(-23,t*336,269),9,9)
        box('coral',(-16,t*480,276),(199,38,19))
        wheel(119,90*t,34,34,15)
        beam(F,(119,90*t,34),(79,37*t,134),13,13)
        box(U,(-408,95*t,160),(106,203,11),31)
    cyl(F,(233,0,155),55,61,'X',18);cyl(U,(274,0,155),18,37,'X')
    for j in sides:
        beam(F,(279,0,155),(279,j*77,155+j*101),19,11)
        beam(A,(279,76*j,155+j*100),(279,84*j,155+j*111),20,12)
    panel('coral',[(-477,148),(-487,289),(-425,286),(-355,150)],0,13)
    wheel(-304,0,22,22,11);rod(F,(-304,0,21),(-291,0,140),8)
    hit('body',(-91,0,149),(745,155,183));hit('wing',(-12,0,276),(196,1040,23));hit('gear',(112,0,61),(72,218,122));hit('tail',(-408,0,171),(151,399,38))
    for fuel in [True,False]:
        start('FuelTruck' if fuel else 'BaggageTrain','Fuel bowser. Cab faces +X.' if fuel else 'Tug with two linked baggage carts, align X.',25000)
        x=235 if fuel else 381
        solid(G if fuel else R,(x,0,113),(215,212,130),'cab',17,3)
        box(Q,(x-18,0,207),(173,202,114),9)
        sash((x+70,0,216),184,69,'X',2,1)
        box(F,(x+110,0,100),(16,109,65))
        for t in sides:
            sash((x-27,t*102,213),127,72,'Y',2,1)
            head(L,x+114,t*79,101)
            wheel(x,105*t,45,45,27)
        if fuel:
            solid(F,(-118,0,93),(541,205,49),'frame')
            turned(Q,(-132,0,209),[(-254,57),(-221,100),(218,100),(251,57)],'X',24)
            for u in [-316,-185,-47,77]:hoop(F,(u,0,209),'X',104,14,24)
            for t in sides:
                for xx in (-296,-179):wheel(xx,t*99,45,45,29)
                box('coral',(-117,t*98,205),(434,9,23))
                pipe(F,[(-346,79*t,152),(-366,102*t,114),(-143,114*t,114),(-123,101*t,153)],7)
            ladder(-378,0,47,290,'X')
            cyl(D,(-132,0,311),51,18)
            hit('tank',(-132,0,210),(511,205,208));hit('wheels',(-232,0,44),(218,225,88))
        else:
            box(F,(173,0,66),(259,31,14))
            for t in sides:wheel(296,t*87,35,35,24)
            for x in (-301,21):
                solid(U,(x,0,62),(266,173,29),'cart')
                box(F,(x-149,0,66),(116,19,15))
                for t in sides:
                    for u in sides:
                        wheel(x+84*u,78*t,27,27,18,F,False)
                        box(F,(x+126*u,84*t,144),(8,8,153))
                    guard((x-124,t*83,76),(x+124,t*83,76),59)
                box('tin',(x,0,223),(272,181,11))
                hit('baggage',(x,0,113),(269,181,225))
                for j in range(4):box([N,K,R,G][j],(x-88+j*59,0,115),(51,124,83),9,r=rot('Y',j*2),bevel=4)
        hit('front axle',(x,0,48),(121,235,96))
    start('Carousel','Stainless baggage loop with slatted black return. Place clear of the truck lane.',25000)
    for j in range(3):box([F,K,H][j],(0,0,[30,66,91][j]),(681-j*63,232-j*55,[60,23,39][j]),58)
    for t in sides:
        for x in range(-249,250,13):box(D,(x,t*83,80),(11,72,16),r=rot('X',-t*27))
        for j in range(18):
            a=rot('Z',j*10-85 if t>0 else j*10+95);box(K,V((t*245,0,80))+a@X*78,(68,12,14),r=a@rot('Y',27))
    box(N,(108,78,123),(87,56,44),7,rot('Z',17),bevel=2)
    start('EdgeLights','10 m runway light run.')
    for x in [-410,0,410]:
        pier(x,0,55,55,9,F)
        cyl(A,(x,0,28),7,42);cyl(L,(x,0,52),12,21);cyl(D,(x,0,64),15,6)
        hit('light',(x,0,35),(31,31,70))
    start('RunwaySign','Runway direction block. Front +X.')
    for t in sides:pier(0,116*t,21,22,76,F)
    solid(A,(0,0,83),(47,303,96),'board',6)
    sign(4,(25,0,83),288,82)
    for t in sides:
        for u in sides:bolts((t*24,u*144,45),(t*24,u*144,121),4,'X',2)
    start('Radar','Parabolic slat array on a triangulated frame.',25000)
    for t in sides:
        for u in sides:
            pier(t*207,u*207,72,72,70)
            beam(F,(207*t,207*u,66),(101*t,101*u,974),29,27)
        for j in range(4):
            z=69+j*217;w=205-25*j
            for u in sides:
                beam(E,(t*w,u*w,z),(-t*(w-25),u*(w-25),z+217),12,12)
                beam(E,(t*w,u*w,z),(t*(w-25),-u*(w-25),z+217),12,12)
    cyl(D,(0,0,980),209,71,n=16);cyl(Q,(0,0,1096),80,219)
    for y in range(-570,571,30):
        x=y*y*.00057
        box(F,(x,y,1352),(13,17,371))
        if not y%90:beam(H,(0,0,1132),(x,y,1362),11,9)
    for z in (1173,1351,1531):pipe(H,[(y*y*.00057,y,z) for y in range(-570,571,30)],11)
    hit('frame',(0,0,520),(444,444,1042));hit('array',(87,0,1289),(291,1158,521))

# Depot, Issues and Returns
def magazine():
    for entry in (False,True):
        d=300 if entry else 1000
        start('BlastEntrance' if entry else 'Tunnel10','Open sliding leaves. Front +X.' if entry else '10 m pitch, armoured utility tunnel.',25000)
        floorplate(d,1540 if entry else 840)
        for t in sides:
            pier(0,t*(515 if entry else 340),d,510 if entry else 160,544,C,label='abutment')
            box(A,(0,t*259,85),(d,5,31))
            for j in range(2 if entry else 5):
                x=-d/2+24+j*(d-48)/(1 if entry else 4)
                box(F,(x,t*249,253),(18,23,503))
                beam(F,(x,t*250,376),(x,t*142,465),23,23)
                if t<0:box(F,(x,0,457),(21,499,17))
            for z in (284,305):rod(G,(-d/2,t*237,z),(d/2,t*237,z),5)
            if entry:
                solid(G,(177,t*487,216),(54,433,431),'blast leaf',8)
                for j in range(2):beam(A,(206,t*(308+98*j),16),(206,t*(461+98*j),413),37,11)
                for y in [286,678]:
                    box(F,(206,t*y,215),(12,18,427))
                    bolts((214,t*y,18),(214,t*y,407),16,'X',4)
                for z in (34,359):
                    box(S,(213,610*t,z),(23,183,46));cyl(H,(228,618*t,z),13,16,'X')
                head(L,158,t*633,501)
        solid(C,(0,0,511),(d,1540 if entry else 840,109),'cap')
        if entry:
            box(F,(169,0,444),(45,1481,16))
            sign(0,(156,0,514),792,81,depth=15)
            panelY(cloth,[(-770,565),(-530,714),(452,706),(770,565)],0,d)
            hit('cover',(0,0,622),(d,1220,117))
        else:
            for x in (-250,250):
                box(D,(x,0,444),(152,41,27));box(L,(x,0,428),(132,26,7))
        route('truck',(0,0,197),(d+204,377,388))
    start('Bunker','Through magazine with earth bund. Pair rack rows along the outer walls.',60000)
    floorplate(2430,2290)
    for t in sides:
        pier(0,t*1101,2430,89,1420,C,label='revetment')
        panelY(cloth,[(1091*t,-320),(1663*t,-320),(1663*t,7),(1393*t,1091),(1091*t,1507)],0,2412)
        hit('earth bank',(0,t*1320,445),(2412,468,1529))
        for u in sides:
            pier(1181*u,t*702,68,813,1420,C,label='return')
            box(VY,(1215*u,t*309,192),(16,27,385))
            box('stone',(1219*u,t*990,687),(21,201,1374))
        solid(C,(1181*t,0,960),(68,619,940),'head')
        sign(2,(1218*t,0,611),532,89,depth=9)
        for j in range(7):
            x=-1128+j*376
            pier(x,t*1024,42,74,1432,F)
            beam(E,(x,t*1032,1163),(x,736*t,1384),29,31)
            if t==1:
                truss((x,-1034,1300),(x,1034,1300),105,14,21)
                for y in (-519,0,519):downlight(x,y,1303)
            box(A,(x,t*304,1),(348,11,2))
        pipe(G,[(-1141,972*t,1117),(-1004,972*t,1223),(1103,972*t,1223),(1151,972*t,1062)],16)
    solid(C,(0,0,1446),(2430,2310,67),'roof')
    panelY(cloth,[(-1145,1467),(-911,1662),(914,1661),(1147,1467)],0,2428)
    hit('topsoil',(0,0,1561),(2428,2188,190))
    for t in sides:
        for j in range(7):
            x=-1075+j*356
            box('stone',(x,t*1061,1437),(34,84,81))
            box('stone',(t*1216,x,1348),(36,109,94))
            if not s.lod and j==0:
                for u in sides:bolts((t*1216,706*u,111),(t*1216,706*u,1327),14,'X',5)
        box(F,(t*1218,0,1189),(21,2239,17))
        for y in (-903,-477,477,903):
            rod(F,(t*1219,y,13),(t*1219,y,1261),12)
            box(F,(t*1218,y,1261),(38,68,91))
    for x in (-756,757):
        cyl(F,(x,0,1698),88,108);cyl(K,(x,0,1752),111,16)
        for z in [1680,1703,1726]:rim(H,(x,0,z),97,86,8)
    route('truck',(0,0,224),(2554,500,442))
    start('Rack','6 m pitch. Empty scalloped cradles, keeper bars and access ladder.',25000)
    for t in sides:
        for u in sides:pier(279*t,88*u,19,23,1115,E)
        for j in range(5):
            beam(F,(t*279,-88,206*j+38),(t*279,88,206*j+244),11,11)
            beam(F,(t*279,88,206*j+38),(t*279,-88,206*j+244),11,11)
    for z in range(54,1107,205):
        solid('grate',(0,0,z),(571,186,13),'shelf')
        for t in sides:
            box(A,(0,94*t,z),(591,13,29))
            bolts((-277,t*102,z),(277,t*102,z),8,'Y',3)
            for x in (-177,0,177):
                panel(S,[(x-79,z+5),(x+79,z+5),(x+79,z+76),(x+57,z+76),(x+43,z+46),(x+21,z+29),(x-21,z+29),(x-43,z+46),(x-57,z+76),(x-79,z+76)],t*59,14)
        if z==259:sign(7,(0,-105,z),106,26,'Y',9)
    ladder(239,-105,0,1112)
    hit('frame',(0,0,552),(586,211,1119))
    start('LoadingGantry','Overhead travelling hoist with two yellow A-frames and a chain block.',25000)
    for t in sides:
        pier(0,515*t,455,87,31)
        for u in sides:
            beam(A,(183*u,515*t,22),(61*u,515*t,884),33,36)
            if t>0:truss((63*u,-633,841),(63*u,633,841),145,11,17,A)
        for j in range(4):beam(F,(-173+27*j,515*t,81+183*j),(146-27*j,515*t,264+183*j),12,12)
        hit('support',(0,515*t,457),(410,78,859))
    solid(F,(0,0,849),(167,1274,26),'bridge')
    box(E,(0,0,795),(133,201,93))
    for t in sides:rod(F,(48*t,0,754),(48*t,0,564),5)
    cyl(A,(0,0,579),55,43,'Y');rim(F,(0,0,498),33,19,17,'Y')
    hit('hoist',(0,0,663),(153,215,405))
    route('truck',(0,0,211),(551,790,409))
    depyard()
def depyard():
    start('GuardTower','Lookout with caged corner lamps and ladder.',25000)
    pier(0,0,438,416,1185,C)
    solid(F,(0,0,1187),(661,654,46),'balcony')
    solid(G,(0,0,1289),(503,478,161),'lantern base')
    solid(C,(0,0,1577),(625,616,45),'roof')
    for t in sides:
        sash((0,t*243,1463),524,201,'Y',6,2)
        sash((t*258,0,1463),499,201,'X',5,2)
        guard((-318,t*318,1207),(318,t*318,1207))
        guard((318*t,-318,1207),(318*t,318,1207))
        rod(F,(169*t,0,1590),(169*t,0,1843),7)
        box(F,(169*t,0,1809),(78,92,75));head(L,169*t+41,0,1809,62)
        for z in range(232,1154,243):sash((0,t*209,z),233,72,'Y',4,1)
    hit('cab',(0,0,1462),(517,496,205))
    ladder(-228,0,0,1201,'X')
    start('Gatehouse','Barrier raised. Approach along X, lane offset to UE +Y.',25000)
    pier(0,297,430,338,133,C)
    solid(U,(0,297,331),(470,386,39),'eaves')
    for t in sides:
        sash((t*211,297,223),330,184,'X',4,2)
        sash((0,297+164*t,223),423,182)
    hit('booth',(0,297,225),(431,340,190))
    pier(0,29,91,64,154,A)
    cyl(F,(0,26,129),33,93,'X')
    beam(Q,(47,26,96),(47,-38,657),19,22)
    for z in range(174,650,78):box(R,(47,26-(z-96)*.114,z),(24,21,32),r=rot('X',6.5))
    sign(4,(56,20,106),88,56,depth=15)
    hit('arm',(47,-8,373),(22,91,571))
    route('truck',(0,-309,208),(599,442,404))
    for corner in (False,True):
        start('FenceCorner' if corner else 'Fence10','5 m legs towards −X and UE +Y.' if corner else 'Straight 10 m chain link along X.')
        for k in range(2):
            n=mark();off=-250 if k==0 else 250
            for x in (off-244,off+244):
                box(F,(x,0,-39),(9,9,562));beam(F,(x,0,238),(x,-53,289),7,7)
            for z in (17,236,288):rod(F,(off-244,0 if z<240 else -53,z),(off+244,0 if z<240 else -53,z),3.1,6)
            for t in sides:
                for m in range(-450,466,21):
                    lo=max(-243,m-110);hi=min(243,m+110)
                    if hi-lo>3:beam(H,(off+lo,0,127+(lo-m)*t),(off+hi,0,127+(hi-m)*t),1.7,1.7)
            if corner and k:pose(n,rot('Z',-90));hit('return',(0,-250,-17),(14,500,606))
            else:hit('mesh',(off,0,-17),(500,14,606))
    start('ScoutWreck','Six-wheel armoured car with a sunken axle and a twisted hatch.',25000)
    solid('panel',(0,0,113),(469,197,119),'body',46,5)
    box('rust',(-47,0,176),(245,156,73),44)
    cyl(F,(-63,0,224),75,55,n=10)
    cyl(D,(-63,0,254),54,12,n=12)
    box(G,(-99,0,278),(84,96,12),15,rot('Y',54))
    rod(F,(0,0,217),(171,3,194),12)
    for t in sides:
        for a in range(3):
            x=-162+159*a;wheel(x,105*t,47,48 if a!=1 else 43,38,S)
            box('rust',(x,107*t,102),(122,42,11),r=rot('Y',a*6-8))
        box(D,(15,79*t,185),(95,12,17))
        head(J,232,48*t,101)
        bolts((-182,99*t,138),(187,99*t,138),14,'Y',3.3)
    hit('turret',(-53,0,226),(243,166,168));hit('wheels',(0,0,47),(416,267,96))
    start('IssuesOffice','Pedestrian counter with queue railing and open service aisle.',25000)
    floorplate(743,917,'tile')
    pier(-355,0,34,914,344,W)
    for t in sides:pier(0,t*444,743,29,341,C)
    solid(T,(0,0,350),(764,932,33),'roof')
    solid(G,(-102,-67,59),(91,690,118),'counter')
    box(N,(-102,-67,117),(111,701,13))
    for y in range(-402,271,17):rod(F,(-117,y,177),(-117,y,338),3,6)
    box(F,(-117,-66,178),(8,692,11))
    sign(1,(-109,-65,274),388,73,depth=15)
    for x in (55,238):
        guard((x,-375,0),(x,158,0),101,136,F)
        hit('rail',(x,-110,53),(9,544,106))
    bench(-246,-310);downlight(136,0,337)
    route('queue',(149,-73,116),(129,711,221))
    route('staff',(52,353,116),(674,123,221))
    start('WarheadTrolley','Empty saddle truck. Tow eye points forward.')
    solid(G,(0,0,54),(294,159,21),'deck',11)
    for t in sides:
        panelY(S,[(-76,59),(76,59),(76,134),(59,134),(48,105),(21,81),(-21,81),(-48,105),(-59,134),(-76,134)],t*91,18)
        for u in sides:wheel(98*t,u*81,29,29,19,F)
        beam(E,(119,t*60,51),(250,0,17),12,11)
    rim(H,(259,0,16),18,9,11)
    hit('running gear',(0,0,65),(276,196,130));hit('tongue',(212,0,34),(133,50,51))


# The Dam. Positive Blender Y is upstream, to the left of the road.
def station(x,y,z,curve):
    return V(((10000-y)*sin(x/10000),10000-(10000-y)*cos(x/10000),z)) if curve else V((x,y,z))
def wall(curve,road=False):
    start(('Crest' if road else 'Wall')+('Curve' if curve else '20'),'20 m centreline. '+('R = 100 m, turns to UE left. ' if curve else 'Straight along X. ')+('Road at local zero.' if road else 'Crown at +4000. Downstream face UE +Y.'),25000)
    def pt(x,y,z):return station(x,y,z,curve)
    n=8 if curve else 4
    for j in range(n):
        d=2000/n;a=-1000+j*d;b1=a+d;x=(a+b1)/2;yaw=-degrees(x/10000) if curve else 0
        def profile(k,poly):loft(k,[[pt(u,v,w) for v,w in poly] for u in (a,b1)])
        if road:
            profile('deck',[(-489,-42),(489,-42),(489,0),(-489,0)])
            hit('road',pt(x,0,-21),(d+1,978,42),0,yaw)
            for t in sides:
                profile('stone',[(t*422,-5),(t*489,-5),(t*481,101),(t*451,101),(t*429,36)])
                profile(Q,[(t*358,0),(t*373,0),(t*373,2),(t*358,2)])
                hit('parapet',pt(x,t*454,51),(d*1.06,68,105),0,yaw)
                guard(pt(a,t*466,98),pt(b1,t*466,98),57,143,A)
            beam(A,pt(a+41,0,1),pt(b1-41,0,1),10,2)
        else:
            profile('slab',[(-1502,-320),(491,-320),(491,4000),(-491,4000),(-491,3290),(-1502,395)])
            for z,y,deep,hgt in [(375,-501,1982,1390),(1800,-265,1512,1460),(2910,-91,1152,760),(3645,0,982,710)]:
                hit('gravity wall',pt(x,y,z),(d*(1-y/10000 if curve else 1)+2,deep,hgt),0,yaw)
            for u,v,z in [(-1498,-491,3290),(-1498,-1498,395),(-491,-491,3980)]:
                zz=395 if z==3290 else -277 if z==395 else 3290
                beam('stone',pt(a+18,u,zz),pt(a+18,v,z),23,41)
            profile('stone',[(-537,3892),(-472,3892),(-472,3971),(-537,3971)])
            profile('rust',[(-1507,40),(-1492,40),(-1492,133),(-1507,133)])
            if j%(n//2)==0:
                u=x if not curve else a+250
                loft('stone',[[pt(q,y,z) for y,z in [(-1764,-320),(-1468,-320),(-458,3346),(-459,3896),(-696,3896),(-736,3300),(-1764,445)]] for q in [u-76,u+76]])
                hit('buttress',pt(u,-1136,1811),(157,1174,4222),0,-degrees(u/10000) if curve else 0)
                for v in range(5):
                    z=498+570*v;y=-1760+(z-445)*.36
                    beam(F,pt(u-81,y,z),pt(u+81,y,z),25,31)
                box(A,pt(u,-555,3823),(141,156,118),6,rot('Z',degrees(u/10000) if curve else 0))
    if road:route('truck across chord',(0,24 if curve else 0,195),(2000,669,381))
def hydro():
    for q in [False,True]:
        for r in [False,True]:wall(q,r)
    start('Spillway','20 m insert. Closed lift gate with two geared headworks, crest passes beneath.',60000)
    for t in sides:
        pier(846*t,0,308,982,4000,'stone')
        beam(C,(t*846,-1561,0),(846*t,-598,3472),296,378)
        hit('apron',(846*t,-1078,1692),(308,1188,3575))
        for j in sides:
            box(A,(t*846,j*387,4340),(77,72,735))
            beam(E,(t*846,j*378,4512),(t*846,j*121,4694),34,31)
            hit('hoist post',(t*846,j*387,4340),(77,72,735))
        solid(A,(t*846,0,4694),(167,912,97),'header')
        cyl(F,(t*846,0,4800),119,413,'Y',20)
        for j in sides:
            cyl(E,(t*846,j*205,4800),138,31,'Y',24)
            rod(K,(t*726,j*359,4780),(t*726,j*359,3551),7)
        box(F,(t*674,-414,2050),(62,88,3810))
    solid(C,(0,0,511),(1390,954,1662),'sill')
    solid(G,(0,-144,2628),(1391,384,2590),'gate')
    for z in range(1420,3921,249):
        box(F,(0,-357,z),(1402,84,51))
        if not s.lod:bolts((-626,-403,z),(626,-403,z),15,'Y',11)
    for x in range(-561,562,221):box(U,(x,-397,2633),(36,44,2572))
    solid(C,(0,0,3961),(1398,982,78),'road support')
    sign(7,(0,-422,3691),705,109,'Y',15)
    route('crest lane',(0,0,4230),(2000,635,372))
    start('TurbineHall','16 m pitch. Generation floor to UE +Y, uninterrupted service road to −Y.',60000)
    floorplate(1600,2752)
    for t in sides:
        pier(0,t*1351,1600,50,401,C,label='dado')
        sash((0,t*1351,916),1600,1053,'Y',16,9,U)
        hit('glazing',(0,t*1351,913),(1600,38,1040))
        for x in (-763,0,763):
            pier(x,t*1291,61,64,1481,F)
            beam(U,(x,t*1292,1030),(x,t*895,1507),32,32)
            beam(F,(x,t*1381,1424),(x,0,1817),36,39)
            if t<0:truss((x,-1285,1381),(x,1285,1381),148,19,19,U)
            if not x:downlight(x,t*685,1389)
        box(T,(0,t*708,1634),(1600,1491,41),r=rot('X',-t*15.9))
        box('stone',(0,t*1340,1429),(1600,102,73))
        box(A,(0,t*1142,1231),(1600,68,78))
        box(A,(0,391+t*373,1),(1599,14,2))
        for x in (-450,450):beam(F,(x,1288*t,1089),(x,1142*t,1219),18,22)
        hit('rail',(0,t*1142,1231),(1600,78,83))
    solid(A,(0,0,1308),(150,2381,108),'bridge')
    box(F,(0,-341,1223),(172,291,91))
    for x in (-42,42):rod(K,(x,-341,1192),(x,-341,1002),4)
    cyl(A,(0,-341,1000),47,136,'X')
    hit('roof',(0,0,1613),(1600,2821,481))
    hit('trolley',(0,-341,1090),(170,293,292))
    route('truck',(0,572,237),(1600,561,461))
    start('HallEnd','Glazed end screen for a terminal bay. X facing, opening to UE −Y.',25000)
    for y,wid in [(-538,1676),(1130,492)]:
        pier(0,y,60,wid,425,C,label='return')
        sash((0,y,934),wid,1025,'X',max(2,int(wid/110)),8,U)
        hit('glass',(0,y,935),(17,wid,1029))
    solid(F,(0,592,618),(60,593,116),'header')
    sash((0,592,1060),593,782,'X',7,6,U)
    hit('upper lights',(0,592,1060),(17,593,782))
    panelY(J,[(-1376,1436),(1376,1436),(0,1839)],0,16)
    for t in sides:
        beam(U,(0,t*1376,1434),(0,0,1830),31,34)
        for x in range(0,1370,173):box(F,(0,x*t,1438+(1371-x)*.14),(37,18,(1371-x)*.29))
    sign(0,(34,-557,312),856,116,depth=11)
    route('truck',(0,590,220),(211,536,430))
    turbine();waterworks()
def turbine():
    start('Turbine','Vertical generator with inspection catwalk, sight ports, fasteners and pipes.',60000)
    pier(0,0,954,954,48,'stone')
    turned(G,(0,0,44),[(0,462),(66,462),(84,426),(229,398),(257,397),(278,344),(703,344),(733,379),(783,379)],n=48)
    for z,r in [(87,463),(127,443),(289,409),(338,372),(710,363),(816,392)]:rim(F,(0,0,z),r+12,r-19,22,n=48)
    rim('grate',(0,0,339),472,344,19,n=48)
    for j in range(32):
        a=rot('Z',j*11.25);u=a@X;v=rot('Z',(j+1)*11.25)@X
        box('panel',u*349+Z*533,(25,29,366),4,r=a)
        beam(F,u*394+Z*243,u*465+Z*337,17,14)
        guard(u*464+Z*346,v*464+Z*346,99,136,Q)
        if not s.lod:
            for z,r in ((101,462),(304,407),(831,390)):cyl(H,u*r+Z*z,9,15,n=6)
        if j%4==0:
            cyl(F,u*420+Z*197,58,37,u,20)
            rim(B,u*442+Z*197,52,40,11,u,20);cyl(J,u*444+Z*197,40,11,u,20)
            for t in sides:pipe('rust',[a@V((341,t*47,408)),a@V((384,t*47,403)),a@V((384,t*47,676)),a@V((340,t*47,693))],7)
    for j in range(8):
        a=rot('Z',45*j)
        for l in range(10):
            p=a@V((449,51*cos(l*pi/5),197+51*sin(l*pi/5)))
            cyl(H,p,4,9,a@X,6)
    cyl(F,(0,0,836),263,43,n=40);cyl('grate',(0,0,860),202,17,n=40);cyl(B,(0,0,879),66,51,n=32)
    ladder(475,0,46,356,'X')
    sign(1,(359,0,586),181,73,depth=13)
    hit('stator',(0,0,464),(772,772,882));hit('gallery',(0,0,250),(945,945,419))
def waterworks():
    start('ControlRoom','Raised glazed station. Climb from −X to +300, then enter from the service balcony.',25000)
    pier(114,0,637,554,288,C)
    solid('grate',(42,0,292),(797,638,16),'deck')
    solid(G,(116,0,617),(711,569,25),'roof')
    for t in sides:
        solid(U,(122,250*t,357),(635,26,117),'wall')
        sash((122,t*250,502),630,183,'Y',7,2)
        hit('glass',(122,250*t,504),(630,14,190))
        pier(-190,164*t,26,174,617,W,label='jamb')
    solid(U,(425,0,452),(21,505,308),'back')
    sash((437,0,491),465,168,'X',6,2)
    for y in (-164,164):
        solid(S,(137,y,358),(375,103,117),'console',11)
        for x in (16,136,256):
            box(D,(x,y,421),(87,67,12));box(J,(x,y,429),(73,56,7))
            for a in range(3):cyl([A,R,L][a],(x+a*18-21,y+41,422),6,11)
    sign(3,(-204,0,574),265,42,depth=10);box(F,(-190,0,574),(29,198,66))
    stair(-578,0,0,453,300,149,18)
    route('foot',(-21,0,411),(569,119,214))
    start('Gallery10','10 m inspection passage, 170 cm nominal width. Keep truck out.',25000)
    floorplate(1000,262)
    for t in sides:
        pier(0,t*108,1000,46,284,C,label='wall')
        for z in [107,144,206]:rod(F,(500,t*73,z),(-500,t*73,z),7)
        for x in range(-433,500,163):box(G,(x,t*82,151),(7,27,131))
    solid(C,(0,0,278),(1000,262,42),'roof')
    box(D,(0,0,252),(121,24,16));box(L,(0,0,242),(109,19,6))
    route('foot',(0,0,114),(1000,120,222))
    start('Penstock10','10 m pipe length. Pipe axis at +374. End flanges meet at ±500 X.',25000)
    cyl(G,(0,0,374),249,1000,'X',32)
    for x in [-483,0,483]:
        rim(F,(x,0,374),275,246,34,'X',32)
        for j in range(24):
            p=rot('X',15*j)@Y*262+Z*374
            cyl('rust',p+X*x,9,46,'X',6)
            if not s.lod:cyl(H,p+X*(x-23),11,9,'X',6)
    for t in sides:pier(261*t,0,147,642,215,'stone')
    hit('conduit',(0,0,374),(1000,528,528))
    start('Transformer','Oil tank with cooling stacks, conservator and three porcelain bushings.',25000)
    pier(0,0,626,479,58)
    solid('panel',(0,0,229),(494,288,356),'tank',12)
    box(F,(0,0,407),(527,312,19))
    for t in sides:
        for j in range(21):box(G,(-218+j*22,t*175,223),(9,78,273))
        for z in (112,343):rod(F,(-246,t*187,z),(246,t*187,z),9)
        hit('cooler',(0,t*179,225),(461,87,283))
        box(F,(t*138,111,453),(16,22,101))
    cyl(U,(0,111,529),54,407,'X',22)
    for x in (-144,0,144):
        cyl(F,(x,-66,523),16,237)
        for j in range(9):cyl(N,(x,-66,437+22*j),38-j*1.55,12,n=12)
        cyl(B,(x,-66,649),14,26)
    hit('bushings',(0,0,534),(403,282,261))
    start('Switchyard','9 m steel line portal. Suspended porcelain strings, no loose span.',25000)
    for t in sides:
        pier(0,423*t,162,153,44)
        box(F,(0,423*t,45),(134,55,16))
        for u in sides:box(F,(52*u,423*t,543),(17,24,1017))
        for j in range(10):beam(F,(-52*(-1)**j,t*423,44+j*99),(52*(-1)**j,t*423,143+j*99),11,11)
        hit('post',(0,423*t,545),(127,31,1034))
    truss((0,-585,1032),(0,585,1032),108,13,19)
    for y in (-233,0,233):
        cyl(F,(0,y,932),6,207)
        for z in range(854,1024,19):cyl('rust',(0,y,z),23,9)
    hit('truss',(0,0,988),(42,1183,329))
    route('truck',(0,0,289),(449,657,566))


# Good Measure. Separate homes leave the apron and the orientation up to the spawner.
def pillowbed(x,y,z,colour):
    box(N,(x,y,z+23),(87,193,47),6)
    box(W,(x,y,z+51),(91,195,16),8,bevel=3)
    soft(colour,(x,y-31,z+61),92,132,14)
    soft(Q,(x,y+64,z+64),71,39,19)
    for j in range(4):box('coral' if j%2 else W,(x,y-j*12,z+68),(85,6,2))
    hit('bed',(x,y,z+36),(93,197,73))
def shelf(x,y,z):
    for t in sides:box('timber',(x,y+67*t,z+78),(36,6,156))
    for j in range(4):
        box(N,(x,y,z+18+j*44),(35,141,6))
        if s.lod<2:
            for a in range(4):
                p=V((x,y-44+29*a,z+33+j*44))
                cyl([J,Q,G,'coral'][(j+a)%4],p,10,25);cyl(B,p+Z*14,11,4)
    hit('pantry',(x,y,z+81),(38,142,164))
def washline():
    start('Laundry','Cotton, patched sheets and two pairs of socks on a sagging wire.')
    for t in sides:
        pier(t*236,0,11,12,239,'timber')
        beam(N,(t*212,0,219),(t*251,0,219),15,11)
    rope=[(x,0,217-34*(1-(x/237)**2)) for x in range(-237,238,3)]
    pipe(K,rope,1,5)
    for j,(x,w,hgt) in enumerate([(-189,69,89),(-98,88,141),(-14,56,77),(47,33,65),(87,29,65),(166,96,134)]):
        sets=[]
        for a in range(9):
            xx=x+w*(a/8-.5);z=217-34*(1-(xx/237)**2);y=4*sin(2.45*a+j)
            sets.append([(xx,-1,z+1),(xx,1,z+1),(xx,y+8,z-hgt*.64),(xx,y+19,z-hgt+3*sin(a)),(xx,y+17,z-hgt+3*sin(a)),(xx,y+6,z-hgt*.64)])
        loft([W,G,'coral',U,U,'cream'][j],sets)
        for t in sides:
            q=x+t*w*.41;box(B,(q,0,217-34*(1-(q/237)**2)),(4,6,15),1)
        hit('linen',(x,8,205-hgt/2),(w,27,hgt+41))
def houses():
    start('ContainerHome','One bed. Covered porch and two stools. Approach +X.',25000)
    floorplate(491,636,'plank')
    pier(-230,0,29,628,296,G,label='rear')
    for t in sides:
        pier(-99,t*307,287,18,296,G,label='end')
        pier(34,201*t,19,220,298,G,label='front')
        for j in range(12):box(U,(45,t*(103+j*18),149),(7,7,287))
        sash((51,t*202,161),131,108,'X',3,2,Q)
        sash((23,t*202,161),131,108,'X',3,2,N)
        for x in (-232,37):box('stone',(x,t*306,147),(25,31,294))
        pier(219,t*284,13,13,266,N)
        guard((211,t*279,0),(61,t*279,0),87,97,Q)
        beam(N,(218,t*284,201),(159,t*284,265),9,9)
        box(U,(211,t*193,31),(22,166,61))
        hit('porch rail',(211,t*193,31),(23,167,63))
        guard((212,t*279,0),(212,t*108,0),86,111,Q)
        for j in range(4):cyl('rust',(172,t*(131+j*33),21),12,42)
    solid(T,(-94,0,303),(315,654,20),'roof')
    box('tin',(141,0,272),(257,643,18),r=rot('Y',8))
    hit('awning',(146,0,271),(265,641,53))
    solid(N,(34,0,262),(24,200,62),'header')
    sign(4,(49,0,259),173,39,depth=9)
    for t in sides:seat(123,t*182,0,9*t);hit('chair',(123,182*t,51),(56,56,103))
    pillowbed(-115,167,0,'coral');shelf(-191,-169,0);downlight(-103,-131,296)
    route('front door',(86,0,112),(359,121,217))
    start('TowerHome','Repurposed water drum. Side stair to a timber landing at +356, one bed.',25000)
    for j in range(8):
        a=rot('Z',j*45)@X*216;b1=rot('Z',j*45+45)@X*216
        pier(a.x,a.y,44,44,358,N)
        beam(F,a+Z*19,b1+Z*314,11,11)
        beam(F,a+Z*312,b1+Z*17,11,11)
    cyl('plank',(0,0,335),284,42,n=32)
    hit('base',(0,0,174),(531,531,364))
    # Opening centred on +X. The uninterrupted upper hoop ties both returns.
    for j in range(2,30):
        a=rot('Z',(j+.5)*11.25);p=a@X*264
        box('rust',p+Z*514,(18,56,326),r=a)
        hit('drum',p+Z*514,(18,55,326),0,-(j+.5)*11.25)
        if j%4==2:
            box(J,p+a@X*10+Z*511,(10,54,117),r=a)
            for t in sides:box(Q,p+a@Y*t*26+a@X*14+Z*511,(10,6,129),r=a)
    rim(E,(0,0,636),278,252,111,n=32)
    for z in (347,608,686):rim(F,(0,0,z),284,263,17,n=32)
    turned(T,(0,0,691),[(-10,309),(5,312),(109,42)],n=32)
    hit('roof',(0,0,704),(599,599,201))
    solid('plank',(349,0,345),(203,294,22),'porch')
    for t in sides:pier(425,t*123,18,18,640,N)
    box(T,(339,0,627),(256,319,16),r=rot('Y',7))
    hit('eaves',(339,0,627),(256,319,43))
    guard((426,-121,356),(426,121,356),102,130,Q)
    guard((426,123,356),(253,123,356),102,122,Q)
    stepY(344,-418,0,550,356,127,20)
    pillowbed(-125,0,356,G);shelf(-33,157,356);lantern(279,84,356)
    route('upper doorway',(193,0,469),(348,134,213))
    start('BusHome','Converted coach, paired beds and an open side door at +62.',25000)
    box(G,(0,0,39),(255,949,44),33)
    box(N,(0,0,57),(244,922,10))
    hit('floor',(0,0,31),(250,949,62))
    for t in sides:
        for y in [-312,318]:
            n=mark();wheel(0,t*122,49,49,27);pose(n,rot('Z',-90),(0,y,0))
        solid(G,(0,t*461,107),(254,23,149),'end',9)
        sash((0,t*462,224),231,112,'Y',3,1,Q)
        hit('end glass',(0,t*462,227),(239,17,118))
        for a in sides:
            y=t*268 if a>0 else t*227;d=385 if a>0 else 460
            solid(U,(a*118,y,115),(16,d,115),'belt')
            box(Q,(a*127,y,162),(7,d,31))
            sash((a*121,y,229),d,118,'X',5,2,Q)
            hit('glazing',(a*121,y,229),(16,d,122))
            cyl(L,(89*a,t*475,121),17,17,'Y')
            box(F,(119*a,t*454,223),(16,18,125))
        box(F,(0,t*479,65),(269,16,21))
        pillowbed(-48,t*248,62,G if t<0 else 'coral')
        for j in range(2):box('plank',(179+j*40,t*60,24-j*12),(42,17,48-j*24))
    box(Q,(0,0,293),(266,984,31),54,bevel=8)
    hit('roof',(0,0,293),(266,984,31))
    box(F,(116,0,284),(27,176,19))
    box('slate',(0,208,329),(132,167,46),16)
    for j in range(8):box(F,(0,142+19*j,351),(104,7,6))
    for j in range(3):solid(N,(138+39*j,0,48-j*19),(41,151,15),'step')
    shelf(-81,0,62);sign(0,(0,477,154),141,37,'Y',11)
    route('side door',(83,0,168),(162,131,205))
    market();smallhomes()
def market():
    start('Stall','Awning and counter. Vendor stands on −X. Shoppers approach +X.',25000)
    for t in sides:
        for a in sides:pier(a*112,t*176,11,11,263,N)
        beam(N,(-146,t*176,268),(151,t*176,250),12,11)
        guard((-113,t*181,0),(111,t*181,0),87,102,G)
    for j in range(14):
        y=-195+j*30;k=Q if j%4<2 else 'coral'
        panel(k,[(-151,254),(-23,291),(173,249),(177,209+5*cos(j)),(170,209+5*cos(j)),(165,240),(-23,283),(-151,246)],y,31)
    beam(N,(-23,-203,285),(-23,203,285),11,11)
    hit('cloth roof',(0,0,262),(335,421,59))
    solid(G,(93,0,51),(81,338,102),'counter',4)
    box(N,(93,0,104),(102,366,11))
    for j in range(3):woodcase(84,j*86-86,109,54,71,21,False)
    lantern(103,143,109)
    box(N,(113,0,225),(11,250,43));sign(2,(121,0,225),181,39,depth=10)
    for a in sides:rod(F,(114,a*87,227),(114,a*87,268),2)
    route('vendor',(-73,0,109),(223,261,212))
    start('SortingTable','Balance, divided brass trays, tin mug and lantern.')
    for t in sides:
        for u in sides:box('timber',(39*t,94*u,46),(11,12,92))
        box(G,(0,t*94,37),(89,9,9))
    box(N,(0,0,94),(103,219,11),3,bevel=2)
    box('plank',(0,0,32),(83,184,7));lantern(-29,81,99)
    for t in sides:
        for u in sides:
            box(F,(50*t,93*u,91),(6,21,16),1)
            bolts((53*t,87*u,91),(53*t,99*u,91),2,'X',1.8)
    box(G,(-12,-53,107),(33,82,15),3)
    cyl(B,(-12,-53,141),4,66);box(B,(-12,-53,160),(6,74,6))
    for t in sides:
        y=-53+32*t
        for u in sides:rod(B,(-12,y,161),(-12+u*15,y,134),1.2)
        turned(B,(-12,y,129),[(0,7),(6,19),(9,19),(9,17),(3,7)],n=16)
    woodcase(11,26,100,58,82,11,False)
    for j in range(3):
        box(N,(11,4+j*23,105),(54,3,11))
        for a in range(7):
            x=-8+a*6;y=-3+j*23
            cyl(B,(x,y,104.8),2.8,11,'Y',7);cyl(H,(x,y+6,106),2,4,'Y',6)
    rim(Q,(19,83,109),8,6,19,n=16);cyl(D,(19,83,114),6,1);rim(U,(19,83,118),8.6,6,2,n=16);rim(H,(27,83,108),6,4,3,'Y',10)
    start('Stove','Cream oven with pot, hotplate and stacked fuel.')
    for t in sides:
        for u in sides:box(F,(t*26,u*33,13),(8,8,26))
    box(Q,(0,0,56),(64,84,74),5,bevel=4)
    box(F,(0,0,93),(73,96,9),4);box(D,(34,0,61),(7,71,45),2)
    box(S,(38,0,60),(5,53,28));box(B,(42,0,75),(9,39,6))
    for y in (-22,22):cyl(B,(36,y,28),6,9,'X')
    kettle(3,-13,97)
    cyl(F,(-21,29,161),9,138);cyl(D,(-21,29,217),11,12)
    for j in range(5):cyl(N,(0,-22+j*12,5.6),6,51,'X',7)
    start('Vegetables','Salvaged packing boxes, soil, runners and brass watering can.')
    for t in sides:
        woodcase(t*48,0,0,83,184,41,False);box('timber',(t*48,0,37),(78,172,11))
        for j in range(6):
            for q in range(6):
                a=rot('Z',60*q+j*37);p=V((t*48,-68+j*27,41))
                loft(G if q%2 else 'panel',[[p+a@V((x,y,z+dz)) for x,y,z in [(0,0,0),(11,-7,17),(20,1,21+j%3*4),(9,8,14)]] for dz in (0,2)])
        for y in [-71,71]:rod('wood',(t*81,y,28),(t*81,y,120),2)
        rod(H,(t*81,-72,104),(t*81,72,104),1)
    cyl(B,(112,33,17),16,34);rod(B,(112,36,8),(113,79,36),5)
    rail(B,[(111,20,31),(111,18,54),(111,45,52),(111,46,31)],2)
    washline()


def smallhomes():
    start('RadioMast','Lattice and amber lamp.',25000)
    for j in range(3):
        a=rot('Z',120*j)@X;bb=rot('Z',120*j+120)@X
        pier(a.x*92,a.y*92,41,41,46)
        beam(F,a*92+Z*34,a*33+Z*1311,11,12)
        for q in range(10):
            r=92-q*5.8;z=44+126*q
            beam(G,a*r+Z*z,bb*(r-5.8)+Z*(z+126),6,6)
            beam(F,a*r+Z*z,bb*r+Z*z,7,7)
    cyl(A,(0,0,1315),55,25);cyl(L,(0,0,1364),29,77)
    cyl(F,(0,0,1405),45,8)
    for t in sides:
        rod(H,(t*29,0,1311),(t*29,0,1408),4)
        box(F,(0,0,1131+t*81),(281,8,8))
    hit('mast',(0,0,728),(159,157,1372))
    start('BellGate','Open gate. Bell and striker to UE −Y.')
    for t in sides:
        pier(0,238*t,23,24,318,N)
        beam(G,(0,238*t,192),(0,146*t,304),11,13)
        for z in (76,127):box(N,(-77,t*237,z),(169,9,14))
        for x in (-147,-107,-67,-27):box(U,(x,t*244,78),(19,7,156))
        hit('leaf',(-77,t*239,78),(172,19,156))
    solid('timber',(0,0,308),(31,548,25),'beam')
    rod(F,(0,172,306),(0,172,269),3)
    turned(B,(0,172,213),[(0,37),(6,37),(19,25),(51,20),(62,8)],n=20)
    rod(K,(0,172,214),(0,172,133),2)
    cyl(B,(0,172,204),10,14)
    hit('bell',(0,172,210),(78,81,133))
    route('unarmed truck',(0,-12,135),(545,276,267))
    start('ScrapFence','5 m X pitch. Stitched corrugated offcuts and mismatched posts.')
    for x in (-239,0,239):pier(x,0,14,18,178,N)
    for z in (32,117):box(F,(0,0,z),(500,11,11))
    for a in range(12):
        x=-228+a*41;z=142+sin(a*7)*14
        box([T,U,'tin','plank','cream'][a%5],(x,-8,z*.5),(42,7,z),r=rot('Y',sin(a)*2))
        bolts((x,-12,31),(x,-12,117),2,'Y',2.3)
    hit('sheet',(0,0,78),(500,24,158))
    start('Windmill','Static tower. Shaft socket local (147,0,1070), axis +X.',25000)
    for t in sides:
        for a in sides:
            pier(t*138,a*138,42,42,43)
            beam(F,(t*138,a*138,27),(t*33,a*33,1059),14,15)
            for j in range(6):
                r=138-j*17.5;z=39+j*167
                beam(G,(t*r,a*r,z),(-t*(r-17.5),a*(r-17.5),z+167),7,8)
                beam(F,(t*r,a*r,z),(t*r,-a*r,z),8,9)
        hit('pair',(t*87,0,534),(117,292,1051))
    cyl(F,(0,0,1037),65,68)
    cyl(G,(0,0,1070),42,136,'X')
    cyl(H,(100,0,1070),14,108,'X')
    beam(N,(-34,0,1078),(-379,0,1185),13,14)
    panel('coral',[(-428,1127),(-441,1304),(-306,1241),(-265,1135)],0,14)
    hit('tail',(-247,0,1172),(386,24,238))
    hit('head',(18,0,1070),(267,93,92))
    start('Vanes','Rotor only. Origin is the shaft. Parent to Windmill (147,0,1070) and spin about +X.')
    cyl(E,(0,0,0),41,54,'X',24);cyl(B,(29,0,0),22,12,'X',20)
    for j in range(12):
        a=rot('X',30*j)
        rod(F,a@Z*32,a@Z*240,4)
        pts=[(-8,98),(19,94),(76,233),(-4,250)]
        loft(U if j%3==0 else 'tin',[[a@V((x-y*.32,y,z)) for y,z in pts] for x in (-2,2)])
        beam(B,a@V((2,-4,249)),a@V((-23,76,232)),5,5)
    for r in (108,227):rim(F,(0,0,0),r,r-5,12,'X',36)
    hit('sweep',(0,0,0),(72,510,510))
    start('Kennel','Empty dog house with a mended roof and water bowl.')
    box('plank',(0,0,6),(133,101,12))
    box(G,(-63,0,42),(8,96,82))
    for t in sides:
        box(N,(0,t*46,43),(132,9,83))
        box(Q,(63,t*37,39),(8,25,78))
        box(U,(0,t*29,98),(157,76,9),r=rot('X',-t*32))
    for x in (-62,62):panelY('plank',[(-48,73),(48,73),(0,112)],x,9)
    rim(F,(98,21,7.5),18,15,15);cyl(J,(98,21,3),16,5)
    start('Signboard','Good Measure. Settlement name faces +X.')
    for t in sides:
        pier(0,t*109,13,14,204,N)
        beam(G,(0,t*108,74),(0,t*44,127),8,8)
        for z in (131,187):cyl(H,(19,t*108,z),5,17,'X',8)
    solid('plank',(8,0,158),(15,244,87),'board')
    sign(0,(18,0,158),231,69,depth=8)
    box(G,(0,0,206),(49,251,9),r=rot('Y',7))

