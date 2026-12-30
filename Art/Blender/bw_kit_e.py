"""The splice. Hull and rails in city space. Skiff from skid sole, platform from ground.
All modelling in metres with UE starboard along Blender -Y."""
from bw_kit import *
def plate(x,y,z,l,d,k='slate',h=.06,b=.006):box((l,d,h),(x,y,z-h/2),k,min(b,.32*h))
def rails():
    bright=True
    def rail(p,q,shield=False):
        a,b=V((*p,4.2)),V((*q,4.2));l=(b-a).length;n=ceil(l/1.85);u=(b-a)/l
        ang=atan2(u.y,u.x)
        for i in range(n+1):
            c=a.lerp(b,i/n)
            box((.069,.069,1.086),c+Z*.543,'yellow' if bright else 'slate',0,ang)
            box((.141,.132,.174),c+Z*.087,'iron',0,ang)
        for z,d,k in [(.092,.114,'teal' if bright else 'iron'),(.592,.043,'steel'),(1.076,.082,'yellow' if bright else 'patina')]:
            box((l+.062,.072,d),(a+b)/2+Z*z,k,0,ang)
        if shield:
            c=(a+b)/2
            box((l-.061,.138,1.399),c+Z*.71,'teal',.027,ang)
            for t in S:
                r=c+u*(l/2-.124)*t
                box((.099,.194,1.394),r+Z*.715,'iron',.009,ang)
            for z in (.272,1.258):box((l-.077,.153,.079),c+Z*z,'slate',0,ang)
            for t in S:
                for z in (.261,1.256):
                    for v in S:
                        r=c+u*t*(l/2-.129)+Z*z;normal=Z.cross(u)*v
                        rod(r+normal*.095,r+normal*.122,.032,'steel',6)
            for j in range(5):
                box((.207,.167,.097),c+u*(j-2)*.262+Z*1.081,'black' if j%2 else 'yellow',.002,ang)
            box((l-.046,.179,.086),c+Z*1.407,'yellow',.01,ang)

    for s in S:
        y=s*9.884
        for t in S:
            for lo,hi,shield in [(.65,5.8,False),(5.8,7.94,True),(7.94,12.47,False),(12.47,14.975,True),(14.975,15.99,False)]:
                rail((t*lo,y),(t*hi,y),shield)
            box((15.34,.109,.156),(t*8.32,y,4.324),'yellow')
        if s==1:rail((-17.89,3.37),(-17.89,7.99))
        else:
            rail((-17.89,-7.99),(-17.89,-5.36))
            rail((-17.89,-3.56),(-17.89,-3.39))
        rail((17.89,0),(17.89,7.99*s))
        rail((-16.998,s*.632),(-15.99,s*.632))
        y=-4.46+s*.898
        box((.94,.113,1.138),(-17.565,y,4.769),'teal',.018)
        box((1.01,.132,.096),(-17.565,y,5.343),'yellow',.009)
        box((.124,.154,1.212),(-17.97,y,4.806),'iron',.009)
    rail((-17.012,-.632),(-17.012,.632))
