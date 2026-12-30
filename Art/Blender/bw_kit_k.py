"""K. The salvage crane that reaches over the side. Same rails and stands as batch I.
Bridge2: open ends, so the boom can slide out. Boom: city Y +-7.7 about its own middle. Head: runs inside the boom.
Jacks stay on the stands, Rods and the rails rise 4 m with the bridge. Z 0 of Bridge2, Boom and Head is the running surface."""
from bw_kit import *
def bridge():
    for s in S:
        x=s*.62
        for z,w,h,k in [(.397,.19,.179,'iron'),(.496,.2,.054,'yellow'),(1.377,.167,.153,'yellow'),(1.471,.189,.042,'steel')]:
            box((w,14.62,h),(x,0,z),k,.012)
        for j in range(14):
            y=-7+j
            bar((x,y,.476 if j%2==0 else 1.341),(x,y+1,1.341 if j%2==0 else .476),.1,'orange',.1,.008)
            z=.524 if j%2==0 else 1.297
            box((.14,.248,.175),(x,y,z),'yellow',.008);pin((x+s*.082,y,z),'X',.037,'iron')
        for y in (-7,-5,-3,-1,1,3,5,7):box((.09,.096,.878),(x,y,.916),'yellow')
        # each end carriage is two bogies with daylight between them
        y=s*7
        for t in S:
            box((.44,.654,.317),(t*.6,y,.317),'teal',.03)
            drum((t*.56,y,.149),.149,.228,'black',24)
            for u in S:
                drum((t*.56,y+u*.232,.149),.116,.141,'iron',16);pin((t*.56,y+u*.311,.149),'Y',.067,'steel')
            box((.1,.729,.303),(t*.84,y,.342),'orange',.015)
            box((.4,.107,.207),(t*.6,s*7.344,.346),'black',.012);strip(t*.6,s*7.403,.346,.36,.179,3)
            box((.3,.62,.5),(t*.89,s*6.55,.86),'teal',.04);box((.04,.42,.3),(t*1.05,s*6.55,.86),'black',.01)
            for i in range(5):box((.05,.04,.26),(t*1.06,s*6.55+(i-2)*.085,.86),'steel')
            C(.075,.13,(t*.89,s*6.55,1.16),'lamp','Z',16);C(.09,.035,(t*.89,s*6.55,1.24),'iron','Z',16)
            # keeper rollers that carry the boom
            for z in (.33,1.06):drum((t*.44,s*6.72,z),.055,.12,'steel',14,'X')
            box((.09,.2,.86),(t*.505,s*6.72,.7),'iron',.01)
        box((1.342,.341,.127),(0,y,1.44),'iron',.015)
        for t in S:
            y=s*4.6
            box((.07,1.75,.507),(t*.735,y,.951),'teal',.018);txt('SWL   02',.293,(t*.775,y,.952),F if t>0 else BACK)
def boom():
    for s in S:
        x=s*.38
        for z in (.42,.97):box((.12,15.4,.05),(x,0,z),'yellow',.006)
        box((.035,15.4,.52),(x,0,.695),'orange',.004)
        for j in range(31):box((.1,.04,.5),(x,-7.5+j*.5,.695),'iron',.004)
        for t in S:
            for i in range(4):box((.125,.14,.054),(x,t*(7.5-i*.28),.972),'black',.004)
    for t in S:
        box((.92,.1,.66),(0,t*7.7,.695),'orange',.02);strip(0,t*7.757,.695,.86,.3,6)
        for s in S:
            C(.06,.12,(s*.33,t*7.7,1.08),'red','Z',14);box((.12,.16,.16),(s*.33,t*7.74,.4),'black',.02)
        box((.5,.05,.2),(0,t*7.76,.42),'cream',.01);txt('MIND   YOUR   HAT',.075,(0,t*7.79,.42),(pi/2,0,0) if t<0 else (pi/2,0,pi))
def head():
    for s in S:
        box((.05,.98,.72),(s*.27,0,.66),'teal',.015)
        for t in S:
            drum((s*.325,t*.36,.505),.058,.07,'steel',16,'X');drum((s*.325,t*.36,.885),.05,.07,'steel',16,'X');pin((s*.3,t*.36,.505),'X',.028)
        bar((s*.3,-.4,.36),(s*.3,.4,.36),.05,'yellow',.06)
        box((.12,.2,.14),(s*.231,0,.3),'steel',.009);drum((s*.233,0,.25),.06,.16,'black',12)
    drum((0,0,.68),.25,.47,'slate',24,'X')
    for j in range(10):drum(((j-4.5)*.044,0,.68),.26,.018,'iron',20,'X')
    for t in S:box((.56,.09,.5),(0,t*.47,.62),'iron',.012);strip(0,t*.52,.62,.5,.22,5)
    C(.05,.1,(0,.47,.93),'red','Z',14)
def posts():
    for s in S:
        for x in (-13.5,-8.5,-3.5,1.5):yield x,s
def jacks():
    for x,s in posts():
        y=s*7.387
        C(.098,3.62,(x+.26,y,6.33),'slate','Z',20);C(.125,.16,(x+.26,y,8.2),'orange','Z',20);C(.125,.13,(x+.26,y,4.58),'iron','Z',20)
        for z in (4.8,6.2,7.7):box((.42,.14,.1),(x+.16,s*7.46,z),'yellow',.01)
        rod((x+.36,y,4.75),(x+.36,y,7.9),.018,'black')
    for s in S:                                    # the controls, one box each side, facing the outer walk
        x,y=-3.5,s*7.72
        box((.5,.2,.62),(x,y,5.42),'teal',.03);box((.54,.24,.05),(x,y,5.75),'yellow',.01);box((.42,.03,.4),(x,y+s*.105,5.45),'black',.008)
        for i in range(3):
            C(.034,.05,(x-.13+i*.13,y+s*.13,5.55),('red','cream','lamp')[i],'Y',14)
        for i in S:rod((x+i*.1,y+s*.12,5.38),(x+i*.12,y+s*.27,5.47),.013,'steel');[C(.03,.05,(x+i*.12,y+s*.27,5.47),'black','Y',12) for i in S]
        box((.4,.02,.09),(x,y+s*.11,5.17),'cream',.004);txt('CRANE',.06,(x,y+s*.125,5.17),(pi/2,0,pi) if s>0 else (pi/2,0,0))
def rods():
    for x,s in posts():
        C(.058,3.7,(x+.26,s*7.387,6.5),'steel','Z',18);box((.3,.3,.09),(x+.16,s*7.32,8.4),'orange',.012)
table=dict(Crane_Bridge2=(bridge,14000,2048),Crane_Boom=(boom,9000,2048),Crane_Head=(head,6000,1024),Crane_Jacks=(jacks,14000,2048),Crane_Rods=(rods,4000,1024))
