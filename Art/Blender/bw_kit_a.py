"""A. City origin for hull/rails/intakes/pad, ankle of turret column, axles and link pitch.
Stair origin at top landing, ramp at upper hinge. Both run aft down local -X."""
from bw_kit import *
def wheel(big):
    r=1.218 if big else .45;n=40 if big else 24
    drum((0,0,0),r,1.22,'rubber',n)
    for t in S:
        for rad,y,h,k in [(.971,.602,.08,'iron'),(.908,.634,.04,'steel'),(.866,.65,.041,'patina'),(.732,.661,.047,'black'),(.451,.677,.037,'slate'),(.34,.696,.042,'oxide'),(.247,.72,.045,'steel'),(.194,.74,.043,'iron')]:
            drum((0,y*t,0),rad*r,h,k,n)
        for j in range(12 if big else 8):
            a=tau*j/(12 if big else 8);sn,cs=sin(a),cos(a)
            B((.106*r,.052,.343*r),(.567*r*sn,.68*t,.567*r*cs),'slate',.007,(0,a,0))
            for rad,y in [(.806,.68),(.29,.724)]:pin((rad*r*sn,y*t,rad*r*cs),'Y',.029*r)
        pin((0,.766*t,0),'Y',.075*r,'patina')
def link():
    # Overlapping hinge barrels remain visible between chamfered shoes on the bends.
    P([(-.244,-.061),(.244,-.061),(.256,.064),(.217,.12),(-.217,.12),(-.256,.064)],1.477,(0,0,0),'iron','XZ',.009)
    drum((.253,0,.019),.083,1.488,'oxide',12)
    for s in S:
        drum((.253,.73*s,.019),.064,.04,'steel',10)
        pin((.253,.737*s,.019),'Y',.021,'black')
        box((.326,.45,.062),(0,s*.4,.13),'patina',.013)
        box((.094,.714,.084),(0,s*.35,.158),'steel',.008,s*.105)
        for t in S:pin((t*.146,.667*s,.122),'Z',.026,'oxide')
def bogie():
    box((5.89,1.96,.37),(0,0,3.285),'black',.048)
    for s in S:
        y=s*.888
        P([(-2.81,3.19),(-2.56,2.86),(-1.93,2.66),(1.93,2.66),(2.56,2.86),(2.81,3.19)],.155,(0,y,0),'teal','XZ',.036)
        box((5.76,.165,.117),(0,s*.941,3.16),'yellow',.016)
        for i in range(-4,5):
            x=i*.55
            box((.501,.055,.23),(x,s*.979,2.98),'slate',.019)
            for t in S:pin((x+t*.17,1.012*s,2.978),'Y',.033)
        for t in S:
            x=t*1.5
            bar((x,s*.889,1.5),(x*.62,y,2.88),.169,'iron',.19,.018)
            bar((x,s*.88,1.5),(x*1.37,y,2.87),.145,'slate',.19,.016)
            drum((x,s*.842,1.5),.213,.194,'oxide',24);drum((x,s*.96,1.5),.155,.102,'steel',16);pin((x,s*1.025,1.5),'Y',.077,'black')
            rod((t*1.13,s*.937,2.47),(t*.55,s*.937,1.61),.064,'steel')
            rod((t*1.13,s*.937,2.47),(t*.85,s*.937,2.059),.102,'orange')
            for z in (.72,2.28):
                if t!=1:continue
                bar((0,s*.864,z),(.35,s*.864,1.5),.109,'oxide',.128,.01)
                drum((0,s*.851,z),.113,.21,'iron');pin((0,s*.966,z),'Y',.061)
        box((2.59,.157,.308),(0,y,1.5),'teal',.022)
        for x in steps(-1.15,1.15,7):pin((x,s*.975,1.5),'Y',.036)
        for x in (-2,0,2):box((.463,.42,.522),(x,.69*s,3.635),'slate',.03)
    for x in (-1.5,1.5):drum((x,0,1.50),.135,1.82)
def station():
    L([(0,0),(.57,0),(.57,.064),(.526,.103),(.43,.103),(.37,.29),(.37,1.22),(.45,1.31),(.45,1.43),(0,1.43)],(0,0,0),'teal','Z',40)
    for z,r,h,k in [(.076,.566,.058,'iron'),(.32,.393,.058,'black'),(1.126,.385,.092,'yellow'),(1.388,.47,.069,'black'),(1.485,.489,.13,'patina')]:
        C(r,h,(0,0,z),k,'Z',40)
    for i in range(12):
        a=i*pi/6
        pin((.503*cos(a),.503*sin(a),.118),'Z',.029)
        box((.109,.056,.704),(.352*cos(a),.352*sin(a),.709),'iron',.008,a)
    for t in S:
        y=t*.532
        P([(-.24,.24),(.37,.24),(.47,.42),(.47,1.27),(.36,1.45),(-.12,1.45),(-.24,1.22)],.1,(0,y,0),'teal','XZ',.019)
        box((.57,.121,.073),(.125,y,1.413),'yellow',.009)
        for z in (.434,1.242):
            box((.511,.165,.062),(.087,y,z),'iron',.006)
            for x in (-.12,.29):pin((x,t*.621,z),'Y',.022)
