"""D. Forward axis points diagonally out for Tub, directly out for Down_Base.
City-local ploughs, lamp-local lens, hinge-local gate, yoke and hanging gun."""
from bw_kit_a import *
def gate():
    for z,r,k in [(.219,.036,'iron'),(.642,.029,'steel'),(1.076,.041,'yellow')]:
        drum((0,-.845,z),r,1.69,k,12)
    for y in (0,-1.64):
        C(.046,.916,(0,y,.632),'teal','Z',16)
        for z in (.229,.984):C(.067,.147,(0,y,z),'iron','Z',16)
    box((.059,1.498,.261),(0,-.829,.661),'black',.012)
    for s in S:strip(.033*s,-.829,.661,1.464,.226,8,'X')
    drum((0,-1.648,.681),.082,.173,'orange',16,'X')
def plough(s):
    p=V((-13.89,s*5.812,0));q=V((-12.13,s*8.209,0));d=q-p;a=atan2(d.y,d.x)
    n=V((-abs(sin(a)),s*cos(a),0));u=d.normalized()
    g=group()
    P([(-.191,.116),(.196,.116),(.158,.416),(.063,1.1),(.189,1.77),(.079,1.945),(-.116,1.797),(-.218,1.097),(-.143,.396)],d.length,(0,0,0),'yellow','YZ',.022)
    for z,y,h,k in [(.18,.048,.19,'steel'),(.431,-.045,.113,'oxide'),(1.793,.048,.18,'iron')]:
        box((d.length+.036,.43,h),(0,y,z),k,.016)
    for j in range(6):
        x=(j-2.5)*d.length/6
        box((.09,.461,1.665),(x,0,.997),'patina',.015)
        for t in S:
            for z in (.309,1.61):pin((x,.237*t,z),'Y',.039)
        if j<5:
            box((.376,.051,.354),(x+d.length/12,s*.173,1.383),'black',.006)
            strip(x+d.length/12,s*.204,1.383,.35,.318,2)
    move(g,(p+q)/2,(0,0,a))
    for f in (.18,.72):
        toe=p+d*f+Z*1.31
        anchor=V((-11.746,toe.y-s*.28,3.53))
        rod(toe,anchor,.117,'steel',16);rod(toe.lerp(anchor,.39),anchor,.175,'teal',16)
        for v in (toe,anchor):drum(v,.205,.322,'iron',16);drum(v,.126,.361,'orange',12)
        bar(toe-Z*.79,anchor-Z*.121,.136,'iron',.165,.009)
def lamp():
    # Twin rear floods, armoured mast, forward-facing amber telltale, separately lit lenses.
    for z,r,h,k in [(.058,.351,.116,'iron'),(.187,.272,.176,'teal'),(.796,.182,1.125,'slate'),(1.42,.149,.298,'yellow'),(2.348,.111,2.098,'steel'),(3.25,.157,.418,'teal'),(3.98,.161,.311,'iron')]:
        C(r,h,(0,0,z),k,'Z',24)
    for j in range(8):pin((.289*cos(j*pi/4),.289*sin(j*pi/4),.128),'Z',.029)
    for i in range(4):C(.124,.125,(0,0,1.877+i*.323),'yellow','Z',16)
    for s in S:
        rod((0,s*.227,.106),(0,s*.086,1.103),.038,'patina')
        box((.664,.49,.542),(0,s*.269,3.611),'teal',.053)
        for t in S:
            box((.069,.459,.468),(.346*t,s*.269,3.621),'black',.022)
            for z in (3.416,3.813):box((.096,.466,.039),(.375*t,s*.269,z),'steel',.004)
        for z in (3.503,3.734):pin((0,s*.53,z),'Y',.037)
    box((.844,1.157,.082),(0,0,3.911),'yellow',.013)
    C(.263,.077,(0,0,4.095),'iron','Z',20)
    C(.241,.046,(0,0,4.483),'iron','Z',20)
    for i in range(6):drum((.227*cos(i*pi/3),.227*sin(i*pi/3),4.289),.016,.373,'steel',8,'Z')
    rod((.145,0,.229),(.145,0,3.392),.023,'black')
def lamp_lens():
    for s in S:
        for t in S:box((.041,.387,.326),(.383*t,s*.269,3.617),'cream' if t<0 else 'lamp',.019)
    L([(0,4.113),(.209,4.113),(.214,4.213),(.196,4.42),(.166,4.473),(0,4.473)],(0,0,0),'red','Z',28)
