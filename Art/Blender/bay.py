"""Stockpile bay. +X open front, head of chute at x=.87, lip at
(1.46,0,.79). Sign faces +X at (-.778,0,2.151). Origin centered on
foundation footprint. No rounds or heap included. Use -- --final.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hopper import *
init()
from hopper import paint,iron,dark,steel,oxide,yellow,zinc
rock=mat('Form concrete','#989086',.89,wear='#c0baaa',wear_metal=0,wear_rough=.94,wear_amt=.99,dirt='#423f34',dirt_amt=.83,var=.23,bump=.53,edge=.022,streaks=.89,patina=.46,scratch=.085)
enamel=mat('Enamel','#eee4c5',.42,wear='#6b503c',wear_amt=.52,edge=.003,dirt_amt=.4,var=.06)
band=mat('Curb','#d2992a',.62,wear='#4b4236',wear_amt=1,edge=.004)
weather(band,.548)
# Plinth and dry joint between precast members
B((2.124,2.44,.139),(0,0,.0695),rock,.022,seg=2)
B((2.085,2.398,.566),(-.014,0,.427),rock,.019)
B((2.108,2.41,.044),(-.008,0,.719),iron,.008)
profile=[(-1.064,.739),(1.052,.739),(1.052,1.34),(.925,1.469),(-.457,2.074),(-.566,2.39),(-.677,2.48),(-1.064,2.48)]
B((.202,2.038,1.725),(-.966,0,1.599),rock,.025,seg=2)
B((.237,2.49,.072),(-.967,0,2.474),iron,.012)
for s in S:
    y=1.125*s
    poly(profile,.219,rock,loc=(0,y,0),bevel=.022,seg=2)
    for x,z,x1,z1 in [(-.934,2.47,-.665,2.47),(-.665,2.47,-.57,2.378),(-.57,2.378,-.462,2.068),(-.462,2.068,.924,1.462),(.924,1.462,1.052,1.334)]:
        beam((x,y,z),(x1,y,z1),.254,iron,.054,.007)
    # Embedded channel posts, bearing plates and anchor tabs
    for x,H in [(-.953,2.48),(-.381,2.026),(.289,1.746),(.946,1.43)]:
        B((.12,.042,H-.188),(x,1.235*s,H/2+.084),iron,.006)
        for t in S:B((.018,.055,H-.189),(x+t*.053,1.242*s,H/2+.084),zinc,.003)
        B((.183,.072,.194),(x,1.221*s,.226),iron,.008)
        for z in [.22,.627,.806,H-.116]:pin((x,s*1.259,z),'Y',s,.017)
        B((.177,.056,.154),(x,1.241*s,.72),paint)
    B((.048,.24,1.179),(1.061,y,.751),iron,.009)
    for z in [.228,.392,.56,.928,1.272]:
        for t in S:pin((1.087,y+t*.078,z),'X',1,.015)
    B((.032,.25,.164),(1.093,y,.727),band)
    for j in range(3):
        y0=y-.118+j*.084
        poly([(y0,.652),(y0+.035,.652),(y0+.072,.803),(y0+.037,.803)],.002,iron,'YZ',(1.11,0,0),.0004,1)
    # Galvanized skirting around low retaining cheeks
    B((.193,.666,.303),(.916,s*.682,.994),rock,.019)
    B((.224,.674,.054),(.907,s*.682,1.142),iron,.006)
    B((.048,.712,.131),(1.025,s*.682,.872),zinc)
    for y1 in [.408,.585,.774,.945]:pin((1.05,y1*s,.874),'X',1)
    B((1.699,.047,.207),(-.012,s*1.003,1.137),zinc,.004)
    for x in [-.74,-.222,.267,.739]:pin((x,s*.978,1.154),'Y',-s,.015)
# Sloping liner and converging fillets
poly([(-.881,.74),(.96,.74),(.96,.876),(-.881,1.104)],2.025,rock,bevel=.008)
B((1.825,2.004,.035),(.039,0,1.008),zinc,.005,(0,.123,0))
for s in S:
    poly([(.333*s,.888),(1.012*s,.891),(1.012*s,1.212)],1.747,zinc,'YZ',(-.01,0,.097),.009,2,(0,.123,0))
    beam((-.845,1*s,1.452),(.912,1*s,1.233),.048,iron)
    B((.063,.071,.445),(-.835,.935*s,1.228),iron)
    B((.056,.096,1.33),(-.839,.954*s,1.761),iron,.006)
    for z in [1.5,1.81,2.14,2.362]:pin((-.811,.955*s,z),'X',1,.018)
# Cast tie cones with a recessed center and shuttering joints
pore=mat('Tie pocket','#625e55',.94,wear_metal=0,wear_amt=.47,edge=.002)
def tie(p,axis,side):
    a=Vector((side,0,0) if axis=='X' else (0,side,0))
    C(.026,.005,p,pore,axis,14,.0008)
    C(.013,.004,Vector(p)+a*.002,dark,axis,12,0)
for s in S:
    for x in [-.727,-.131,.059,.638]:
        for z in [.414,.961,1.352]:
            tie((x,s*(1.234 if z>.7 else 1.198),z),'Y',s)
    for z in [1.564,1.912]:
        for x in [-.705,-.373]:
            tie((x,s*1.016,z),'Y',-s)
    for z in [.268,.55]:
        for y in [.571,.887]:tie((1.029,y*s,z),'X',1)
for z in [1.398,1.811,2.369]:
    for y in [-.768,-.316,.316,.768]:tie((-.865,y,z),'X',1)
for z in [1.608,1.882]:
    B((.004,1.91,.006),(-.864,0,z),pore,0)
# Empty replaceable enamel board
for y in [-.493,.493]:B((.056,.059,.488),(-.85,y,2.146),iron)
B((.034,1.361,.396),(-.806,0,2.151),iron,.016,seg=2)
B((.014,1.322,.358),(-.785,0,2.151),enamel,.006,seg=2)
for s in S:
    for t in S:pin((-.778,s*.617,2.151+t*.141),'X',1,.013)
# Open draw-off throat with sacrificial wear bars and underbraces
B((.69,.692,.031),(1.123,0,.845),iron,.004,(0,.151,0))
for s in S:
    poly([(.78,.867),(.78,1.168),(1.171,1.109),(1.456,.946),(1.456,.775)],.032,paint,loc=(0,s*.332,0),bevel=.006,seg=2)
    beam((.813,s*.332,1.17),(1.171,s*.332,1.109),.036,iron)
    beam((1.171,s*.332,1.109),(1.456,s*.332,.946),.036,iron)
    beam((1.015,s*.298,.39),(1.404,s*.298,.789),.062,iron)
    B((.047,.136,.235),(1.042,s*.298,.435),zinc)
    for z in [.357,.509]:pin((1.067,s*.298,z),'X',1)
    for z in [.472,.635]:
        B((.038,.049,.058),(1.048,s*.528,z),zinc)
    for x in [1.093,1.249,1.392]:pin((x,s*.348,1.013-.216*(x-.86)),'Y',s,.014)
    pipe([(1.052,s*.528,.472),(1.116,s*.528,.485),(1.122,s*.528,.612),(1.052,s*.528,.635)],.014,steel)
    for x in [-.35,.048,.455,.839]:
        pin((x,1.121*s,1.895-.438*x),'Z',1,.016)
    for y in [.423,.924]:
        pin((.921,s*y,1.169),r=.016)
    for z in [.287,.547]:
        B((.049,.092,.082),(1.047,s*.297,z),iron)
        pin((1.074,s*.297,z),'X',1,.014)
# Hairline shrinkage cracks taper into the slab
rng=random.Random(388)
def fracture(x,y,z,dy,dz,steps,depth=0):
    for j in range(steps):
        a,b=y+dy+rng.uniform(-.013,.013),z+dz+rng.uniform(-.01,.01)
        width=.0037*(1-j/steps)*(1 if depth==0 else .44)
        poly([(y-width,z),(y+width,z),(a+width*.94,b),(a-width*.94,b)],.001,pore,'YZ',(x,0,0),0)
        if j==4 and depth==0:fracture(x,a,b,-.017,dz*.82,5,1)
        y,z=a,b
fracture(1.029,-.855,.68,.012,-.026,13)
fracture(1.029,.813,.677,-.009,-.024,8)
fracture(-.864,.566,1.968,.008,-.029,14)
# Slotted keeper and wear strip protect the vulnerable drop lip
B((.044,.631,.022),(1.445,0,.803),steel,.004,(0,.151,0))
for y in [-.256,-.127,0,.127,.256]:
    C(.009,.003,(1.447,y,.815),dark,'Z',10,0)
for y in [-1.126,1.126]:
    B((.053,.238,.117),(1.075,y,.155),zinc,.007)
    for s in S:pin((1.102,y+s*.078,.152),'X',1,.014)
# Burnished loading scars in the fall line
for i in range(53):
    x,y=rng.uniform(-.75,.66),rng.uniform(-.319,.319)
    w=rng.uniform(.0008,.003)
    L=rng.uniform(.027,.183)
    poly([(0,-w),(.3*L,w),(L,.4*w),(.61*L,-w)],.0006,steel if i%3 else iron,'XY',(x,y,1.026-.12362*(x-.039)),0,1,(0,.123,0))
body=pack('Bay')
output([body],'bay',dict(yaw=-52,pitch=24,fill=1.015),dict(yaw=-58,pitch=16,focus=(.953,-.226,.917),focus_radius=.634))




# Render reviews (full view and detail)
# 1. Liner looked uniformly orange, cast faces too smooth and posts unmarked. Lifted liner, added tie pockets and striped guards.
# 2. Loose-looking tabs, plain slab and bare cap rails. Installed grab loops, added cracks and tied down caps.
# 3. Weak edge at outlet, exposed post bases and clean liner. Fitted a wear strip, shoes and loading scars.