table={'Link':(link,700,1024),'BigWheel':(lambda:wheel(True),6000,2048),'SmallWheel':(lambda:wheel(False),6000,1024),'Bogie':(bogie,25000,2048),'Station':station}
for suffix,s in [('R',-1),('L',1)]:
    table['Intake_'+suffix]=lambda s=s:intake(s)
    table['Intake_'+suffix+'_Surface']=(lambda s=s:surface(intake_rows(s),.72),3000,2048)
def hull():
    # Girder box ends at the garage bulkhead. No hidden slab across hatch or throat.
    box((17.83,4.93,2.96),(2.915,0,2.4),'iron',.082)
    for x in steps(-5.8,11.5,9):box((.26,5.07,2.79),(x,0,2.39),'slate',.035)
    def deck(x1,x2,y1,y2,h=.36):
        nx=ceil((x2-x1)/2.1);ny=ceil((y2-y1)/1.85)
        for i in range(nx):
            for j in range(ny):
                l=(x2-x1)/nx;d=(y2-y1)/ny;x=x1+(i+.5)*l;y=y1+(j+.5)*d
                plate(x,y,4.2,l,d,'deck' if (i*13+j)%5 else 'slate',h,.012)
                for s in S:
                    for t in S:drum((x+s*(l/2-.073),y+t*(d/2-.073),4.201),.016,.006,'iron',6,'Z')
    deck(-12,-10.95,-.55,.55);deck(-9.85,6,-.55,.55)
    deck(6,12,-2.55,2.55)
    for s in S:
        def band(x1,x2,a,b,h=.36):deck(x1,x2,*sorted((a*s,b*s)),h)
        band(-12,6,.55,8);band(6,12,5.25,8);band(6,8,3.8,5.25)
        band(7.82,8,2.55,3.8,.073)
        for j in range(28):
            x=8+(j+.5)/7
            plate(x,s*3.9,4.2,.112,2.70,'slate',.071,.006)
            for y in (2.63,5.17):pin((x,s*y,4.198),'Z',.015)
        for y in (2.58,5.22):
            box((4,.074,.115),(10,y*s,4.071),'iron')
            plate(10,y*s,4.207,4,.055,'yellow',.007,0)
        for y in (2.57,3.78):box((1.86,.064,.127),(6.92,y*s,4.175),'yellow',.008)
        # Twin box girders and diagonal knees, clear of the running return.
        box((19.36,.49,2.81),(-2.3,s*3.31,2.34),'black',.049)
        box((19.68,3.97,.53),(-2.16,s*5.61,3.565),'iron',.05)
        for j in range(3):drum((-2.14,s*3.64,1.51+j*.437),.142,19.5,'oxide' if j==1 else 'slate',16,'X')
        for j in range(12):
            x=-11+j*2
            box((1.983,.42,.943),(x,s*7.79,3.546),'con',.054)
            box((1.988,.347,.19),(x,s*7.858,4.066),'teal',.017)
            for t in S:
                box((.103,.12,.965),(x+t*.825,s*8,3.56),'iron',.009)
                for z in (3.246,3.872):pin((x+t*.825,s*8.069,z),'Y',.039)
            if j%3==0:
                box((1.382,.04,.276),(x,s*8.008,3.59),'black',.008)
                strip(x,s*8.034,3.59,1.34,.248,7)
            else:
                box((.534,.108,.271),(x,s*8.025,3.59),'iron',.025)
                box((.448,.057,.172),(x,s*8.094,3.59),'cream',.018)
                for t in S:box((.02,.078,.211),(x+t*.166,s*8.119,3.593),'steel')
            bar((x,s*6.72,3.18),(x,s*7.81,3.736),.197,'slate',.233,.016)
        for t in S:
            for j in range(3):
                y=(3.06+(j+.5)*1.56)*s
                if t==1 and j<2:continue
                box((.36,1.532,.85),(t*11.84,y,3.53),'con',.042)
                for u in S:box((.099,.086,.91),(t*12.02,y+.624*u,3.54),'iron')
                box((.084,.48,.217),(t*12.064,y,3.53),'black',.014)
                box((.044,.392,.141),(t*12.123,y,3.53),'red' if t<0 else 'lamp',.012)
        for j in range(2):
            y=(.615+j*1.23)*s
            box((.23,1.211,2.79),(11.91,y,2.377),'slate',.036)
            box((.086,1.114,1.87),(12.031,y,2.001),'shadow',.013)
            for i in range(11):B((.125,1.058,.089),(12.088,y,1.237+.153*i),'patina',.009,(0,.423,0))
        box((.061,1.42,.236),(12.127,s*1.885,3.081),'black')
        strip(12.163,1.885*s,3.081,1.396,.215,7,'X')
        box((.122,.422,.21),(12.165,2.13*s,2.676),'cream',.021)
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
        # Flush maintenance strips, cable ducts, oil sumps and worn walking paint.
        for j in range(11):
            x=-10+j*2
            plate(x,5.786*s,4.21,1.94,.067,'yellow',.01,0)
            plate(x,7.16*s,4.21,1.84,.047,'cream',.01,0)
            if j%2==0:
                plate(x,6.91*s,4.215,.61,.153,'black',.015,0)
                plate(x,6.91*s,4.23,.5,.096,'lamp',.019)
                for t in S:plate(x+t*.18,s*6.91,4.234,.029,.147,'steel',.021,0)
        for j in range(7):
            x=-7.2+j*1.92
            plate(x,s*4.104,4.211,1.902,.441,'black',.011,0)
            for i,k in enumerate(['oxide','teal','patina']):drum((x,s*(4+i*.105),4.217),.018,1.919,k,8,'X')
            for i in range(10):plate(x+(i-4.5)*.19,s*4.104,4.239,.061,.46,'steel',.012,0)
        for x in [-6.58,-4.75,2.23,5.1]:
            y=(1.424 if x<0 else 2.16)*s
            plate(x,y,4.214,1.53,.824,'iron',.014)
            plate(x,y,4.224,1.436,.736,'patina',.013)
            for t in S:
                plate(x+.562*t,y,4.229,.065,.229,'black',.01,.003)
                for u in S:pin((x+.658*t,y+u*.303,4.227),'Z',.017)
            for i in range(6):plate(x+(i-2.5)*.133,y,4.231,.065,.491,'slate',.01,0)
        for x in (-9.34,9.34):
            for j in range(8):plate(x,(j+.5)*.714*s,4.211,.066,.641,'yellow',.011,0)
    box((.148,5.82,.727),(12.092,0,3.644),'teal',.029)
    box((.043,5.576,.609),(12.171,0,3.644),'black',.014)
    txt('01   /   BREAKWATER',.457,(12.198,0,3.646),F)
    for s in S:
        for t in S:pin((12.203,2.697*s,3.644+t*.222),'X',.036)
    plate(-9,0,.912,6,6.168,'slate',.303,.024)
    for j in range(6):
        for i in range(4):plate(-11.5+j,(i-1.5)*1.5,.92,.993,1.49,'deck',.023,.004)
    box((.153,6,2.91),(-5.9235,0,2.35),'teal',.013)
    for y in steps(-2.86,2.86,7):box((.052,.089,2.84),(-5.976,y,2.35),'iron')
    box((.125,5.97,.378),(-12.022,0,3.986),'black',.012)
    txt('01    /    KEEP CLEAR',.315,(-12.09,0,3.978),BACK)
    for t in S:
        plate(-10.4,t*.605,4.231,1.32,.109,'yellow',.036)
        plate(-10.4+t*.605,0,4.231,.11,1.1,'yellow',.036)
        box((.079,.058,.407),(-9.913,t*.338,3.986),'iron',.006)
        drum((-9.981,t*.338,3.99),.041,.386,'steel',12,'Z')
    for z in steps(3.806,4.154,5):drum((-9.994,0,z),.024,.745,'yellow',10)
    for i in range(3):plate(-10.37+(i-1)*.302,.69,4.237,.183,.13,'iron',.034)