def heritage():
    g=group()
    for s in S:
        # Dry bay: all fixtures outside the clear opening. Painted lines inlaid in the floor.
        box((6,.19,2.91),(-9,s*3.095,2.348),'slate',.012)
        box((.24,.322,2.85),(-12,s*3.161,2.345),'yellow',.012)
        for i in range(5):box((.021,.319,.235),(-12.13,s*3.161,1.18+i*.531),'black')
        for j in range(3):
            x=-11+2*j
            plate(x,s*2.22,.922,1.83,.093,'yellow',.008,0)
            box((1.76,.048,.122),(x,s*3.024,3.39),'cream',.01)
            box((1.749,.074,.085),(x,s*2.743,3.821),'lamp',.01)
            box((.095,.074,2.81),(x+.88,s*3.037,2.348),'teal')
    plate(-9,0,.912,6,6.168,'slate',.303,.024)
    for j in range(6):
        for i in range(4):plate(-11.5+j,(i-1.5)*1.5,.92,.993,1.49,'deck',.023,.004)
    box((.153,6,2.91),(-5.9235,0,2.35),'teal',.013)
    for y in steps(-2.86,2.86,7):box((.052,.089,2.84),(-5.976,y,2.35),'iron')
    box((.125,5.97,.378),(-12.022,0,3.986),'black',.012)
    txt('01    /    KEEP CLEAR',.315,(-12.09,0,3.978),BACK)
    for t in S:
        plate(-10.4,t*.605,4.207,1.32,.109,'yellow',.036)
        plate(-10.4+t*.605,0,4.207,.11,1.1,'yellow',.036)
        box((.079,.058,.407),(-9.913,t*.338,3.986),'iron',.006)
        drum((-9.981,t*.338,3.99),.041,.386,'steel',12,'Z')
    for z in steps(3.806,4.154,5):drum((-9.994,0,z),.024,.745,'yellow',10)
    for i in range(3):plate(-10.37+(i-1)*.302,.69,4.209,.183,.13,'iron',.034)

    move(g,(-6,0,0))
    g=group()
    box((.148,5.82,.727),(12.092,0,3.644),'teal',.029)
    box((.043,5.576,.609),(12.171,0,3.644),'black',.014)
    txt('01   /   BREAKWATER',.457,(12.198,0,3.646),F)
    for s in S:
        for t in S:pin((12.203,2.697*s,3.644+t*.222),'X',.036)

    move(g,(6,0,0))
def weld(x,y,l,a=0):
    # Flush butt joint. The dark heat band and bead sit below the tread datum.
    g=group()
    box((l,.132,.008),(0,0,4.191),'oxide')
    box((l,.082,.009),(0,0,4.1925),'iron')
    box((l,.045,.01),(0,0,4.194),'steel')
    for j in range(round(l*3)):
        box((.039,.064,.01),(-l/2+(j+.5)*l/round(l*3),0,4.195),'patina',0,.31)
    move(g,(x,y,0),(0,0,a))
