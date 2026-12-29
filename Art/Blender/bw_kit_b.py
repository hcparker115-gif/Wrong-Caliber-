"""B. Metric moving ribbons. Entry pivots on curves and rise. EdgeTurn is right-handed in Unreal."""
from bw_kit import *
def route(k):
    if k in ('BeltLeft','BeltRight','EdgeTurn'):
        s=1 if k=='BeltLeft' else -1
        return [(V((.5*sin(t),s*.5*(1-cos(t)),.44)),V((-s*sin(t),cos(t),0)),.5*t) for t in steps(0,pi/2,24)]
    if k=='BeltUp':return path_rows([V((x,0,.44+x/2)) for x in steps(0,2,8)])
    l=.25 if k=='Belt50' else .5
    return path_rows([V((-l,0,.44)),V((l,0,.44))])
def belt(k):
    rows=route(k);edge=k.startswith('Edge');r=.28 if edge else .35;h=.048 if edge else .088
    sweep(rows,-r,r,-.115,-.009,'black')
    for s in S:
        for mid,d,z1,z2,col in [(r+.028,.056,-.171,h-.029,'teal'),(r+.034,.068,h-.029,h,'yellow'),(r+.033,.066,-.181,-.152,'iron')]:
            sweep(rows,s*mid-d/2,s*mid+d/2,z1,z2,col)
        if len(rows)==25:anchors=[rows[i] for i in (7,17)]
        else:
            a,b=rows[0][0],rows[-1][0]
            anchors=[(a.lerp(b,i),V((0,1,0)),0) for i in ([.105,.51,.895] if k=='BeltUp' else [.5] if k=='Belt50' else [.175,.825])]
        for i,(p,n,u) in enumerate(anchors):
            ang=atan2(-n.x,n.y);along=V((n.y,-n.x,0))
            foot=p+n*s*(r-.044);foot.z=0;z=p.z-.143
            box((.072,.069,z),foot+Z*z/2,'slate',.005,ang)
            box((.121,.121,.038),foot+Z*.019,'iron',.004,ang)
            q=p+n*s*(r+.061)-Z*.071
            rod(q-n*s*.021,q+n*s*.009,.039,'steel',8)
            if k=='BeltUp':
                offset=.27 if i<2 else -.27
                bar(foot+Z*.079,foot+Z*(z+.5*offset+.039)+along*offset,.048,'teal',bev=0)
                box((.109,.097,.051),foot+Z*(z*.49),'orange',0,ang)
    if len(rows)!=25:
        a,b=rows[0][0],rows[-1][0]
        for i in (.2,.8) if k=='Belt50' else (.1,.5,.9):
            q=a.lerp(b,i)-Z*.093
            drum(q,.081,2*r+.012,'patina',12)
        if k=='BeltUp':
            for i in range(9):
                q=a.lerp(b,(i+.5)/9)
                for s in S:box((.031,.061,.067),q+V((0,s*(r+.038),.06)),'steel',.004)
def end():
    drum((0,0,.29),.15,.7,'rubber',32)
    for s in S:
        y=.383*s
        P([(-.25,0),(.201,0),(.25,.19),(.25,.27),(.16,.46),(-.25,.46)],.063,(0,y,0),'teal','XZ',.012)
        for r,d,col in [(.116,.037,'iron'),(.077,.055,'orange'),(.039,.065,'steel')]:drum((0,y,.29),r,d,col,16)
        plate(-.015,s*.331,.043,.44,.122,'iron',.043)
    plate(-.176,0,.44,.148,.702,'patina')
    for i in range(9):box((.164,.054,.024),(.137,(i-4)*.076,.386),'steel',.003)
def chute(b):
    r=.315 if b else .35;z=.427 if b else .44
    plate(0,0,z,.5,2*r,'patina' if b else 'steel',.013,.003)
    for s in S:
        box((.5,.029,.117),(0,s*(r+.014),z+.027),'teal',.005)
        box((.5,.032,.023),(0,s*(r+.014),z+.087),'yellow',.004)
        x=.198 if b else -.198
        box((.076,.072,.388),(x,s*(r-.04),.194),'iron',.006)
        plate(x,s*(r-.04),.038,.104,.142,'slate',.038)
        drum((x,s*(r+.029),z+.011),.039,.021,'oxide',12)
    for i in range(7):drum((0,(i-3)*.089,z-.011),.014,.5,'steel',8,'X')