table['Hull']=(hull,90000,4096)
def rails(phase):
    bright=phase>=3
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
        for t in S:
            y=s*7.884
            rail((t*.649,y),(t*6.47,y));rail((t*6.47,y),(t*8.975,y),True)
            rail((t*8.975,y),(t*11.89,y))
            if bright:box((11.234,.109,.156),(t*6.271,y,4.324),'yellow')
        if s==1:rail((-11.89,3.37),(-11.89,7.884))
        else:
            rail((-11.89,-7.884),(-11.89,-5.36))
            rail((-11.89,-3.56),(-11.89,-3.39))
        rail((11.89,0),(11.89,3.27*s))
        rail((11.89,3.27*s),(11.89,5.38*s),not bright)
        rail((11.89,5.38*s),(11.89,7.884*s))
        rail((-10.998,s*.632),(-9.80,s*.632))
        if phase==4:
            y=-4.46+s*.898
            box((.94,.113,1.138),(-11.565,y,4.769),'teal',.018)
            box((1.01,.132,.096),(-11.565,y,5.343),'yellow',.009)
            box((.124,.154,1.212),(-11.97,y,4.806),'iron',.009)
    rail((-11.012,-.632),(-11.012,.632))
def padarm():
    for s in S:
        for y in (1.12,3.104):
            y*=s
            box((4.58,.212,.216),(-14.11,y,4.089),'teal',.024)
            low=3.787 if abs(y)<3 else 3.45
            P([(-16.37,3.985),(-12,low),(-12,low+.182),(-15.4,4.021)],.189,(0,y,0),'iron','XZ',.014)
            for i in range(5):
                x=-12.34-.77*i;h=(.187-i*.033 if abs(y)<3 else .481-i*.088)
                box((.109,.145,h),(x,y,4-h/2),'patina')
                pin((x,y+.118*s,4.098),'Y',.039)
            box((.26,.198,4.187-low),(-12.03,y,(4.187+low)/2),'iron',.027)
            for z in (low+.084,4.05):pin((-12.17,y,z),'X',.044)
        for i in range(4):
            x=-12.65-i*1.041
            bar((x+.5,s*1.13,4.07),(x-.5,s*3.115,4.07),.107,'slate')
            box((.824,.077,.137),(x,s*3.226,4.098),'black')
            strip(x,s*3.268,4.096,.791,.133,4)
    for x in (-12.38,-14.3,-16.27):box((.172,6.388,.201),(x,0,4.093),'slate',.013)
    box((.18,6.588,.274),(-16.317,0,4.059),'teal',.018)
    box((.044,3.334,.255),(-16.441,0,4.069),'black',.009)
    txt('01   /   KEEP CLEAR',.248,(-16.469,0,4.067),BACK)
    for i in (0,1,5,6):
        y=(i-3)*.879
        box((.051,.73,.183),(-16.413,y,4.069),'black')
        if i%2:strip(-16.442,y,4.069,.73,.178,4,'X')
        else:box((.046,.271,.122),(-16.454,y,4.069),'red',.012)