def hull():
    heritage()
    box((19.39,5.03,2.89),(-2.285,0,2.373),'iron',.072)
    for s in S:
        box((10.4,1.97,2.9),(12.61,s*1.54,2.37),'iron',.055)
        box((25.35,.464,2.895),(-5.3,s*3.313,2.38),'black',.046)
        box((25.49,3.15,.58),(-5.23,s*5,3.54),'iron',.033)
        for z in (1.49,1.97,2.45):drum((-5.23,s*3.65,z),.153,25.36,'oxide' if z==1.97 else 'slate',12,'X')
        for j in range(18):
            x=-17+2*j
            # Outrigger box, concrete coping, replaceable rub irons.
            box((1.984,.42,.943),(x,s*9.79,3.546),'con',.045)
            box((1.985,.349,.19),(x,s*9.854,4.058),'teal',.016)
            for t in S:
                box((.103,.12,.965),(x+t*.822,s*10,3.56),'iron',.009)
                for z in (3.243,3.877):pin((x+t*.822,s*10.068,z),'Y',.039)
            if j%3==0 or 6<=j<12 and j%2:
                box((1.39,.04,.276),(x,s*10.008,3.59),'black')
                strip(x,s*10.034,3.59,1.34,.248,7)
            else:
                box((.534,.108,.271),(x,s*10.025,3.59),'iron',.023)
                box((.448,.057,.172),(x,s*10.094,3.59),'cream',.017)
                for t in S:box((.02,.078,.211),(x+t*.166,s*10.119,3.593),'steel')
            bar((x,s*8.78,3.18),(x,s*9.81,3.736),.197,'slate',.21,0)
            box((.236,3.05,.401),(x,s*8.07,3.671),'slate')
            if abs(x)<6:
                box((.201,3.23,1.66),(x,s*4.975,2.989),'slate',.018)
                bar((x,s*3.62,1.42),(x,s*6.49,3.32),.23,'teal',.25,0)
        for t in S:
            for j in range(4):
                if t>0 and j<2:continue
                y=(3.06+(j+.5)*1.687)*s
                box((.36,1.663,.85),(t*17.84,y,3.53),'con',.042)
                for u in S:box((.099,.086,.91),(t*18.02,y+.686*u,3.54),'iron')
                box((.084,.48,.217),(t*18.064,y,3.53),'black',.014)
                box((.044,.392,.141),(t*18.123,y,3.53),'red' if t<0 else 'lamp',.012)
        # Two louvre banks flank the future centre throat.
        y=s*1.525
        box((.23,1.91,2.79),(17.91,y,2.377),'slate',.036)
        box((.086,1.801,1.87),(18.031,y,2.001),'shadow',.013)
        for i in range(11):B((.125,1.743,.089),(18.088,y,1.237+.153*i),'patina',.009,(0,.423,0))
        box((.061,1.42,.236),(18.127,s*1.885,3.081),'black')
        strip(18.163,1.885*s,3.081,1.396,.215,7,'X')
        box((.122,.422,.21),(18.165,2.13*s,2.676),'cream',.021)
    box((10.4,1.13,.46),(12.61,0,1.132),'black',.025)
    box((.201,1.14,1.04),(17.91,0,3.322),'slate',.018)
    def deck(x0,x1,y0,y1,kind='old',h=.36):
        nx=ceil((x1-x0)/2.21);ny=ceil(abs(y1-y0)/2.11)
        dx=(x1-x0)/nx;dy=(y1-y0)/ny
        for i in range(nx):
            for j in range(ny):
                x=x0+(i+.5)*dx;y=y0+(j+.5)*dy
                k=('deck' if (i+j*7)%5 else 'slate') if kind=='old' else ('blue' if (i+3*j)%7==2 else 'steel' if (i+2*j)%6==3 else 'rolled')
                plate(x,y,4.193,dx,abs(dy),k,h,.009)
                for t in S:
                    box((.044,.044,.005),(x+t*(dx/2-.075),y+t*(abs(dy)/2-.075),4.195),'iron',0,.44)
    deck(-18,-16.95,-.55,.55);deck(-15.85,-6,-.55,.55)
    deck(-6,6,-8,8,'new')
    deck(6,7.44,-.55,.55);deck(9.46,14,-.55,.55,'old',.114)
    for s in S:
        deck(-18,-6,s*.55,s*8);deck(6,12,s*.55,s*8)
        deck(12,18,s*.55,s*2.55);deck(12,18,s*5.25,s*8);deck(12,14,s*3.8,s*5.25)
        deck(13.84,14,s*2.55,s*3.8,'old',.07)
        deck(-18,18,s*8,s*10,'new')
        for j in range(28):
            x=14+(j+.5)/7
            plate(x,s*3.9,4.194,.112,2.70,'slate',.071,.006)
        for y in (2.58,5.22):
            box((4,.074,.115),(16,y*s,4.071),'iron')
            plate(16,y*s,4.2,4,.055,'yellow',.007,0)
        for y in (2.57,3.78):plate(12.92,y*s,4.2,1.86,.064,'yellow',.127,.005)
        for j in range(17):
            x=-16+j*2
            plate(x,7.66*s,4.199,1.89,.067,'yellow',.008,0)
            plate(x,9.16*s,4.199,1.84,.047,'cream',.008,0)
            if j%2==0:
                plate(x,8.91*s,4.196,.61,.157,'black',.013,0)
                plate(x,8.91*s,4.2,.505,.098,'lamp',.01,0)
                for t in S:plate(x+t*.18,s*8.91,4.203,.029,.147,'steel',.014,0)
        for j in range(12):
            x=-11.3+j*1.92
            plate(x,s*4.104,4.195,1.902,.441,'black',.015,0)
            for i,k in enumerate(['oxide','teal','patina']):box((1.919,.072,.014),(x,s*(4+i*.105),4.192),k)
            for i in range(8):plate(x+(i-3.5)*.235,s*4.104,4.204,.061,.46,'steel',.012,0)
        for x in [-12.58,-10.75,-3.6,1.12,8.23,11.1]:
            y=(1.424 if x<0 else 2.16)*s
            plate(x,y,4.196,1.53,.824,'iron',.014)
            plate(x,y,4.199,1.436,.736,'patina',.013)
            for t in S:plate(x+.562*t,y,4.204,.065,.229,'black',.01,.003)
            for i in range(6):plate(x+(i-2.5)*.133,y,4.205,.065,.491,'slate',.01,0)
        for x in (-15.34,15.34):
            for j in range(10):plate(x,(j+.5)*.714*s,4.2,.066,.641,'yellow',.011,0)
        weld(s*6,0,16,pi/2);weld(0,s*8,36)
        for x in (-6,6):
            box((.45,.089,.99),(x,s*10.021,3.591),'blue',.02)
            for i in S:
                for j in S:pin((x+i*.147,s*10.078,3.59+j*.357),'Y',.038)
        for j in range(6):
            plate(-5+j*2,s*5.96,4.2,1.93,.069,'cream',.012,0)
    for j in range(28):plate(14+(j+.5)/7,0,4.194,.112,1.1,'slate',.071,.006)
    for s in S:plate(16,s*.514,4.2,4,.061,'yellow',.012,0)
    plate(-4.15,-5.31,4.196,3.19,.72,'blue',.012)
    txt('TEMPORARY  /  02',.319,(-4.15,-5.31,4.20),(0,0,0))