table={}
for k in ('Belt100','Belt50','BeltLeft','BeltRight','BeltUp','Edge100','EdgeTurn'):
    size=2048 if k=='BeltUp' else 1024
    table[k]=(lambda k=k:belt(k),3000,size)
    table[k+'_Surface']=(lambda k=k:surface(route(k),.56 if k.startswith('Edge') else .70),3000,size)
table.update(BeltEnd=(end,3000,1024),Chute_A=(lambda:chute(False),3000,1024),Chute_B=(lambda:chute(True),3000,1024))
def picker():
    # Four corner columns leave two open sides. A single captive brass gauge and
    # forked ram communicate one size per stroke, even with the label still blank.
    for s in S:
        y=s*.456
        for t in S:
            x=t*.396
            box((.109,.084,1.087),(x,y,.5435),'teal',.009)
            plate(x,y,.061,.174,.088,'iron',.061)
            for z in (.29,.844):box((.139,.086,.079),(x,y,z),'yellow',.005)
            pin((x,y+s*.027,.901),'Y',.025)
        box((.896,.065,.215),(0,s*.391,.998),'iron',.014)
        box((.473,.049,.184),(0,s*.455,1.06),'orange',.007)
        box((.4,.017,.12),(0,s*.475,1.06),'cream',.003)
        for t in S:pin((t*.22,s*.482,1.062),'Y',.012)
        P([(s*.328,.539),(s*.416,.539),(s*.5,.44),(s*.5,.409),(s*.411,.506),(s*.328,.506)],.596,(0,0,0),'steel','YZ',.002)
        for t in S:box((.044,.116,.096),(t*.318,s*.441,.485),'yellow',.004)
    for t in S:
        box((.156,.963,.144),(t*.349,0,1.132),'orange',.019)
        for j in range(5):box((.023,.112,.069),(t*.429,(j-2)*.153,1.132),'black',0)
    box((.762,.424,.212),(0,0,1.13),'orange',.037)
    for z,r,h,k in [(1.21,.172,.055,'iron'),(1.247,.126,.026,'steel')]:C(r,h,(0,0,z),k,'Z',24)
    for t in S:
        drum((.271*t,0,.959),.051,.234,'steel',16,'Z')
        box((.113,.777,.054),(.258*t,0,.956),'patina',.007)
    for t in S:
        # A dimensional case gauge in a recessed socket, no live cargo.
        drum((t*.43,0,1.131),.121,.045,'black',20,'X')
        T(.099,.081,.039,(t*.463,0,1.131),'brass','X',24)
        drum((t*.468,0,1.131),.031,.038,'brass',12,'X')
def head():
    box((.523,.312,.105),(0,0,-.0525),'teal',.014)
    for s in S:
        drum((s*.175,0,-.17),.042,.224,'steel',12,'Z')
        drum((s*.175,0,-.129),.069,.147,'iron',12,'Z')
    box((.494,.243,.096),(0,0,-.273),'orange',.013)
    for t in S:
        P([(-.199,-.27),(-.134,-.403),(.134,-.403),(.199,-.27)],.039,(0,t*.077,0),'yellow','XZ',.006)
        for s in S:pin((s*.102,t*.105,-.341),'Y',.024)
    drum((0,0,-.346),.059,.212,'black',16,'X')
def lens():
    L([(0,0),(.101,0),(.101,.086),(.091,.123),(.064,.138),(0,.139)],(0,0,0),'lamp','Z',24)
def feed():
    plate(.8,0,.019,1.6,.457,'black',.019,.004)
    for s in S:
        box((1.6,.043,.041),(.8,s*.206,.022),'yellow',.004)
        for j in range(7):pin((.089+j*.236,s*.205,.043),'Z',.013)
    for i in range(11):
        plate(.526+i*.049,0,.038,.031,.367,'patina',.028,.003)
    box((.242,.436,.443),(.386,0,.222),'teal',.016)
    box((.25,.45,.061),(.386,0,.435),'orange',.008)
    for j in range(5):box((.069,.045,.186),(.492,(j-2)*.069,.265),'iron',.003)
    plate(1.545,0,.05,.11,.386,'iron',.048)
def window():
    plate(1.27,0,.023,.44,.354,'black',.014,.002)
    for s in S:
        plate(1.27,s*.163,.047,.44,.039,'steel',.032)
        for t in S:pin((1.27+t*.179,s*.16,.046),'Z',.013,'oxide')
    for i in range(6):drum((1.078+i*.076,0,.028),.015,.283,'patina',10)
table.update(Picker=(picker,3000,1024),Picker_Head=(head,3000,1024),Picker_Lens=(lens,3000,1024),Feed=(feed,3000,1024),Feed_Window=(window,3000,1024))