def stairs(long):
    l,d,n=(5.96,1.64,24) if long else (3.2,1.2,18)
    dx=l/n;dz=4.2/n
    for i in range(n):
        x=-(i+.5)*dx;z=-i*dz
        plate(x,0,z,dx,d-.121,'slate',.062,.007)
        plate(x-dx*.5+.025,0,z+.003,.048,d-.135,'yellow',.032,0)
        for u in (-1,0,1):plate(x+.04+u*.031,0,z+.004,.012,d-.212,'iron',.012,0)
    for t in S:
        y=t*(d/2-.045)
        P([(0,0),(-l,-4.2+dz*.34),(-l,-4.2),(-l+.22,-4.2),(0,-.305)],.09,(0,y,0),'iron','XZ',.009)
        for z,r,k in [(1.038,.038,'yellow'),(.592,.021,'steel')]:
            rod((-.045,y,z),(-l+.045,y,z-4.2+dz),r,k,10)
        for i in range(0,n+1,3):
            x=-.045-i*(l-.09)/n;z=-(4.2-dz)*i/n
            box((.063,.067,1.144),(x,y,z+.462),'teal',.006)
            pin((x,t*(d/2-.018),z-.064),'Y',.026)
    box((.27,d-.04,.088),(-l+.135,0,-4.156),'patina',.009)
def ramp(long):
    l,d=(5.8,5.96) if long else (2.6,5.8)
    P([(0,0),(-l,0),(-l+.42,-.17),(-.16,-.17),(0,-.11)],d,(0,0,0),'orange','XZ',.008)
    for t in S:
        y=t*(d/4-.018)
        plate(-l/2,y,.012,l-.103,d/2-.247,'slate',.028)
        for i in range(19 if long else 9):
            x=-.155-i*(l-.41)/(18 if long else 8)
            box((.072,d/2-.363,.036),(x,y,.026),'patina',.008)
        box((l-.12,.127,.112),(-l/2,t*(d/2-.067),.035),'yellow',.01)
        for i in range(4):
            x=-.16-(l-.35)*i/3
            box((.139,.148,.155),(x,t*(d/2-.079),.011),'iron',.007)
            pin((x,t*(d/2-.079),.094),'Z',.03)
        for i in range(4):drum((-.094,t*(.33+i*.712),-.041),.09,.472,'iron',12)
        for i in range(4):box((l-.68,.104,.121),(-l/2+.109,t*(.385+i*.71),-.204),'iron',.006)
    plate(-l+.069,0,.021,.138,d-.321,'steel',.034)
for i in (1,3,4):table['Rails_'+str(i)]=lambda i=i:rails(i)
table.update(PadArm=padarm,Stair_1=lambda:stairs(False),Ramp_1=lambda:ramp(False))