def tub():
    # Enclosed sponson straddles the continuous 112 cm handrail; shield opens to the deck.
    for r,z,h,k in [(1.34,-.389,.465,'iron'),(1.523,-.132,.312,'slate'),(1.62,-.185,.119,'yellow'),(1.557,.034,.201,'black'),(1.5,.547,1.006,'teal'),(1.573,.256,.103,'patina'),(1.619,1.034,.146,'iron'),(1.592,1.115,.09,'deck')]:
        drum((0,0,z),r,h,k,48,'Z')
    for j in range(20):
        a=j*pi/10;n=V((cos(a),sin(a),0))
        box((.073,.094,.898),n*1.508+Z*.597,'slate',.007,a)
        for z in (.364,.887):rod(n*1.523+Z*z,n*1.574+Z*z,.031,'steel',6)
        if j%2==0:
            box((.067,.311,.209),n*1.494+Z*.62,'iron',.009,a)
            for i in (-1,0,1):box((.044,.231,.022),n*1.533+Z*(.62+i*.053),'patina',0,a)
    for j in range(-5,6):
        a=j*.285;n=V((cos(a),sin(a),0))
        cut=.257 if abs(j)<=1 else .104 if abs(j)==2 else 0
        box((.132,.412,.942-cut),n*1.487+Z*(1.611-cut/2),'teal',.024,a)
        box((.169,.431,.082),n*1.488+Z*(2.103-cut),'yellow',.008,a)
        box((.065,.067,.868-cut),n*1.402+Z*(1.621-cut/2),'iron',.004,a)
        for z in (1.291,1.969-cut):rod(n*1.539+Z*z,n*1.57+Z*z,.029,'steel',6)
        if abs(j) in (0,3,4):
            box((.023,.353,.159),n*1.556+Z*1.53,'iron',.007,a)
            for i in (-1,1):
                box((.021,.103,.113),n*1.574+V((-sin(a),cos(a),0))*i*.081+Z*1.53,'yellow',.002,a)
        if abs(j)==5:
            bar(n*1.474+Z*1.189,n*1.251+Z*1.919,.103,'patina',.122,.007)
    for s in S:
        bar((.27,s*.827,1.17),(.677,s*.823,1.834),.22,'iron',.28,.018)
        box((.331,.216,.219),(.626,s*.827,1.828),'patina',.012)
        box((.051,.174,.114),(.805,s*.827,1.828),'cream',.004)
        rod((-1.538,.334*s,.122),(-1.538,.334*s,1.485),.037,'yellow',12)
    for i in range(5):
        drum((-1.545,0,.187+i*.239),.029,.71,'steel',10)
    for t in S:bar((-1.531,.334*t,.477),(-1.291,.334*t,.477),.079,'iron')
    T(.703,.642,.045,(0,0,1.138),'yellow','Z',36)
table={'Ramp_4':lambda:ramp(True),'Stair_4':lambda:stairs(True),'Stair_Gate':(gate,12000,1024),'Plough_L':lambda:plough(1),'Plough_R':lambda:plough(-1),'Reverse_Lamp':lamp,'Reverse_Lamp_Lens':(lamp_lens,12000,1024),'Tub':tub}
def down_base():
    P([(-.34,-.16),(1.18,-.16),(1.352,-.291),(1.352,-.462),(.63,-.462),(.372,-.639),(-.34,-.639)],.674,(0,0,0),'teal','XZ',.024)
    for s in S:
        y=s*.353
        box((1.521,.079,.103),(.453,y,-.218),'yellow',.008)
        bar((-.189,y,-.624),(.742,y,-.311),.084,'iron')
        for x in (-.184,.23,.725,1.123):pin((x,s*.396,-.281),'Y',.027)
    for z,r,h,k in [(-.485,.414,.138,'iron'),(-.609,.368,.172,'orange'),(-.718,.394,.061,'steel')]:
        C(r,h,(1.02,0,z),k,'Z',28)
    for i in range(12):pin((1.02+.337*cos(i*pi/6),.337*sin(i*pi/6),-.748),'Z',.024)
def yoke():
    C(.341,.112,(0,0,-.056),'iron','Z',32)
    for t in S:
        y=t*.234
        P([(-.192,-.07),(.187,-.07),(.154,-.46),(.085,-.577),(-.102,-.577),(-.177,-.449)],.105,(0,y,0),'orange','XZ',.019)
        box((.157,.035,.244),(0,t*.29,-.243),'slate',.007)
        for z in (-.175,-.31):pin((0,t*.308,z),'Y',.024)
        for r,d,k in [(.148,.16,'black'),(.104,.201,'patina'),(.073,.223,'steel')]:drum((0,y,-.52),r,d,k,20)
        pin((0,t*.347,-.52),'Y',.049,'iron')
def gun():
    box((.272,.31,.501),(0,0,.009),'iron',.025)
    box((.31,.326,.141),(0,0,.209),'teal',.017)
    for t in S:
        y=t*.145
        box((.186,.035,.23),(0,y,-.087),'slate',.007)
        for x in (-.067,.067):pin((x,t*.166,-.127),'Y',.017)
        rod((t*.113,0,-.207),(t*.084,0,-.713),.029,'steel')
    for r,z,h,k in [(.147,-.247,.073,'black'),(.115,-.436,.353,'slate'),(.083,-.81,.494,'iron'),(.098,-.974,.086,'patina'),(.068,-1.083,.185,'steel')]:
        C(r,h,(0,0,z),k,'Z',20)
    for j in range(8):T(.134,.109,.022,(0,0,-.314-j*.039),'iron','Z',16)
    T(.097,.052,.147,(0,0,-1.2065),'black','Z',24)
    T(.101,.074,.031,(0,0,-1.23),'steel','Z',24)
    box((.063,.163,.122),(.158,0,.103),'black',.009)
    box((.026,.138,.067),(.195,0,.103),'red',.004)
table.update(Down_Base=down_base,Down_Yoke=(yoke,12000,1024),Down_Gun=(gun,12000,1024))
