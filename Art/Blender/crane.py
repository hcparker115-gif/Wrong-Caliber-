"""Reclaim crane. Z slew bearing 4.2 m above rail datum. Trolley rail at 7.5.
Cable top origin, 1 m down. GrabTop suspension datum. Coaxial Y jaw pins 0.68 below.
Run with -- --final. Distances and animation setup in Docs/PARTS-2.md."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parts2 import *
import hopper as h
from hopper import B,C,beam,pack,pin,S,rect,shell
from math import sin,cos,pi,tau
h.init()
from hopper import steel,iron,dark,paint,yellow,rubber,oxide,cream,zinc
amber=k.mat('Ochre enamel','#b77c23',.57,.13,wear='#66452c',wear_amt=.92,edge=.014,rust=.85,streaks=.81,var=.2,dirt_amt=.75)
h.weather(amber,.564)
glass=k.mat('Wire glass','#263538',.21,.44,wear='#6c7772',wear_metal=.4,wear_amt=.14,streaks=1,patina=.28,dirt_amt=.72,edge=.007)
# Keep reflections and rain grime on the panes without painted edge chipping.
nt=glass.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
tone=nt.nodes.new('ShaderNodeMixRGB');tone.inputs[0].default_value=.9
tone.inputs[2].default_value=k._hex('#233538')
nt.links.new(nt.nodes['BC'].inputs[0].links[0].from_socket,tone.inputs[1])
for inp in [nt.nodes['BC'].inputs[0],bs.inputs['Base Color']]:nt.links.new(tone.outputs[0],inp)
for inp in [nt.nodes['R'].inputs[0],bs.inputs['Roughness']]:
    v=nt.nodes.new('ShaderNodeValue');v.outputs[0].default_value=.25;nt.links.new(v.outputs[0],inp)
lens=k.mat('Lamp reflector','#ffe4a2',.23,.21,wear='#cdc689',wear_amt=.14)
rope=k.mat('Greased cable','#433e37',.46,.72,wear='#97836b',brushed=.65,scale=3,edge=.001)
def rod(a,b,r,m=iron,n=10):
    d=V(b)-V(a);o=C(r,d.length,(V(a)+V(b))*.5,m,'Z',n,0)
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return o
def plate(pts,y,d,m,b=.006):return k.poly(pts,d,m,loc=(0,y,0),bevel=b,seg=1)
def stripes(x,y,z,n,w,height):
    B((n*w+.07,.021,height+.045),(x,y,z),dark,.005)
    for j in range(n):
        a=x-n*w/2+j*w
        plate([(a,z-height/2),(a+w*.48,z-height/2),(a+w,z+height/2),(a+w*.52,z+height/2)],y+math.copysign(.015,y),.011,amber,0)
def rail(x1,x2,y,z):
    n=math.ceil((x2-x1)/1.26)
    for i in range(n+1):
        x=x1+(x2-x1)*i/n
        rod((x,y,z),(x,y,z+.93),.023,amber)
        B((.106,.088,.084),(x,y,z+.025),iron)
    for t in (.47,.93):rod((x1,y,z+t),(x2,y,z+t),.022,amber)
def wheel(x,y,z,r,sg):
    k.lathe([(0,-.091),(.79*r,-.091),(.87*r,-.074),(r,-.074),(r,-.048),(.91*r,-.043),(.91*r,.044),(r,.05),(r,.074),(.71*r,.074),(.65*r,.043),(.43*r,.043),(.39*r,.092),(0,.092)],iron,24,'Y',(x,y,z))
    C(r*.32,.226,(x,y,z),steel,'Y',16,0)
    pin((x,y+sg*.116,z),'Y',sg,r*.17)
def base():
    # Bolted short track, wheel equalizers and tapered four-leg portal
    for s in S:
        y=s*.96
        for w,d,z,m in [(.25,.044,.022,oxide),(.069,.105,.089,iron),(.129,.05,.159,steel)]:
            B((4.45,w,d),(0,y,z),m,.008)
        for j in range(9):
            x=-2+j*.5
            for t in S:
                B((.102,.104,.039),(x,y+t*.112,.05),iron)
                pin((x,y+t*.127,.07),r=.019,washer=False)
        B((3.37,.27,.29),(0,y,.65),paint,.014)
        for t in S:
            x=t*1.18
            for u in S:wheel(x+u*.237,y,.389,.225,s)
            plate([(x-.47,.338),(x+.47,.338),(x+.47,.526),(x+.29,.69),(x-.29,.69),(x-.47,.526)],y+s*.149,.072,iron)
            for u in S:pin((x+u*.237,y+s*.189,.393),'Y',s,.049)
            stripes(x,y+s*.145,.688,4,.183,.144)
            B((.49,.406,.088),(x,y,.816),oxide,.008)
            beam((x,y,.83),(t*.59,s*.59,3.79),.307,paint,.31,.012)
            for z,f in [(.98,.95),(3.48,.1)]:
                B((.408,.415,.15),(t*(.59+.59*f),s*(.59+.37*f),z),iron,.009)
            beam((x,y,1.13),(-t*.62,s*.62,3.46),.085,iron,.112)
            beam((x,y,1.11),(t*.62,-s*.62,3.46),.092,iron,.077)
            B((.19,.29,.31),(t*2.09,y,.328),amber,.011)
            C(.097,.126,(t*1.967,y,.369),rubber,'X',16)
        B((.214,2,.218),(1.18*s,0,.694),iron,.007)
        B((2.12,.196,.2),(0,s*.708,3.695),iron)
        B((.196,1.43,.2),(s*.81,0,3.695),iron)
    B((2.36,2.38,.118),(0,0,3.824),paint,.014)
    for r,z,d,m in [(1.05,3.914,.079,iron),(.968,3.98,.078,amber),(.898,4.045,.075,dark),(.978,4.107,.062,iron),(.86,4.164,.072,steel)]:
        C(r,d,(0,0,z),m,'Z',64,.004)
    for i in range(44):
        a=i*tau/44
        B((.084,.068,.103),(.926*cos(a),.926*sin(a),4.046),oxide,.002,(0,0,a))
        if i%2==0:pin((1.011*cos(a),1.011*sin(a),3.955),r=.022)
    for y in (-.25,.25):
        B((.05,.055,3.54),(-1.335,y,2.088),iron)
        for z,x in [(.83,-1.14),(3.79,-1.04)]:beam((-1.335,y,z),(x,y,z),.051,iron)
    for i in range(13):C(.021,.51,(-1.335,0,.391+.275*i),amber,'Y',10,0)
    for s in S:
        for t in S:
            x=t*1.18;y=s*.96
            for u in S:
                pin((x+.193*u,y+s*.15,.862),r=.025)
                pin((x+.176*u,y+s*.193,.568),'Y',s,.021)
            B((.38,.056,.085),(x,y+s*.192,.727),amber,.008)
        B((1.87,.081,.111),(0,s*.855,1.769),iron,.006)
        for t in S:beam((t*.905,s*.83,1.732),(t*.46,s*.96,.777),.082,oxide)
    B((.639,.302,.597),(-.36,-1.004,1.233),paint,.019)
    B((.599,.052,.55),(-.36,-1.17,1.23),iron,.012)
    for z in (1.31,1.36,1.41):B((.402,.04,.026),(-.38,-1.21,z),dark)
    for x in (-.561,-.421):C(.038,.061,(x,-1.217,1.125),amber,'Y',16)
    k.pipe([(-.081,-1.021,1.14),(.089,-1.08,.921),(.782,-.991,.918),(1.123,-1.048,1.128),(.703,-.742,3.57)],.026,rubber)
    return pack('Crane_Base')
def jib():
    C(.978,.17,(0,0,4.285),iron,'Z',56,.009)
    B((4.026,2.31,.187),(-.846,0,4.414),paint,.017)
    for s in S:
        B((4.064,.105,.185),(-.84,s*1.158,4.381),iron,.007)
        rail(-2.81,-.53 if s<0 else 1.065,s*1.154,4.505)
        for t in S:
            beam((t*.89,s*.47,4.51),(t*.39,s*.39,8.44),.144,paint,.16,.009)
            beam((t*.87,s*.46,4.58),(-t*.5,s*.39,7.41),.084,iron)
            beam((t*.29,s*.34,8.38),(-.31,s*.173,9.54),.11,amber)
        beam((-.94,s*.437,5.93),(.87,s*.437,5.93),.115,iron)
        for x in (-2.69,4.17,8.94):
            end=(x,s*.357,5.77 if x<0 else 8.43)
            rod((-.31,s*.173,9.54),end,.021,dark)
            rod(end,V(end).lerp(V((-.31,s*.173,9.54)),.105),.036,steel)
        # Bridge girder with rail lip below the Warren lattice
        for z,w,d,m in [(7.52,.197,.053,steel),(7.61,.068,.164,iron),(7.708,.141,.069,amber),(8.399,.109,.116,amber)]:
            B((9.75,w,d),(4.173,s*.359,z),m,.006)
        for i in range(14):
            x=-.673+i*.69
            beam((x,s*.359,7.72 if i%2==0 else 8.398),(x+.69,s*.359,8.398 if i%2==0 else 7.72),.074,amber,.085)
            for z in (7.73,8.39):
                B((.205,.029,.122),(x,s*.418,z),paint,.005)
                pin((x,s*.435,z),'Y',s,.023,washer=False)
            if i%2==0:
                B((.073,.754,.085),(x,0,7.72),iron)
                beam((x,-.36,8.395),(x+.69,.36,8.395),.063,iron)
        B((.131,.135,.978),(8.968,s*.359,7.976),amber,.006)
        B((.12,.241,.18),(8.94,s*.359,7.475),oxide)
    C(.091,.83,(-.31,0,9.54),steel,'Y',20)
    B((.17,.89,.15),(8.967,0,8.33),iron)
    # Counterweight stack and two tie-down irons
    for j in range(4):
        B((1.098,1.94,.288),(-2.239,0,4.68+j*.302),k.lib('concrete',.012),.031,seg=2)
    for y in (-.61,.61):
        B((1.24,.109,.098),(-2.239,y,5.764),oxide)
        for x in (-2.814,-1.654):B((.1,.109,1.26),(x,y,5.121),iron)
    # Sloping cab front, continuous rubber reveals and opening quarter-lights
    B((1.66,1.314,.14),(.31,-1.049,4.576),iron,.015)
    outline=[(-.425,4.626),(.91,4.626),(1.132,5.238),(1.124,5.397),(-.425,5.397)]
    plate(outline,-1.071,1.13,amber,.019)
    B((1.784,1.306,.12),(.365,-1.066,6.632),amber,.026,seg=2)
    for y in (-1.617,-.523):
        plate([(-.413,5.354),(1.127,5.354),(1.06,6.593),(-.413,6.593)],y,.041,dark)
        for x,w in [(-.061,.579),(.672,.702)]:
            B((w,.053,1.041),(x,y,5.988),glass,.012)
        for x in (-.406,.261,1.067):B((.056,.09,1.237),(x,y,5.969),paint,.005)
        B((1.52,.089,.068),(.328,y,5.389),iron)
    for x in (-.414,1.076):
        B((.056,1.089,1.21),(x,-1.072,5.982),dark)
        B((.068,.995,1.077),(x,-1.072,5.982),glass)
        B((.079,.057,1.199),(x,-1.072,5.984),iron)
    for j in range(6):B((.382,.035,.032),(-.084,-1.65,4.807+j*.06),iron,.005,(-.25,0,0))
    stripes(.697,-1.645,4.966,4,.143,.224)
    B((.493,.654,.049),(1.15,-1.076,6.582),iron,.007,(0,.145,0))
    rod((1.01,-1.075,6.66),(1.01,-1.075,6.88),.037)
    for r,l,x,m in [(.133,.196,1.085,iron),(.15,.054,1.19,amber),(.116,.018,1.222,lens)]:C(r,l,(x,-1.075,6.88),m,'X',24,.004)
    # Washer arm on the windscreen, door hinges, latch, rain gutter and lamp cage
    rod((1.13,-1.5,5.44),(1.14,-1.18,6.16),.014,dark)
    rod((1.15,-1.41,5.78),(1.15,-.969,6.38),.02,rubber)
    for z in (4.89,5.28,6.27):C(.026,.127,(-.39,-1.68,z),steel,'Z',12,0)
    k.pipe([(.113,-1.647,5.25),(.113,-1.735,5.25),(-.093,-1.735,5.25),(-.093,-1.647,5.25)],.015,steel)
    B((1.77,.047,.051),(.365,-1.723,6.603),iron)
    for i in range(-2,3):
        t=.043*i;z=math.sqrt(.124**2-t*t)
        rod((1.239,-1.075+t,6.88-z),(1.239,-1.075+t,6.88+z),.006,iron)
    for x in (-.33,.237,.985):
        for z in (4.697,5.33):pin((x,-1.642,z),'Y',-1,.016)
    # Inventory numerals in chipped paint, built from straight stencil strokes.
    B((1.298,.065,.452),(1.392,-.435,8.079),iron,.013)
    for x,strokes in [(1.183,'abcdef'),(1.565,'abc')]:
        for key,dx,dz,w,d in [('a',0,.15,.205,.047),('b',.079,.077,.047,.136),('c',.079,-.077,.047,.136),('d',0,-.15,.205,.047),('e',-.079,-.077,.047,.136),('f',-.079,.077,.047,.136)]:
            if key in strokes:B((w,.009,d),(x+dx,-.472,8.079+dz),cream,0)
    for x in (.821,1.961):
        for z in (7.92,8.24):pin((x,-.468,z),'Y',-1,.017,washer=False)
    # Suspended conduit feeding the roof light, routed along the rear post.
    k.pipe([(-1.15,-.677,5.109),(-.667,-.783,5.31),(-.511,-.717,6.332),(-.33,-.852,6.713),(-.224,-.852,6.714),(.389,-.852,6.714),(.742,-.853,6.715),(1.02,-1.075,6.833)],.017,rubber)
    for x in (-.22,.39,.74):B((.047,.118,.077),(x,-.851,6.71),iron)
    for s in S:
        for z in (4.306,4.44):
            for i in range(10):pin((-2.632+i*.377,s*1.211,z),'Y',s,.018,washer=False)
        for x in (-2.812,-1.656):
            for z in (4.73,5.18,5.59):pin((x,s*.668,z),'Y',s,.027)
    # Drive group on service deck
    B((.74,1.49,.683),(-1.205,0,4.858),paint,.036,seg=2)
    for i in range(9):B((.51,.03,.027),(-1.207,-.75,4.689+i*.049),dark)
    return pack('Crane_Jib',pivot=(0,0,4.2))
def trolley():
    for s in S:
        for x in (-.319,.319):
            wheel(x,s*.463,.157,.122,s)
            B((.126,.186,.38),(x,s*.564,.008),paint,.01)
            pin((x,s*.655,.157),'Y',s,.046)
        B((1.034,.132,.226),(0,s*.56,-.139),amber,.015)
        stripes(0,s*.631,-.14,5,.181,.146)
        B((.182,1.021,.141),(s*.343,0,-.176),iron)
        C(.167,.08,(0,s*.401,-.277),iron,'Y',24,.005)
        pin((0,s*.446,-.277),'Y',s,.059)
        C(.038,.117,(0,s*.18,-.456),iron,'Z',12,0)
    C(.141,.808,(0,0,-.277),dark,'Y',24,.005)
    for i in range(15):C(.15,.022,(0,-.315+.045*i,-.277),rope,'Y',16,0)
    B((.44,.671,.066),(0,0,-.421),paint,.009)
    C(.094,.567,(.331,0,-.308),paint,'Y',16,.004)
    for j in range(8):C(.105,.019,(.331,-.202+j*.057,-.308),iron,'Y',14,0)
    for s in S:
        for x in (-.462,0,.462):pin((x,.655*s,-.141),'Y',s,.017,washer=False)
        C(.056,.048,(0,s*.18,-.479),steel,'Z',12,0)
    for y in (-.342,.342):
        B((.269,.091,.262),(.288,y,-.261),iron,.016)
        C(.088,.103,(.327,y,-.305),amber,'Y',16,0)
    return pack('Crane_Trolley')
def grab():
    # Suspended equalizer, sheaves, hydraulic manifold and through-pin
    for s in S:
        C(.055,.14,(0,s*.18,-.048),steel,'Z',16,.003)
        for z in (-.012,-.068):C(.068,.024,(0,s*.18,z),dark,'Z',12,0)
        C(.139,.093,(0,s*.186,-.178),iron,'Y',28,.004)
        plate([(-.228,-.124),(-.199,-.311),(-.102,-.387),(.102,-.387),(.199,-.311),(.228,-.124),(.142,-.067),(-.142,-.067)],s*.293,.063,amber)
        pin((0,s*.326,-.184),'Y',s,.056)
        plate([(-.349,-.338),(-.32,-.442),(-.112,-.742),(.112,-.742),(.32,-.442),(.349,-.338)],s*.402,.079,paint)
        for x in (-.25,.25):pin((x,s*.444,-.389),'Y',s,.036)
        C(.109,.098,(0,s*.462,-.68),iron,'Y',28,.006)
        pin((0,s*.513,-.68),'Y',s,.061)
        B((.096,.847,.114),(s*.295,0,-.392),iron,.008)
        C(.079,.641,(s*.22,0,-.296),dark,'Y',22,.004)
        for y in (-.254,.254):C(.086,.048,(s*.22,y,-.296),steel,'Y',20,.003)
        k.pipe([(s*.19,-.21,-.26),(s*.31,-.2,-.173),(s*.397,.018,-.155),(s*.301,.269,-.294)],.019,rubber)
    B((.536,.761,.11),(0,0,-.372),amber,.012)
    C(.074,.979,(0,0,-.68),steel,'Y',28,.004)
    for s in S:
        for x in (-.16,.16):
            C(.046,.084,(x,s*.185,-.389),steel,'Z',12,0)
            pin((x,s*.188,-.44),'Z',-1,.024)
        for y in (-.198,0,.198):pin((s*.346,y,-.394),'X',s,.022)
        rod((-.212,s*.452,-.42),(-.077,s*.452,-.602),.019,iron)
        rod((.212,s*.452,-.42),(.077,s*.452,-.602),.019,iron)
    return pack('Crane_GrabTop')
def claw(s):
    # Bent wear liner with wrapped outer stiffeners. Local hinge is the origin.
    def arc(t,r=.885):return (s*r*sin(t),-.061-r*cos(t))
    def strip(y,w,r,d,m):
        plate([arc(i*.071,r) for i in range(19)]+[arc(i*.071,r+d) for i in reversed(range(19))],y,w,m,.003)
    strip(0,.971,.844,.041,iron)
    for y in (-.474,.474):
        plate([(s*.003,-.919)]+[arc(i*.071,.864) for i in range(1,19)]+[(s*.677,-.241),(s*.15,-.266),(s*.003,-.313)],y,.043,paint)
        strip(y,.079,.885,.044,oxide)
        plate([(s*.032,-.093),(s*.126,.066),(s*.775,-.258),(s*.694,-.437),(s*.235,-.356)],y,.072,amber)
        beam((s*.076,y,-.07),(s*.35,y,-.825),.087,iron)
        for x,z in [(.188,-.174),(.571,-.284),(.712,-.327),(.28,-.559),(.489,-.656)]:pin((s*x,math.copysign(.512,y),z),'Y',1 if y>0 else -1,.027)
    for y in (-.25,0,.25):strip(y,.046,.884,.041,paint)
    for y in (s*.285,-s*.115):
        C(.111,.177,(0,y,0),iron,'Y',28,.005)
        beam((0,y,0),(s*.766,y,-.349),.109,amber,.139,.009)
    B((.119,1.038,.111),(s*.809,0,-.343),iron,.01)
    B((.139,1.026,.062),(s*.073,0,-.941),steel,.009)
    for j in range(5):
        y=-.398+j*.199
        plate([(s*.003,-.989),(s*.192,-.953),(s*.171,-.887),(s*.009,-.918)],y,.117,oxide,.006)
        pin((s*.12,y,-.94),'Z',-1,.022)
    for y in (-.479,.479):
        for i in (3,6,9,12,15):
            x,z=arc(i*.071,.904)
            pin((x,math.copysign(.514,y),z),'Y',1 if y>0 else -1,.018,washer=False)
        beam((s*.079,y,-.345),(s*.126,y,-.828),.037,oxide,.062)
    return pack('Crane_ClawL' if s<0 else 'Crane_ClawR')
def cable():
    C(.009,1,(0,0,-.5),rope,'Z',12,0)
    for i in range(6):
        rings=[]
        for j in range(37):
            a=i*tau/6+j*tau/9
            rings.append([(.008*cos(a)+.0044*cos(t*tau/6),.008*sin(a)+.0044*sin(t*tau/6),-j/36) for t in range(6)])
        shell(rings,iron,0,False)
    return pack('Crane_Cable')
def main():
    objs=[]
    for build,limit in [(base,30000),(jib,45000),(trolley,8000),(grab,15000),(lambda:claw(-1),10000),(lambda:claw(1),10000),(cable,3000)]:
        o=build();o.location=(0,0,0);objs.append(o)
        deliver(o,limit,4096 if o.name=='Crane_Jib' else 2048)
    b,j,t,g,l,r,c=objs
    j.location.z=4.2;t.location=(6.7,0,7.5);g.location=(6.7,0,4.2)
    l.location=r.location=(6.7,0,3.52)
    c.location=(6.7,-.18,7);c.scale.z=2.8
    c2=k.dup(c,loc=(6.7,.18,7));objs.append(c2)
    shot(objs,'Crane',-28,14,(2.96,0,4.8),5.48)
    shot(objs,'Crane',-37,12,(0,-.6,5.58),2.07,True)
    shot(objs,'Crane_Jib',-25,4,(3.06,0,6.88),4.59)
    shot(objs,'Crane_Jib',-19,12,(1.2,-.4,7.97),.95,True)
    shot(objs,'Crane_Base',-42,20,(0,0,1.97),2.58)
    shot(objs,'Crane_Base',-22,14,(1.17,-.953,.635),.806,True)
    shot(objs,'Crane_Trolley',-31,-18,(6.7,0,7.47),.971)
    shot(objs,'Crane_Trolley',-24,-16,(6.7,-.27,7.29),.54,True)
    shot(objs,'Crane_Grab',-31,11,(6.7,0,3.398),1.063)
    shot(objs,'Crane_Grab',-38,18,(6.7,-.37,3.368),.67,True)
    shot(objs,'Crane_Cable',-53,2,(6.7,0,5.6),1.6)
    shot(objs,'Crane_Cable',-42,9,(6.7,-.18,4.284),.182,True)
    l.rotation_euler.y=.63;r.rotation_euler.y=-.63
    shot(objs,'Crane_Open',-14,-9,(6.7,0,3.44),1.078)
if __name__=='__main__':main()




