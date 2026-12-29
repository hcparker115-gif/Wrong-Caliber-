"""Rail-mounted heavies, +X fire, Z up. Cart and track origin = deck.
Mount / Yoke = cart top. Gun / Barrel / Belt = pin on bore, 0.95 m above top.
Yoke turns about Z, gun elevates about Y. Rotary barrel group rolls about X.
Run blender -b -noaudio -P emplacement.py -- Emp_Cart Emp_Rail EmpWater EmpAir EmpRotary --final
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hand2 import B,C,P,T,L,line,v,pack,finish_group,deliver,proof,perforated,S,FINAL
from math import pi,tau,sin,cos
import bpy,wckit as k
from mathutils import Vector as V,Matrix
from parts2 import loadmesh,count
def init():
    k.reset()
    global steel,iron,blue,olive,brass,copper,black,red,wood,rubber,paint,ochre,tin
    steel,brass,copper,black,wood,rubber,ochre=[k.lib(a,.0015,6) for a in ('steel','brass','copper','gunmetal','wood','rubber','hazard')]
    def enamel(name,col,metal,wear,edge,rust):
        return k.mat(name,col,.52,metal,wear='#aea99d',wear_amt=wear,dirt_amt=.66,edge=edge,scale=4,patina=.54,scratch=.54,rust=rust,var=.22,streaks=.76)
    olive=enamel('Service olive','#51553a',.13,.88,.0035,.78)
    iron=enamel('Cast iron','#363941',.77,.8,.0027,.47)
    blue=enamel('Blued steel','#313941',.79,.74,.0016,.34)
    red=enamel('Brake red','#a32e19',.19,.72,.002,.5)
    paint=enamel('Old green','#40534a',.14,.94,.004,.91)
    tin=enamel('Tin','#898679',.62,.66,.0028,.53)
def stud(p,r=9,axis='Z',sign=1,m=None):
    d=V((axis=='X',axis=='Y',axis=='Z'))*sign
    C(r*1.38,r*.24,V(p)+d*r*.12,black,axis,12,0)
    C(r,r*.82,V(p)+d*r*.59,m or steel,axis,6,.45)
def ring(n,r,z,radius=9):
    for j in range(n):
        a=tau*j/n
        stud((cos(a)*r,sin(a)*r,z),radius)
def track():
    for s in S:
        x=300*s
        for d in S:B((4,4000,7),(x+25*d,0,51),steel,0)
        for w,z,h,m in [(106,15,12,iron),(28,33,30,blue),(63,49,13,iron),(54,57,4,steel)]:
            B((w,4000,h),(x,0,z),m,0)
    for j in range(10):
        y=-1800+j*400
        B((844,117,10),(0,y,5),paint,2)
        for t in S:B((375,10,6),(0,y+44*t,12),iron,1)
        for s in S:
            B((214,102,6),(300*s,y,11),black,1)
            for d in S:
                x=s*300+67*d
                B((50,64,19),(x,y,20),iron,3)
                stud((x,y,30),10)
                B((43,27,8),(x-14*d,y,29),steel,1,-.18*d)
                C(6,32,(x-38*d,y,30),black,'Y',12,.4)
def cart():
    B((880,1080,25),(0,0,187.5),paint,7)
    B((436,1022,37),(0,0,159),iron,5)
    for s in S:B((145,510,38),(300*s,0,155),iron,4)
    for s in S:
        B((92,1052,49),(170*s,0,123),paint,5)
        B((823,48,59),(0,503*s,136),olive,5)
        for d in S:
            x=300*s;y=374*d
            C(54,79,(x,y,114),iron,'X',32,2)
            T(55,48,66,(x,y,114),steel,'X',32,1)
            C(60,11,(x-s*42,y,114),blue,'X',32,1)
            B((24,169,83),(s*368,y,133),paint,5)
            C(39,58,(s*383,y,114),black,'X',24,2)
            C(29,15,(s*414,y,114),tin,'X',12,1)
            stud((s*422,y,114),14,'X',s)
            for i in S:stud((s*380,y+i*61,138),9,'X',s)
    for s in S:
        B((86,100,22),(-375,351*s,211),iron,3)
        C(30,112,(-376,s*351,262),olive,'Z',20,2)
        for d in S:stud((-375,351*s+d*38,222),8)
    line([(-376,-351,252),(-384,-351,578),(-399,-348,748),(-400,-319,788),(-400,-245,792),(-400,245,792),(-400,319,788),(-399,348,748),(-384,351,578),(-376,351,252)],17,paint)
    for s in S:
        C(24,209,(-400,176*s,792),rubber,'Y',24,3)
        for y in (80,274):T(26,19,10,(-400,s*y,792),ochre,'Y',20)
    B((77,54,83),(-323,-426,242),black,5)
    C(30,73,(-320,-426,264),iron,'Y',24,2)
    stud((-320,-463,264),12,'Y',-1)
    B((22,23,283),(-352,-426,397),steel,4,-.24)
    B((37,39,121),(-393,-426,564),red,9,-.24,4)
    C(14,7,(-276,-505,202),brass,'Z',12,1)
    for s in S:
        for i in range(9):
            B((232,8,4),(-52,s*(282+i*22),201),iron,1)
        for j in range(5):
            C(24.5,6,(-400,(122+j*26)*s,792),black,'Y',16,.5)
    line([(-318,-468,257),(-299,-488,252),(-275,-505,195),(-304,-505,116),(-349,-467,111)],6,rubber)
    for s in S:
        B((59,122,7),(-374,348*s,211),black,2)
        for x in (-287,287):
            B((195,19,54),(x,s*520,137),black,4)
            for d in S:stud((x+d*74,s*529,141),8,'Y',s)
        for j in range(5):stud((s*404,-469+j*234,200),10)
def tooling(name):
    init()
    a=finish_group(name,track if name=='Emp_Rail' else cart)
    deliver([a],name,40000)
    if name=='Emp_Rail':proof([a],name,(0,-210,36),402,True,76)
    else:proof([a],name,(-301,-341,246),268,True,46)
    print('DONE',name,flush=True)

def can():
    # A dented pressed-steel condenser. The line returns through the pintle swivel.
    x,y=214,-323
    body=B((262,201,355),(x,y,197),olive,27,0,5)
    bpy.context.view_layer.objects.active=body
    bpy.ops.object.modifier_apply(modifier=body.modifiers[0].name)
    bm=k.bmesh.new();bm.from_mesh(body.data)
    k.bmesh.ops.triangulate(bm,faces=bm.faces[:])
    k.bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=3,use_grid_fill=True)
    for p in bm.verts:
        q=p.co*1000
        if q.y<-69:
            p.co.y+=.021*math.exp(-((q.x+36)/53)**2-((q.z-54)/66)**2)
        if q.x<-90:p.co.x+=.014*math.exp(-((q.y-4)/52)**2-((q.z+64)/58)**2)
    bm.to_mesh(body.data);bm.free()
    for z in (25,334):B((268,209,17),(x,y,z),iron,6)
    B((282,222,23),(x,y,12),paint,5)
    for dx in (-91,91):
        B((28,211,365),(x+dx,y,191),rubber,5)
        B((38,13,54),(x+dx,y-108,284),tin,3)
        B((27,8,27),(x+dx,y-116,284),black,2)
        B((31,9,7),(x+dx,y-121,288),brass,1)
    for s in S:
        for a in S:B((155,9,11),(x,y+101*s,173),olive,3,.78*a)
    line([(211,y,368),(211,y,412),(237,y,426),(287,y,426),(309,y,410),(309,y,362)],11,iron)
    C(32,27,(145,y,383),black,'Z',24,2)
    C(36,15,(145,y,401),brass,'Z',10,2)
    C(18,37,(145,y,421),steel,'Z',16,1)
    line([(145,y,427),(127,-326,508),(61,-339,531),(-70,-309,449),(-143,-272,336),(-169,-190,365),(-172,-131,549),(-105,-73,663),(0,0,685)],13,rubber)
    # Split clamp reaches the pintle along the hose's radial line.
    B((156,27,24),(-110,-82,544),iron,4,.045).rotation_euler.z=.638
    C(16,39,(-58,-44,544),steel,'Z',12,1)
    stud((-58,-44,563),10)
    T(21,13,25,(-172,-130,550),brass,'Z',16,1)
    for z in (419,435):T(20,14,8,(145,y,z),brass,'Z',12)
def pedestal(kind):
    C(216,27,(0,0,13.5),iron,'Z',48,3)
    C(163,37,(0,0,37),paint,'Z',40,4);ring(12,189,27,12)
    k.cyl(.127,.53,(0,0,.313),olive,'Z',36,.005,r2=.075)
    for j in range(6):
        a=tau*j/6
        gusset=P([(95,41),(152,41),(152,68),(99,231),(85,244)],17,paint,3)
        gusset.rotation_euler.z=a
    for z,r,h,m in [(87,130,28,iron),(510,94,22,iron),(562,104,46,paint),(599,117,31,iron),(625,124,26,steel),(651,124,22,black),(679,81,46,iron)]:
        C(r,h,(0,0,z),m,'Z',40,2)
    if kind=='EmpWater':can()
def fork(kind):
    big=kind=='EmpRotary';span=213 if big else 145
    C(142,38,(0,0,711),paint,'Z',40,4)
    B((164,2*span+39,42),(0,0,742),iron,7)
    for s in S:
        y=span*s
        P([(-78,723),(76,723),(67,779),(49,951),(32,988),(-32,988),(-50,950),(-61,809)],32,paint,6,y)
        P([(-56,767),(47,767),(32,842),(16,909),(-21,909)],11,olive,3,y+18*s)
        for x in (-43,43):stud((x,y+20*s,752),10,'Y',s)
        for r,d,h,m in [(53,4,50,iron),(42,31,15,steel),(34,45,16,black)]:
            C(r,h,(0,y+d*s,950),m,'Y',28,2)
        stud((0,y+s*53,950),18,'Y',s)
    if kind=='EmpWater':
        line([(0,-56,684),(27,-131,681),(90,-198,728),(65,-229,855),(0,-224,950),(0,-184,950)],13,rubber)
        C(23,56,(0,-199,950),brass,'Y',12,1)
        T(26,15,8,(0,-224,950),iron,'Y',20)
    C(12,106,(-110,0,734),steel)
    C(32,13,(-163,0,734),black)
    T(68,59,16,(-170,0,734),iron)
    for a in (0,pi/3,-pi/3):
        B((10,12,130),(-170,0,734),iron,2).rotation_euler.x=a
    C(12,69,(-202,0,794),wood)
def handles(back,span):
    B((39,2*span+29,36),(back,0,-18),iron,6)
    for s in S:stud((back-20,span*.58*s,-18),8,'X',-1)
    C(33,78,(back+42,0,-17),blue)
    T(37,25,13,(back+35,0,-17),steel)
    for s in S:
        y=span*s
        B((24,30,154),(back,y,-18),blue,5)
        C(16,97,(back-26,y,-18),wood,'Z',24,3)
        for z in (-76,40):
            B((64,36,17),(back-12,y,z),iron,4)
            C(21,12,(back-26,y,z),black,'Z',20,1)
            stud((back-26,y,z+7),8)
    P([(back+12,0),(back-13,33),(back-42,46),(back-52,37),(back-47,25),(back-12,-13)],38,steel,3)
    B((29,53,13),(back-42,0,39),black,3,-.23)
def linkbelt(big):
    # Single load type throughout the strip, including the last visible link.
    f=1.4 if big else 1;start=122 if big else 71
    for j in range(17):
        a=j*pi/32
        y=start+f*146*sin(a);z=48-f*146*(1-cos(a))
        x=-280 if big else -256
        length=1.94 if big else 1
        def load(pr,m):
            L([(x+length*d,r*(1.63 if big else 1)) for d,r in pr],m,y,z,14)
        load([(0,0),(0,6),(1,6),(2,5),(3,5),(4,6),(42,5.8),(47,4),(51,4)],brass)
        load([(50,4),(57,3.9),(63,3.2),(71,0)],copper)
        for dx in (15,33):C(7.25*f,8*f,(x+dx*length,y,z),black,'X',12,0)
        B((14*length,16*f,2*f),(x+24*length,y+5*f*sin(a),z+5*f*cos(a)),iron,.5,0,1).rotation_euler.x=-a
def magazine(big):
    y=305 if big else 203
    B((216,151,267),(-211,y,-204),olive,12)
    for z in (-328,-88):B((223,159,17),(-211,y,z),iron,5)
    # Recessed feed mouth and rolled guide lips.
    w=161 if big else 106
    B((w,79,13),(-211,y,-66),black,2)
    for s in S:
        B((w+20,10,23),(-211,y+37*s,-58),blue,2)
        C(7,w+16,(-211,y+37*s,-46),steel)
        B((9,86,19),(-211+s*(w/2+4),y,-57),iron,2)
    B((119,10,55),(-211,y+76,-185),olive,2)
    for x in (-261,-161):stud((x,y+82,-185),6,'Y')
    for j in range(3):B((12,155,189),(-279+j*67,y,-204),olive,3)
    for x in (-298,-126):
        B((19,159,239),(x,y,-206),paint,3)
        B((18,y,21),(x,y/2,-112),iron,3)
        stud((x,y+80,-122),9,'Y')
    B((105,y*.52,10),(-213,y*.38,32),iron,2)
    for x in (-267,-158):B((8,y*.55,21),(x,y*.38,39),blue,2)

def jacket():
    L([(123,27),(123,77),(150,77),(164,72),(748,72),(758,76),(788,76),(788,25),(123,25)],paint,0,0,48)
    for x in (151,767):
        T(83,66,24,(x,0,0),iron,'X',40,2)
        for j in range(8):
            a=j*pi/4
            stud((x+(13 if x>500 else -13),sin(a)*69,cos(a)*69),6,'X',1 if x>500 else -1)
    rib=k.mat('Worn enamel','#4f5840',.61,.15,wear='#857d6d',wear_amt=.52,dirt_amt=.62,edge=.00126,scale=6,patina=.5,rust=.48)
    for j in range(17):
        T(76,69,11,(202+j*32,0,0),rib,'X',36,1.6)
    for x in (258,677):
        T(80,73,15,(x,0,0),blue,'X',36,1)
        B((22,32,14),(x,0,-81),iron,2)
        stud((x,0,-88),7,'Z',-1)
    B((422,15,9),(461,0,76),paint,2)
    for x in (176,734):T(75,70,7,(x,0,0),brass,'X',36,.8)
    C(26,33,(218,0,83),blue,'Z');C(29,15,(218,0,103),brass,'Z',10,1)
    B((48,9,10),(218,0,114),iron,2)
    for j in range(11):
        a=j*pi/10
        T(6,4,3,(218+6*j,-25-35*sin(a),105-39*j/10),brass,'Y' if j%2 else 'Z',12,0)
    C(9,27,(280,-30,61),blue,'Z',12,1)
    line([(218,-23,104),(237,-51,94),(254,-57,82),(279,-29,66)],2.2,iron)
    C(21,39,(252,-77,0),black,'Y')
    C(20,23,(252,-100,0),brass,'Y',10,1)
    line([(252,-108,0),(238,-163,-54),(199,-219,-82),(111,-243,-83),(51,-240,-36),(0,-224,0)],13,rubber)
    for y in (-119,-105):T(18,11,7,(252,y,-4),steel,'Y',16)
    C(15,34,(719,0,-80),brass,'Z',12,1)
    # Close the drain boss and reinforce the sill below the jacket.
    T(19,13,12,(719,0,-83),black,'Z',16)
    B((98,36,10),(176,0,-76),blue,2)
    for x in (138,208):stud((x,0,-81),7,'Z',-1)
    B((47,9,9),(719,0,-99),iron,2)
def rear_sight(x,h):
    B((78,54,13),(x,0,h-60),blue,3)
    for s in S:
        B((14,8,67),(x,s*19,h-25),black,2)
        C(9,9,(x,24*s,h-12),steel,'Y',12,.6)
    B((14,40,11),(x,0,h-15),iron,1.2)
    T(14,6,11,(x,0,h),blue,'X',32,1)
def post(x,h,z):
    P([(x-26,z),(x+26,z),(x+14,h-14),(x-9,h-14)],23,black,2)
    B((9,5,17),(x,0,h-8.5),steel,.8)
    for s in S:B((21,5,36),(x,s*15,h-8),iron,1)
def cooled(water):
    P([(-397,-70),(105,-70),(139,-52),(139,56),(112,72),(-344,72),(-403,47)],131,iron,7)
    for s in S:
        B((465,8,108),(-141,s*66,-3),blue,2)
        for z in (-56,51):
            B((473,9,12),(-144,69*s,z),black,1)
            for j in range(9):
                C(6,6,(-356+51*j,s*74,z),steel,'Y',12,1)
        B((171,11,55),(-277,73*s,-1),iron,3)
        for x in (-350,-204):stud((x,78*s,-1),8,'Y',s)
    C(33,281,(0,0,0),blue,'Y',24,2)
    B((385,137,23),(-131,0,78),blue,5)
    B((274,96,11),(-145,0,92),iron,4)
    for j in range(5):B((12,110,9),(-252+j*53,0,97),blue,2)
    C(16,158,(62,0,78),black,'Y')
    for s in S:stud((62,80*s,78),9,'Y',s)
    B((42,146,161),(-388,0,0),black,5)
    B((10,121,85),(-411,0,22),iron,3)
    for s in S:
        for z in (-45,48):stud((-414,s*47,z),8,'X',-1)
        B((42,13,94),(-389,s*74,0),blue,3)
        stud((-389,s*82,26),10,'Y',s)
    handles(-484,109)
    B((161,17,28),(-183,-82,0),black,3)
    C(11,90,(-119,-119,0),steel,'Y');C(17,49,(-119,-153,0),wood,'Y',24,3)
    rear_sight(-314,148)
    if water:
        jacket();post(763,148,65)
    else:
        perforated(118,735,45,8,13,13,blue)
        B((283,143,19),(-104,0,104),olive,4)
        for s in S:
            B((206,7,26),(-149,76*s,-33),olive,3)
        line([(79,21,2),(107,45,64),(132,48,83),(222,48,83)],8,iron)
        C(14,113,(181,48,83),wood)
        for x in (128,236):T(16,11,9,(x,48,83),iron)
        for j in range(6):B((12,127,6),(-208+42*j,0,115),olive,2)
        for s in S:stud((13,54*s,114),7)
        for j in range(5):T(49,40,7,(160+14*j,0,0),iron,'X',32,.8)
        C(18,498,(355,0,-54),black)
        B((29,43,65),(595,0,-38),blue,3)
        for x in (128,714):T(54,22,26,(x,0,0),iron,'X',36,2)
        post(711,148,40)
        T(38,18,31,(748,0,0),black)
    magazine(False)
def recoil(water):
    end=866 if water else 857
    L([(105,0),(105,19),(end-67,19),(end-56,24),(end-15,24),(end-9,21),(end,21),(end,6),(end-85,6),(end-85,0)],blue,0,0,40)
    for i in range(3):T(26,20,5,(end-46+i*10,0,0),steel if i==0 else iron)
def motor():
    C(147,553,(-124,0,0),olive,'X',48,5)
    for x in (-397,-344,-98,86,141):T(159,126,26,(x,0,0),iron,'X',40,2)
    C(113,128,(-443,0,0),blue,'X',36,4)
    for x in (-490,-467,-444,-421):T(120,111,8,(x,0,0),iron,'X',36,1)
    T(98,70,17,(-510,0,0),olive,'X',36,2)
    for i in range(8):stud((-520,81*sin(i*pi/4),81*cos(i*pi/4)),8,'X',-1)
    for j in range(9):T(60,53,8,(-254+j*20,-142,-59),blue,'X',24,1)
    C(31,39,(-304,-142,-59),black)
    stud((-326,-142,-59),17,'X',-1)
    for j in range(10):
        a=tau*j/10
        B((382,24,21),(-117,151*sin(a),151*cos(a)),blue,3).rotation_euler.x=-a
        stud((-406,129*sin(a),129*cos(a)),10,'X',-1)
    C(45,413,(0,0,0),black,'Y')
    B((155,14,56),(-218,-149,53),iron,3)
    for j in range(7):B((8,9,40),(-269+17*j,-157,53),black,1,.3)
    C(57,328,(-131,-142,-59),iron,'X',32,4)
    for x in (-278,-46):T(63,54,20,(x,-142,-59),steel,'X',24,1)
    for s in S:
        line([(-410,s*81,-32),(-393,s*181,-121),(-284,s*190,-166),(-172,s*131,-93)],12,rubber)
    B((141,129,39),(-209,109,19),blue,5)
    B((318,78,32),(-123,0,159),iron,4)
    rear_sight(-218,232);post(34,232,162)
    handles(-563,166);magazine(True)
def rotor():
    C(124,266,(238,0,0),blue,'X',48,4)
    for i in range(6):
        a=tau*i/6;y,z=85*sin(a),85*cos(a)
        L([(267,0),(267,26),(409,26),(424,19),(1124,19),(1135,24),(1215,24),(1222,21),(1222,7),(1155,7),(1155,0)],blue,y,z,32)
        for x in (438,779,1105,1204):T(27,18,12,(x,y,z),steel if x==1204 else iron,'X',20,1)
    for x in (350,748,1086):
        T(127,99,44,(x,0,0),iron,'X',48,3)
        T(131,121,9,(x,0,0),olive,'X',40,1)
        C(48,41,(x,0,0),black)
        for j in range(6):
            a=(j+.5)*tau/6
            B((33,21,89),(x,77*sin(a),77*cos(a)),iron,2).rotation_euler.x=-a
            stud((x+17,91*sin(a),91*cos(a)),7,'X')
def heavy(name):
    init();water=name=='EmpWater';big=name=='EmpRotary'
    mount=finish_group(name+'_Mount',pedestal,name)
    yoke=finish_group(name+'_Yoke',fork,name)
    gun=finish_group(name+'_Gun',motor if big else lambda:cooled(water))
    belt=finish_group(name+'_Belt',linkbelt,big)
    barrel=finish_group(name+'_Barrel',rotor if big else lambda:recoil(water))
    group=[mount,yoke,gun,belt,barrel]
    for a in group:print('PIECE',a.name,count(a),flush=True)
    deliver(group,name,95000 if water else 120000,[gun.name] if water else [])
    for a in (gun,belt,barrel):a.location.z=.95
    if os.path.isfile(os.path.join(k.EXPORT,'Emp_Cart','SM_Emp_Cart.fbx')):
        base=loadmesh('Emp_Cart');base.location.z=-.20;group.append(base)
    proof(group,name,(-68,0,953),366,True,-34)
    k.render(group,name+'_feed.jpg',yaw=139,pitch=24,focus=(-.16,.12,.91),focus_radius=.339,res=(1440,900) if FINAL else (576,360),samples=14 if FINAL else 3)
    print('DONE',name,flush=True)

if __name__=='__main__':
    for name in sys.argv[sys.argv.index('--')+1:]:
        if name in ('Emp_Cart','Emp_Rail'):tooling(name)
        elif name.startswith('Emp'):heavy(name)
