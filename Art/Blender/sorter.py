"""Sorter. Fixed machine with inlet at (-2,0,.75), seven -Y drops
at x=-1.23+i*.465, y=-1.17 and z=.435, reject return at +X.
The beacon lens is separate for an Unreal emissive material, same ground pivot.
Run -- --final for baked exports.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hopper import *
init()
from hopper import iron,yellow,paint,zinc,red,steel,rubber,dark,cream,oxide
def legend(word,x,y,z,size,m):
    data=bpy.data.curves.new('stamp','FONT');data.body=word;data.align_x='CENTER';data.align_y='CENTER';data.size=size
    data.extrude=.0009;data.resolution_u=3
    o=bpy.data.objects.new('stamp',data);bpy.context.collection.objects.link(o)
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o);obj=kit._obj('stamp',me,m);obj.rotation_euler.x=pi/2;obj.location=(x,y,z)
def louvre(x,y,z,w):
    B((w,.021,.187),(x,y,z),iron,.008)
    B((w-.027,.012,.155),(x,y-.011,z),dark)
    for k in range(5):B((w-.047,.043,.018),(x,y-.036,z-.066+k*.033),zinc,.003,(.4,0,0))
letter=mat('Silk screen','#fff3cd',.53,edge=.00025,dirt_amt=.18,wear_amt=.32)
stripe=mat('Signal enamel','#dea431',.56,.06,wear='#493e31',wear_amt=.96,edge=.003,streaks=.6,dirt_amt=.47)
weather(stripe,.563)
# Chamfered cap with curled drip edges, shadow gaps, backbone and bottom sill
poly([(-2,1.51),(-2,1.653),(-1.849,1.812),(1.85,1.812),(2,1.662),(2,1.51)],1.464,zinc,bevel=.016)
B((3.96,1.39,.205),(0,0,.399),iron,.018)
B((3.8,1.315,.497),(.08,0,1.283),paint,.019)
B((3.6,.824,.675),(.15,.14,.815),dark,.008)
B((3.86,1.38,.034),(0,0,.725),rubber)
for s in S:
    B((3.984,.074,.096),(0,s*.69,.316),iron,.006)
    B((3.94,.042,.181),(0,s*.746,1.62),stripe,.006)
    for t in S:
        B((.109,.082,.19),(t*1.946,s*.706,1.612),iron,.012)
        pin((t*1.948,s*.771,1.564),'Y',s,.012)
    B((3.716,.045,.049),(0,s*.701,1.808),iron)
    for j in range(19):pin((-1.89+j*.21,s*.769,1.64),'Y',s,.012)
    for x in [-1.81,0,1.81]:
        B((.236,.211,.217),(x,s*.557,.18),iron,.009)
        B((.311,.29,.09),(x,s*.557,.045),paint,.006)
        B((.25,.223,.056),(x,s*.557,.155),stripe)
        for t in S:pin((x+t*.129,s*.659,.09),r=.014)
    for t in S:
        B((.112,.137,1.274),(t*1.938,s*.65,.959),iron,.013)
        for z in [.407,.57,1.322,1.45]:pin((t*1.94,s*.72,z),'Y',s)
# Deep -X intake with hanging slats and heavy eyebrow
for s in S:
    B((.15,.144,.752),(-1.941,s*.497,1.051),zinc,.009)
    B((.025,.042,.632),(-2.019,s*.448,1.056),yellow)
    for z in [.782,1.306]:pin((-2.02,s*.52,z),'X',-1,.017)
B((.17,1.252,.218),(-1.948,0,1.446),iron,.014)
B((.135,1.158,.087),(-2.037,0,1.341),yellow,.007)
B((.15,1.33,.23),(-1.925,0,.605),zinc,.008)
B((.27,1.224,.08),(-2.03,0,1.452),paint,.012,(0,-.31,0))
rng=random.Random(15)
for i in range(11):
    y=(i-5)*.078
    x=-1.995+.014*(i%2)
    z=.856+rng.uniform(-.03,.037)
    curl=rng.uniform(-.045,.071)
    rings=[]
    for u in [0,.33,.61,.82,1]:
        rings.append([(x+curl*u*u+dx,y+dy+.008*u*sin(i),1.33+(z-1.33)*u+.015*u*(dy>0)) for dx,dy in [(-.007,-.039),(.007,-.039),(.007,.039),(-.007,.039)]])
    strip=shell(rings,rubber,.001,False)
    bm=bmesh.new();bm.from_mesh(strip.data);bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=4);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(strip.data);bm.free()
    pin((-2.106,y,1.346),'X',-1,.01)
# Service side and rear access
for i in range(4):
    x=-1.39+.924*i
    B((.905,.057,1.124),(x,.679,.942),zinc,.013)
    B((.789,.032,.909),(x,.714,.931),paint,.018)
    for z in [.618,1.28]:
        C(.023,.127,(x-.398,.747,z),steel)
        B((.12,.025,.089),(x-.362,.738,z),iron)
        pin((x+.327,.733,z),'Y',1)
    pipe([(x+.29,.73,.85),(x+.29,.81,.879),(x+.29,.81,1.03),(x+.29,.73,1.06)],.014,iron)
# Pressed cover panels, lifting eyes and barrel hinges
for x in [-.924,.314,1.35]:
    w=.85 if x==1.35 else 1.118
    B((w,1.115,.026),(x,0,1.817),iron,.011)
    B((w-.045,1.074,.034),(x,0,1.839),paint,.014)
    for j in range(4):
        B((w-.189,.053,.028),(x,-.31+j*.21,1.86),zinc,.013,seg=2)
    for s in S:
        for t in S:pin((x+s*(w/2-.064),t*.48,1.856),r=.015)
        C(.024,.149,(x+s*w*.31,.54,1.847),iron,'X')
# Isolation switches and flexible conduit
B((.442,.09,1.128),(-1.684,-.668,.941),zinc,.009)
B((.403,.183,.563),(-1.715,-.808,1.159),iron,.019)
B((.385,.04,.538),(-1.715,-.914,1.159),paint,.011)
for z in [1.01,1.33]:
    C(.02,.104,(-1.913,-.931,z),steel)
    B((.081,.022,.069),(-1.878,-.935,z),iron)
    pin((-1.56,-.936,z),'Y',-1,.011)
B((.23,.023,.11),(-1.716,-.943,1.311),dark)
B((.207,.009,.082),(-1.716,-.959,1.311),cream)
for j in range(11):
    B((.004,.004,.018 if j%5 else .032),(-1.798+j*.0164,-.966,1.331),iron,0)
beam((-1.716,-.967,1.281),(-1.686,-.967,1.33),.006,red)
for j,m in enumerate([lib('tipgreen'),yellow,red]):
    x=-1.818+j*.101
    C(.033,.027,(x,-.95,1.184),dark,'Y')
    C(.023,.019,(x,-.974,1.184),m,'Y')
C(.072,.027,(-1.712,-.946,1.018),yellow,'Y',32)
C(.033,.071,(-1.712,-.983,1.018),dark,'Y')
C(.054,.033,(-1.712,-1.026,1.018),red,'Y',32,.007)
for j in range(3):
    x=-1.811+j*.091
    C(.033,.073,(x,-.844,.862),steel,'Z',8)
    pipe([(x,-.844,.853),(x,-.85,.721),(-1.84+.044*j,-.815,.55-j*.043),(-1.954,-.777,.562-j*.056),(-1.954,-.704,.562-j*.056)],.017,rubber)
    for z in [.791,.82]:C(.023,.013,(x,-.846,z),dark)
# Seven removable, open-bottom spouts and recessed outlet boxes
for i,label in enumerate(['9 MM','5.56','12 GA','7.62','.50','40 MM','RAIL']):
    x=-1.23+i*.465
    B((.454,.076,.442),(x,-.686,1.278),paint,.009)
    B((.441,.041,.635),(x,-.33,.75),rubber)
    B((.317,.023,.106),(x,-.733,1.144),iron,.006)
    legend(label,x,-.748,1.143,.078,letter)
    for s in S:
        pin((x+s*.139,-.746,1.146),'Y',-1,.008)
        B((.029,.38,.595),(x+s*.213,-.53,.779),iron)
        poly([(-.699,.531),(-.699,1.015),(-1.177,.692),(-1.139,.432),(-.979,.432)],.021,zinc,'YZ',(x+s*.204,0,0),.004,2)
        beam((x+s*.204,-.71,1.02),(x+s*.204,-1.177,.693),.024,steel)
        pin((x+s*.205,-.724,1.099),'Y',-1,.011)
    B((.393,.465,.023),(x,-.788,.577),iron,.002,(.589,0,0))
    B((.422,.025,.216),(x,-1.156,.562),paint,.005,(.142,0,0))
    B((.44,.044,.032),(x,-1.175,.677),iron)
    for s in S:pin((x+s*.17,-1.177,.61),'Y',-1,.012)
    for s in S:
        beam((x+s*.163,-.685,.33),(x+s*.163,-1.094,.448),.041,iron)
        B((.069,.032,.089),(x+s*.163,-.724,.338),zinc)
        pin((x+s*.163,-.741,.322),'Y',-1,.013)
    if i%2==1:louvre(x,-.738,1.362,.345)
    else:
        for s in S:
            C(.015,.087,(x+s*.152,-.746,1.458),steel,'X')
            B((.064,.027,.055),(x+s*.152,-.745,1.425),iron)
        pipe([(x-.075,-.724,1.315),(x-.058,-.771,1.315),(x+.058,-.771,1.315),(x+.075,-.724,1.315)],.011,iron)
# Reject on downstream end
B((.092,1.336,.577),(1.933,0,1.233),paint,.01)
for s in S:
    B((.075,.389,.546),(1.947,s*.465,.681),zinc)
    poly([(1.88,.91),(2.263,.659),(2.24,.451),(1.88,.61)],.028,iron,loc=(0,s*.253,0))
B((.432,.493,.028),(2.051,0,.547),zinc,.003,(0,.43,0))
for x in [-1.68,1.714]:
    for y in [-.327,.34]:
        B((.142,.071,.02),(x,y,1.818),iron)
        tube(.055,.029,.029,(x,y,1.861),zinc,'Y',24)
# Amber ribbed lens
X,Y=-1.661,-.521
pipe([(X,Y,1.928),(-1.768,Y+.014,1.873),(-1.804,-.336,1.848),(-1.799,.063,1.849),(-1.808,.188,1.798)],.014,rubber)
for y in [-.194,.036]:B((.057,.034,.042),(-1.803,y,1.835),steel)
C(.123,.047,(X,Y,1.836),dark)
C(.051,.122,(X,Y,1.903),iron)
C(.105,.068,(X,Y,1.986),zinc)
amber=mat('Amber','#ff660c',.24,.19,wear_amt=.12,dirt_amt=.17,edge=.002)
lens=pack('Sorter_Beacon',[lathe([(0,2.007),(.088,2.007)]+[(.087+(i%2)*.003,2.013+i*.007) for i in range(17)]+[(.083,2.148),(.061,2.164),(0,2.168)],amber,36,loc=(X,Y,0))])
for a in [0,pi/2]:
    dx,dy=.098*cos(a),.098*sin(a)
    pipe([(X-dx,Y-dy,2.005),(X-dx,Y-dy,2.154),(X-dx*.68,Y-dy*.68,2.189),(X+dx*.68,Y+dy*.68,2.189),(X+dx,Y+dy,2.154),(X+dx,Y+dy,2.005)],.005,iron)
body=pack('Sorter')
output([body,lens],'sorter',dict(yaw=34,pitch=17,fill=1.01),dict(yaw=34,pitch=13,focus=(-1.673,-.616,1.048),focus_radius=.727),['Sorter'])




# Render reviews (full view and detail)
# 1. Detached beacon, dark fascia and plain lid. Located lens on mast, spaced fascia out and fitted ribbed covers.
# 2. Low-contrast tags, rigid curtains and no beacon feed. Brightened lettering, curved slats and routed conduit.
# 3. Unprotected lens, unsupported outlet fronts and obscured first tag. Added cage, braces and a clearer camera angle.