table={'Hull':(hull,60000,2048),'Rails':(rails,35000,2048)}
def scaffold(s):
    # Modular four-bay shoring. Feet keep the planks clear of uneven ground.
    for i in range(5):
        x=(i-2)*2.94
        for y in (.135,1.465):
            y*=s
            plate(x,y,.07,.24,.27,'iron',.07,0)
            C(.053,.37,(x,y,.223),'steel','Z',8)
            box((.084,.084,5.274),(x,y,2.963),'teal')
            for z in (.41,2.26,4.49,5.54):box((.114,.114,.112),(x,y,z),'yellow')
        for z in (.36,2.27,4.48):box((.102,1.5,.132),(x,s*.8,z),'iron')
    for z in (2.4,4.61):
        for j in range(4):
            x=(j-1.5)*2.94
            for y in (.365,.797,1.229):
                plate(x,y*s,z,2.935,.412,'patina',.078,0)
            bar((x-1.47,s*1.48,z-1.98),(x+1.47,s*1.48,z-.115),.056,'steel',bev=0)
            bar((x+1.47,s*1.55,z-1.98),(x-1.47,s*1.55,z-.115),.056,'slate',bev=0)
        box((12,.076,.19),(0,1.462*s,z+.049),'orange')
        for y in (.154,1.456):box((12,.093,.111),(0,y*s,z-.105),'iron')
    for z in (5.08,5.56):
        box((12,.071,.08),(0,1.471*s,z),'yellow')
        for x in (-5.88,5.88):box((.067,1.404,.072),(x,.8*s,z),'yellow')
    for z in steps(.3,4.3,15):box((.055,1.29,.048),(-5.88,.8*s,z),'steel')
    for x in (-4.41,4.41):
        box((1.65,.045,.332),(x,s*1.53,4.53),'black')
        strip(x,s*1.557,4.53,1.56,.29,8)
def section():
    for j in range(6):
        x=(j-2.5)*2
        for s in S:
            plate(x,s,.78,2,2,'blue' if j==2 else 'steel' if j==4 else 'slate',.21,.023)
            box((.151,3.88,.516),(x+s*.51,0,.299),'iron')
            box((.26,3.88,.083),(x+s*.51,0,.0415),'teal')
    for s in S:
        box((12,.14,.51),(0,s*1.92,.317),'blue',.016)
        box((12,.18,.091),(0,s*1.909,.062),'iron')
        for x in (-4.5,4.5):
            y=s*1.54
            plate(x,y,.875,.64,.43,'oxide',.101,.012)
            T(.217,.111,.117,(x,y,1.052),'yellow','Y',16)
            for t in S:box((.065,.36,.124),(x+t*.188,y,.91),'iron')
            box((1.31,.034,.296),(x,s*1.974,.342),'black')
            strip(x,s*1.997,.342,1.25,.251,6)
        box((.128,3.78,.427),(s*5.91,0,.332),'teal')
    for x in range(-5,6):box((.096,3.72,.022),(x,0,.551),'patina')
