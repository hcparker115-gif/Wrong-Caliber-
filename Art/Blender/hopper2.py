"""Depot equipment. Metres, +X discharge. AmmoHopper and ScrapBin centre on
grade, Digger_Spout below the chute centre, BayFeed below its rear edge. No moving
parts. Blender -b -noaudio --factory-startup -P hopper2.py -- AmmoHopper --final
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hopper as h
from hopper import *

def start():
    h.init()
    global iron,steel,dark,paint,yellow,rubber,oxide,zinc,red,cream,green
    iron,steel,dark,paint,yellow,rubber,oxide,zinc,red,cream = (
        h.iron,h.steel,h.dark,h.paint,h.yellow,h.rubber,h.oxide,h.zinc,h.red,h.cream)
    green=mat('Supply enamel','#586656',.55,.18,wear='#85705a',wear_amt=.86,
              edge=.007,streaks=.77,patina=.47,var=.18,dirt_amt=.69,rust=.52)
    h.weather(green,.598)

def deliver(objs,name,full,close,limit=40000,only=None):
    targets=[o for o in objs if only is None or o.name in only]
    count=sum(len(o.data.polygons) for o in objs)
    print('ASSEMBLY',name,count,flush=True)
    assert count<=limit,(name,count)
    for a in targets:
        print('BOUNDS',a.name,[[round(min(c[i] for c in a.bound_box)*100,4),
              round(max(c[i] for c in a.bound_box)*100,4)] for i in range(3)],flush=True)
    if '--check' in sys.argv:return
    def shot(tag,view):
        render(objs,name+tag+'.jpg',res=(1440,1080) if final else (660,496),
               samples=22 if final else 4,**view)
    shot('',full)
    shot('_close',close)
    if final:
        for a in targets:
            p=a.location.copy()
            bake(a,1024 if max(a.dimensions)<.4 else 2048,4)
            a.location=(0,0,0)
            export(a)
            a.location=p
            print('BAKED',a.name,flush=True)
        shot('_baked',full)
    print('DONE',name,flush=True)

def pockets(z=.01,depth=1.86,y=.39):
    for s in S:
        for side in S:
            B((depth,.019,.115),(0,s*y+side*.124,z+.066),iron)
        for dz in [.01,.129]:
            B((depth,.269,.02),(0,s*y,z+dz),iron)
        for t in S:
            for dz in [.01,.129]:
                B((.036,.28,.024),(t*(depth/2-.017),s*y,z+dz),yellow,.002)
            for dy in [-.125,.125]:
                B((.036,.023,.11),(t*(depth/2-.017),s*y+dy,z+.069),yellow,.002)

def hopper_bin():
    start()
    shell([rect(r,r,z) for r,z in [(.311,.37),(.707,.893),(.707,1.32),
          (.65,1.32),(.65,.95),(.276,.41)]],green,.005)
    B((1.333,1.333,.042),(0,0,.929),zinc,.004)
    collar(.748,.748,1.284,.066,.098,iron)
    collar(.738,.738,1.259,.026,.041,oxide)
    collar(.76,.76,.879,.072,.081,iron)
    collar(.36,.36,.363,.06,.06,iron)
    B((.643,.643,.14),(0,0,.329),iron,.014)
    pockets()
    for s in S:
        B((1.85,.118,.113),(0,.783*s,.204),iron,.005)
        B((.117,1.61,.113),(.78*s,0,.204),iron,.005)
        for t in S:
            x,y=s*.791,t*.791
            B((.318,.318,.046),(x,y,.023),dark,.007)
            B((.132,.132,1.241),(x,y,.664),iron,.008)
            B((.17,.17,.169),(x,y,.11),zinc,.006)
            B((.168,.168,.047),(x,y,.134),yellow)
            B((.154,.154,.101),(x,y,.914),zinc,.005)
            B((.161,.161,.079),(x,y,1.308),iron)
            for a in S:
                pin((x+.117*a,y+t*.114,.046),r=.017)
            for z in [.201,.923,1.301]:
                pin((s*(.867 if z>.5 else .859),y,z),'X',s,.017)
                pin((x,t*(.867 if z>.5 else .859),z),'Y',t,.017)
            beam((x,t*.78,.329),(s*.415,t*.755,.903),.074,iron)
            beam((s*.299,t*.298,.404),(s*.699,t*.699,.892),.058,zinc)
            beam((s*.15,t*.327,.407),(s*.31,t*.718,.896),.053,iron)
            B((.052,.059,.341),(s*.405,t*.73,1.116),iron)
            B((.064,.048,.347),(s*.725,t*.304,1.116),iron)
            # Through-bored padeyes welded onto caps.
            eye=poly([(-.081,1.343),(-.06,1.458),(-.029,1.50),(.029,1.50),
                      (.06,1.458),(.081,1.343)],.039,yellow,'XZ',(x,y,0),.005,2)
            cut(eye,C(.036,.09,(x,y,1.43),None,'Y',24,0))
            for u in S:
                B((.137,.018,.018),(x,y+u*.024,1.35),steel,.005)
        for i in range(-2,3):
            for z,r in [(1.32,.748),(.914,.76)]:
                pin((i*.287,s*r,z),'Y',s,.013)
                pin((s*r,i*.287,z),'X',s,.013)
    # Flanged distribution chest and four locking sockets.
    B((.405,1.231,.268),(.563,0,.6),iron,.031,seg=2)
    B((.055,1.274,.307),(.774,0,.6),zinc,.014,seg=2)
    for y in [-.456,-.152,.152,.456]:
        C(.118,.028,(.806,y,.6),dark,'X',24)
        tube(.102,.067,.074,(.845,y,.6),steel,'X',24,.002)
        tube(.109,.069,.035,(.876,y,.6),yellow,'X',24,.002)
        tube(.093,.068,.058,(.919,y,.6),dark,'X',24,.002)
        tube(.095,.067,.016,(.942,y,.6),zinc,'X',24,.002)
        C(.067,.008,(.844,y,.6),rubber,'X',24,0)
        for s in S:
            B((.061,.041,.033),(.896,y+s*.105,.6),iron)
            pin((.897,y+s*.109,.617),r=.012)
            for t in S:pin((.803,y+s*.105,.6+t*.105),'X',1,.011)
    B((.05,.677,.357),(-.777,0,1),dark,.012)
    B((.013,.60,.30),(-.806,0,1),cream,.004)
    for s in S:
        for t in S:pin((-.803,s*.318,1+t*.15),'X',-1,.01)
    # Pass 1. Empty cheeks, white socket lips and a weak throat silhouette.
    for s in S:
        B((.466,.029,.212),(-.05,s*.721,1.111),dark,.012)
        B((.432,.024,.185),(-.05,s*.743,1.111),paint,.01)
        for i in range(5):
            x=-.206+i*.077
            B((.041,.017,.122),(x,s*.757,1.11),iron,.003,(0,.32,0))
        for t in S:
            C(.022,.13,(-.05+.14*t,s*.755,1.202),steel,'X',12,.001)
            B((.054,.036,.087),(-.05+.14*t,s*.751,1.029),yellow)
            pin((-.05+.14*t,s*.77,1.04),'Y',s,.011)
            beam((.41,s*.525,.487),(.73,s*.727,.898),.058,iron)
            B((.13,.077,.135),(.785*t,s*.791,.183),iron)
        B((.054,1.52,.063),(.78*s,0,.17),iron)
        B((.046,.113,.227),(.845,.791*s,.461),lib("hazard",.002))
        for i in range(3):
            B((.008,.117,.032),(.871,.791*s,.396+i*.066),dark,.001,(.25,0,0))
    # Pass 2. Break up the liner, triangulate rear frame, mark fork entries.
    for s in S:
        beam((-.782,.79*s,.275),(-.727,.465*s,.888),.071,iron)
        for i in range(-2,3):
            pin((.267*i,s*.65,1.226),'Y',-s,.012,zinc)
            pin((s*.65,.267*i,1.226),'X',-s,.012,zinc)
        for t in S:
            poly([(-.057,.238),(.057,.238),(0,.16)],.008,cream,'YZ',
                 (.843*t,s*.39,0),.001,1)
            B((.06,.105,.079),(.734*t,s*.753,1.303),iron)
        B((.043,.671,.038),(-.743,0,1+s*.114),zinc)
    # Pass 3. Match the four outlets to their arrows, improve faded markings,
    # and add a folded rain guard over the manifold seam.
    B((.141,1.315,.021),(.753,0,.776),iron,.004,(0,.155,0))
    B((.024,1.312,.04),(.692,0,.801),iron)
    for s in S:
        beam((.694,s*.58,.779),(.549,s*.502,.682),.048,iron)
    for y in [-.456,-.152,.152,.456]:
        poly([(-.033,.064),(.033,.064),(.033,.002),(.071,.002),(0,-.069),
             (-.071,.002),(-.033,.002)],.006,cream,'YZ',(.710,y,1.103),.001,1)
    body=pack('AmmoHopper')
    deliver([body],body.name,dict(yaw=-48,pitch=25,fill=.99),
            dict(yaw=-61,pitch=15,focus=(.748,-.16,.705),focus_radius=.59))

if __name__=='__main__' and ('AmmoHopper' in sys.argv or '--all' in sys.argv):
    hopper_bin()

def spout():
    start()
    # Centreline below the existing hopper's lip at local X -4 cm.
    # Both landing shoes stay behind X=0. The free end cantilevers over the belt.
    poly([(-.30,.78),(.30,.6),(.30,.576),(-.30,.756)],.547,zinc,'XZ',bevel=.002,seg=1)
    for s in S:
        y=.274*s
        poly([(-.30,.74),(.30,.56),(.30,.669),(.224,.748),(-.218,.934),(-.30,.934)],
             .025,paint,'XZ',(0,y,0),.004,1)
        beam((-.287,y,.925),(-.218,y,.925),.025,iron)
        beam((-.218,y,.925),(.222,y,.738),.026,iron)
        beam((.222,y,.738),(.289,y,.662),.024,iron)
        beam((-.29,y,.751),(.289,y,.578),.024,iron)
        for x in [-.259,-.135,.015,.165,.264]:
            pin((x,.287*s,.777-.3*x-(.063 if x>.24 else 0)),'Y',s,.012)
        B((.22,.12,.027),(-.164,s*.24,.0135),iron)
        B((.063,.064,.692),(-.175,s*.241,.37),iron)
        B((.08,.084,.077),(-.175,s*.241,.071),yellow)
        beam((-.178,s*.24,.388),(.128,s*.239,.601),.041,iron)
        for x in [-.241,-.084]:pin((x,s*.24,.028),r=.011)
        B((.09,.085,.082),(-.175,s*.242,.677),zinc)
    C(.022,.477,(-.174,0,.262),iron,'Y',16,0)
    B((.032,.541,.03),(.277,0,.584),iron,.002,(0,.29146,0))
    # Review 1: clear the brace from the liner, tuck in the lip, relocate
    # the last rivet. Add a wear strip over each exposed floor seam.
    for s in S:
        beam((-.291,s*.246,.784),(.286,s*.246,.611),.019,iron,.022,.002)
        B((.074,.015,.087),(-.193,s*.291,.83),lib("hazard",.0015,3),.003,(0,.292,0))
        pin((-.192,.292*s,.836),'Y',s,.008,washer=False)
    # Review 2. Lower the column caps, restore the safety tags, add two
    # welded stops at the exposed ends of the kick strips.
    for s in S:
        B((.033,.046,.044),(.275,.268*s,.613),iron,.004,(0,.292,0))
        B((.009,.038,.013),(.289,.269*s,.622),lib('hazard',.001),.001,(0,.29,0))
    a=pack('Digger_Spout')
    deliver([a],a.name,dict(yaw=-43,pitch=24,fill=.984),
            dict(yaw=-34,pitch=25,focus=(.04,-.156,.712),focus_radius=.256))

def skip():
    start()
    russet=mat('Skip enamel','#99502d',.68,.19,wear='#453a31',wear_amt=.91,
               dirt_amt=.79,streaks=.95,patina=.49,edge=.012,rust=.73,bump=.24)
    h.weather(russet,.57)
    shell([rect(r,r,z) for r,z in [(.713,.159),(.914,1.062),(.883,1.062),(.68,.194)]],russet,.005)
    B((1.408,1.408,.06),(0,0,.185),iron,.008)
    collar(.95,.95,1.017,.083,.078,iron)
    collar(.771,.771,.168,.081,.081,iron)
    collar(.896,.896,.837,.055,.048,russet)
    pockets(.002,1.56,.392)
    for s in S:
        B((1.473,.113,.133),(0,s*.649,.0665),iron,.007)
        B((.103,1.339,.05),(s*.649,0,.14),iron,.006)
        for t in S:
            beam((s*.731,t*.731,.185),(s*.901,t*.901,1.055),.063,iron)
            beam((s*.436,t*.733,.195),(s*.436,t*.909,1.051),.06,russet)
            beam((t*.733,s*.436,.195),(t*.909,s*.436,1.051),.06,russet)
            for u in [-.74,-.4,0,.4,.74]:
                if t<0:pin((u,s*.937,1.06),'Y',s,.014,iron)
                else:pin((s*.937,u,1.06),'X',s,.014,iron)
            B((.172,.047,.212),(s*.435,t*.87,.789),iron,.009,(t*-.214,0,0))
            C(.044,.084,(s*.435,t*.891,.787),steel,'Y',20,.002)
            C(.071,.022,(s*.435,t*.935,.787),iron,'Y',20,.003)
        # Crossed pale bars on the sloping salvage panel.
        # Review 2. Use a single stamped X to remove the overlapping centre,
        # set the wear tabs flush on the rim and bolt through the rib.
        poly([(-.19,-.15),(-.14,-.2),(0,-.054),(.14,-.2),(.19,-.15),
              (.052,0),(.19,.15),(.14,.2),(0,.054),(-.14,.2),(-.19,.15),
              (-.052,0)],.008,cream,'XZ',(0,s*.82,.615),.001,1,(-s*.219,0,0))
        for t in S:
            for z in [.338,.543]:
                pin((.436*t,s*(.765+.221*(z-.195)),z),'Y',s,.014)
    # Review 1: clear the lugs, lap the crossed strips, inset the corner rails.
    for s in S:
        for t in S:
            pin((s*.435,t*.943,.787),'Y',t,.007)
            B((.144,.088,.033),(s*.625,t*.902,1.061),zinc)
            for j in [-1,1]:
                B((.05,.014,.122),(s*.635+j*.05,t*.893,.939),yellow,.001,(-.217*t,.33,0))
    a=pack('ScrapBin')
    deliver([a],a.name,dict(yaw=-36,pitch=33,fill=1.01),
            dict(yaw=-23,pitch=13,focus=(.184,-.829,.694),focus_radius=.44))

def bayfeed():
    start()
    for s in S:
        B((.6,.052,.148),(.30,s*.379,.378),iron,.006)
        B((.6,.071,.026),(.30,s*.379,.465),zinc,.003)
        B((.596,.051,.021),(.30,s*.379,.309),zinc,.002)
        for x in [.088,.508]:
            B((.069,.073,.322),(x,s*.373,.175),iron)
            B((.154,.154,.023),(x,s*.373,.0115),dark)
            B((.09,.086,.063),(x,s*.373,.056),yellow)
            for t in S:pin((x+t*.058,s*.373,.023),r=.008)
            B((.092,.092,.086),(x,s*.373,.31),zinc)
            pin((x,.42*s,.305),'Y',s,.013)
        beam((.103,s*.373,.085),(.482,s*.373,.312),.036,iron)
        B((.207,.023,.083),(.286,.41*s,.317),yellow,.004)
        for x in [.213,.362]:pin((x,s*.423,.315),'Y',s,.01)
    for i in range(7):
        x=.044+i*.0853
        C(.041,.71,(x,0,.399),steel if i%3 else rubber,'Y',20,0)
        C(.013,.839,(x,0,.399),dark,'Y',10,0)
        for s in S:
            C(.032,.017,(x,.41*s,.399),paint,'Y',16,0)
            pin((x,.421*s,.399),'Y',s,.012)
            for y in [.264,.31]:
                C(.041,.007,(x,y*s,.399),dark,'Y',12,0)
    C(.075,.466,(.289,-.164,.214),iron,'Y',24,.002)
    for i in range(12):
        a=i*pi/6
        B((.012,.361,.019),(.289+.076*sin(a),-.18,.214+.076*cos(a)),zinc,.001,(0,a,0))
    C(.085,.044,(.289,-.392,.214),yellow,'Y',24,.002)
    C(.065,.036,(.289,-.425,.214),iron,'Y',24,.002)
    C(.036,.018,(.289,-.441,.214),dark,'Y',16,0)
    for x in [.088,.508]:
        C(.019,.729,(x,0,.142),zinc,'Y',12,0)
    # Review 1: simplify the bands, seat motor on trunnions and vent the end bell.
    for x in [.212,.366]:
        B((.024,.094,.083),(x,-.346,.278),iron,.003)
    for i in range(8):
        a=i*pi/4
        C(.007,.009,(.289+.049*cos(a),-.442,.214+.049*sin(a)),rubber,'Y',10,0)
    for s in S:
        B((.555,.021,.006),(.3,.368*s,.477),steel,.001)
    # Review 2. Raised guides, end clamps and a service plug.
    for s in S:
        for x in [.045,.554]:
            pin((x,.403*s,.478),r=.002,washer=False)
    C(.019,.024,(.29,-.357,.13),steel,'Z',8,0)
    pipe([(.29,-.357,.13),(.243,-.348,.085),(.121,-.337,.097),(.09,-.354,.129)],.008,rubber,8)
    a=pack('BayFeed')
    deliver([a],a.name,dict(yaw=-34,pitch=32,fill=1.06),
            dict(yaw=-24,pitch=19,focus=(.304,-.36,.323),focus_radius=.226))

if __name__=='__main__':
    for stem,make in [('Digger_Spout',spout),('ScrapBin',skip),('BayFeed',bayfeed)]:
        if '--all' in sys.argv or stem in sys.argv:make()