def skiff():
    # Four ducted propulsors, split keels, open belly and a recessed swivel hook.
    for s in S:
        y=s*1.31
        P([(-3.62,.23),(-3.16,0),(3.16,0),(3.62,.23),(3.57,.34),(3.13,.15),(-3.13,.15),(-3.57,.34)],.183,(0,y,0),'iron','XZ',0)
        P([(-3.67,.72),(-3.27,.491),(3.27,.491),(3.67,.72),(3.33,1.24),(-3.33,1.24)],.51,(0,y,0),'teal','XZ',.046)
        box((6.56,.56,.091),(0,y,1.247),'cream')
        box((2.83,.055,.37),(0,s*1.58,.93),'black')
        strip(0,s*1.615,.93,2.74,.29,9)
        for t in S:
            x=3.26*t
            for u in S:bar((t*2.43,y,.109),(t*2.43+u*.406,y,.662),.142,'steel',bev=0)
            box((.24,.61,.82),(t*1.69,y,.898),'yellow')
            p=V((x,2.28*s,1.71))
            box((.67,.52,.259),(x,1.295*s,1.315),'iron')
            box((.48,.558,.085),(x,1.295*s,1.313),'orange')
            L([(1.035,-.354),(1.163,-.355),(1.22,-.253),(1.22,.285),(1.034,.284),(1.035,-.354)],p,'teal','Z',16)
            T(1.226,1.025,.096,p+Z*.302,'yellow','Z',16)
            for j in (0,1):
                box((2.11,.102,.098),p-Z*.219,'iron',0,pi/4+j*pi/2)
            C(.202,.232,p-Z*.151,'iron','Z',12)
            for u in S:box((.152,.196,.039),p+V((u*1.119,0,.351)),'black')
        box((1.334,2.33,.512),(s*2.806,0,.834),'iron',.075)
        for j in range(5):box((.093,1.82,.139),(s*2.801+j*.17-.34,0,1.129),'steel')
        box((.632,1.14,.725),(s*3.58,0,.916),'teal',.097)
        for t in S:box((.23,.199,.131),(s*3.86,t*.418,1.03),'lamp' if s>0 else 'red')
        bar((0,s*1.305,1.203),(0,s*.316,1.61),.29,'yellow',.33,0)
    box((.807,.891,.449),(0,0,1.466),'iron',.053)
    drum((0,0,1.39),.247,1.014,'orange',10)
    C(.104,.59,(0,0,1.028),'steel','Z',10)
    P([(-.09,.814),(.09,.814),(.087,.595),(-.11,.462),(-.12,.295),(-.036,.219),(.12,.238),(.249,.379),(.234,.184),(.105,.089),(-.13,.082),(-.284,.214),(-.299,.484),(-.09,.656)],.147,(0,0,0),'yellow','XZ',.014)
    drum((3.922,0,.938),.235,.164,'black',16,'X')
def fan():
    for j in range(9):
        g=group()
        P([(.109,-.071),(.782,-.127),(.969,-.038),(.957,.086),(.572,.097),(.133,.046)],.037,(0,0,0),'slate','XY',.007,(.185,0,0))
        box((.074,.176,.041),(.893,.01,.004),'yellow',0)
        move(g,rot=(0,0,tau*j/9))
    L([(0,-.061),(.217,-.061),(.242,.036),(.149,.172),(0,.172)],(0,0,0),'teal','Z',24)
    pin((0,0,.176),'Z',.071,'steel')
table.update(Scaffold=(lambda:scaffold(-1),3000,2048),Scaffold_L=(lambda:scaffold(1),3000,2048),Section=(section,3000,2048),BigSkiff=(skiff,3000,2048),BigSkiff_Fan=(fan,3000,1024),BigSkiff_Lens=(lambda:drum((0,0,0),.179,.052,'glass',24,'X'),3000,1024))
def blank():
    plate(8.45,0,4.193,2.02,1.1,'slate',.131,.009)
    plate(8.45,0,4.196,1.91,1.01,'iron',.038,.008)
    for i in range(13):plate(8.45+(i-6)*.143,0,4.2,.112,.978,'patina',.028,.005)
    for s in S:
        plate(8.45,s*.483,4.204,1.95,.061,'yellow',.02,.003)
        for t in S:plate(8.45+t*.757,s*.318,4.205,.183,.078,'black',.021,.004)
table['BlankingPlate']=(blank,3000,1024)
