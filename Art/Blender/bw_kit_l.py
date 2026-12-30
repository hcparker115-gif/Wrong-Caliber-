"""Outriggers. Model metres, -Y starboard. Body pieces at city zero, crawler at ground centre."""
from bw_kit import *
from bw_kit_e import heritage,plate,weld
from bw_kit_f import nose as old_nose

def hull():
    # Retain the first ship's dry bay, nested hatch ladder and numbered shutters.
    heritage()
    for o in list(bpy.context.scene.objects):
        o.location.x+=6 if o.location.x>0 else -6
    box((31.39,5.03,2.89),(-2.285,0,2.373),'iron',.072)
    box((10.4,1.13,.46),(18.61,0,1.132),'black',.025)
    box((.201,1.14,1.04),(23.91,0,3.322),'slate',.018)
    def deck(a,b,y0,y1,k='deck',h=.36):
        nx=ceil((b-a)/2.21);ny=ceil(abs(y1-y0)/2.11)
        dx=(b-a)/nx;dy=(y1-y0)/ny
        for i in range(nx):
            for j in range(ny):
                x=a+(i+.5)*dx;y=y0+(j+.5)*dy
                col=k if (i+3*j)%7 else ('slate' if k=='deck' else 'steel')
                plate(x,y,4.193,dx,abs(dy),col,h,.002)
                for t in S:box((.046,.046,.005),(x+t*(dx/2-.077),y+t*(abs(dy)/2-.077),4.195),'iron',0,.44)
    deck(-24,-22.95,-.55,.55);deck(-21.85,-12,-.55,.55)
    deck(12,13.44,-.55,.55);deck(15.46,20,-.55,.55,'deck',.114)
    deck(-6,6,-8,8,'rolled')
    for s in S:
        deck(min(6*s,12*s),max(6*s,12*s),-8,8,'blue')
        deck(-24,-12,s*.55,s*8);deck(12,18,s*.55,s*8)
        deck(18,24,s*.55,s*2.55);deck(18,24,s*5.25,s*8);deck(18,20,s*3.8,s*5.25)
        deck(19.84,20,s*2.55,s*3.8,'deck',.07)
        deck(-24,24,s*8,s*10,'rolled')
        deck(-24,24,s*10,s*16,'slate',.286)
        box((10.4,1.97,2.9),(18.61,s*1.54,2.37),'iron',.055)
        box((37.35,.464,2.895),(-5.3,s*3.313,2.38),'black',.046)
        box((37.49,3.15,.58),(-5.23,s*5,3.54),'iron',.033)
        for z in (1.49,1.97,2.45):drum((-5.23,s*3.65,z),.153,37.36,'oxide' if z==1.97 else 'slate',12,'X')
        # Original outer coping still buried under the new splice. New girders bridge both tracks.
        box((48,.412,.896),(0,s*9.788,3.551),'con',.025)
        for y in (10.26,12.04,14.64,15.81):
            box((47.9,.184,.68),(0,s*y,3.613),'iron')
            box((47.9,.294,.086),(0,s*y,3.262),'teal')
        for j in range(24):
            x=-23+2*j
            box((.228,9.28,.433),(x,s*11.19,3.701),'slate')
            box((.322,6,.083),(x,s*12.97,3.456),'patina')
            if abs(x)<12:
                box((.193,3.23,1.66),(x,s*4.975,2.989),'slate')
                bar((x,s*3.62,1.42),(x,s*6.49,3.32),.23,'teal',.25,0)
            box((1.991,.325,.58),(x,s*15.82,3.592),'con',.024)
            box((1.992,.37,.27),(x,s*15.83,4.004),'teal',.013)
            box((.108,.124,.85),(x+.864,s*15.994,3.704),'iron')
            if j%3==1:
                box((1.43,.034,.266),(x,s*15.99,3.595),'black')
                strip(x,s*16.011,3.595,1.392,.221,8)
            else:
                box((.656,.111,.238),(x,s*16.017,3.644),'iron',.018)
                box((.504,.058,.135),(x,s*16.097,3.644),'cream',.01)
                for u in S:box((.025,.05,.176),(x+u*.197,s*16.123,3.644),'steel')
            for y,k in [(7.66,'yellow'),(9.16,'cream'),(14.82,'yellow'),(15.42,'cream')]:
                plate(x,s*y,4.199,1.89,.065,k,.008,0)
            if j%2:
                plate(x,s*14.57,4.196,.59,.177,'black',.012,0)
                plate(x,s*14.57,4.2,.464,.108,'lamp',.008,0)
            if j%3==0:
                plate(x,s*10.38,4.197,.92,.18,'iron',.012,0)
                for i in range(5):box((.092,.168,.004),(x+(i-2)*.168,s*10.38,4.198),'yellow',0,.28)
        for t in S:
            for j in range(7):
                if t>0 and j<2:continue
                y=(3.06+(j+.5)*1.846)*s
                box((.36,1.819,.85),(t*23.84,y,3.53),'con',.035)
                for u in S:box((.098,.086,.91),(t*24.02,y+.76*u,3.54),'iron')
                box((.084,.48,.217),(t*24.064,y,3.53),'black')
                box((.044,.392,.141),(t*24.123,y,3.53),'red' if t<0 else 'lamp',.009)
        y=s*1.525
        box((.23,1.91,2.79),(23.91,y,2.377),'slate',.036)
        box((.086,1.801,1.87),(24.031,y,2.001),'shadow',.013)
        for i in range(11):B((.125,1.743,.089),(24.088,y,1.237+.153*i),'patina',.009,(0,.423,0))
        box((.061,1.42,.236),(24.127,s*1.885,3.081),'black')
        strip(24.163,1.885*s,3.081,1.396,.215,7,'X')
        box((.122,.422,.21),(24.165,2.13*s,2.676),'cream',.021)
        for y in (2.58,5.22):
            box((4,.074,.115),(22,y*s,4.071),'iron')
            plate(22,y*s,4.2,4,.055,'yellow',.007,0)
        for y in (2.57,3.78):plate(18.92,y*s,4.2,1.86,.064,'yellow',.127,.005)
        for j in range(12):
            x=-11.3+j*1.92
            plate(x,s*4.104,4.195,1.902,.441,'black',.015,0)
            for i,k in enumerate(['oxide','teal','patina']):box((1.919,.072,.014),(x,s*(4+i*.105),4.192),k)
            for i in range(8):plate(x+(i-3.5)*.235,s*4.104,4.2,.061,.46,'steel',.012,0)
        for x in (-18.58,-16.75,-3.6,1.12,14.23,17.1):
            y=(1.424 if x<0 else 2.16)*s
            plate(x,y,4.196,1.53,.824,'iron',.014,0)
            plate(x,y,4.199,1.436,.736,'patina',.013,0)
            for i in range(6):plate(x+(i-2.5)*.133,y,4.2,.065,.491,'slate',.01,0)
        weld(s*6,0,16,pi/2);weld(0,s*8,48)
        weld(s*12,0,20,pi/2);weld(0,s*10,48)
        for a in (6,12):
            for t in S:plate(s*a+t*.119,0,4.198,.063,19.98 if a==12 else 16,'oxide',.008,0)
        for t in S:plate(0,s*(10+t*.109),4.198,48,.052,'oxide',.009,0)
        plate(0,s*13.01,4.199,.081,5.98,'steel',.012,0)
        for j in range(6):plate(-5+j*2,s*5.96,4.2,1.93,.069,'cream',.012,0)
        for j in range(16):plate(22.02,s*(j+.5)*.85,4.199,.066,.714,'yellow',.011,0)
    # Slotted grates have an unbroken backing sheet. The rising belts pass below it.
    for y,d in [(0,1.1),(-3.9,2.70),(3.9,2.70)]:
        plate(22,y,4.191,4,d,'black',.041,0)
        for j in range(28):plate(20+(j+.5)/7,y,4.194,.112,d,'slate',.044,0)
    for s in S:plate(22,s*.514,4.2,4,.061,'yellow',.012,0)
    plate(-4.15,-5.31,4.196,3.19,.72,'blue',.012)
    txt('TEMPORARY  /  02',.319,(-4.15,-5.31,4.20),(0,0,0))

table={'Hull':(hull,80000,2048)}
def rails():
    posts=set()
    def rail(p,q,shield=False):
        a,b=V((*p,4.2)),V((*q,4.2));l=(b-a).length;n=ceil(l/1.85);u=(b-a)/l
        ang=atan2(u.y,u.x)
        for i in range(n+1):
            c=a.lerp(b,i/n)
            key=tuple(round(q,4) for q in c)
            if key in posts:continue
            posts.add(key)
            box((.069,.069,1.086),c+Z*.543,'yellow',0,ang)
            box((.141,.132,.174),c+Z*.087,'iron',0,ang)
        for z,d,k in [(.092,.114,'teal'),(.592,.043,'steel'),(1.076,.082,'yellow')]:
            box((l,.072,d),(a+b)/2+Z*z,k,0,ang)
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
            if l<1.255:box((1.255,.159,.091),c+Z*1.081,'iron',0,ang)
            for j in range(5):
                box((.207,.167,.097),c+u*(j-2)*.262+Z*1.081,'black' if j%2 else 'yellow',.002,ang)
            box((l-.046,.179,.086),c+Z*1.407,'yellow',.01,ang)
    for s in S:
        y=s*15.884
        rail((-.65,y),(.65,y))
        for t in S:
            for a,b,armor in [(.65,5.32,0),(5.32,7.68,1),(7.68,17.82,0),(17.82,20.18,1),(20.18,22.08,0)]:
                rail((a*t,y),(b*t,y),armor)
        rail((23.89,0),(23.89,14.08*s))
        rail((-23.89,s*14.08),(-23.89,3.37 if s>0 else -5.36))
        rail((-23.02,s*.632),(-21.935,s*.632))
        rail((-24,-4.46+s*.9),(-23.056,-4.46+s*.9),True)
    rail((-23.012,-.632),(-23.012,.632))
    rail((-23.89,-3.37),(-23.89,-3.56))
table['Rails']=(rails,45000,2048)

def flank(s):
    # Salvaged quay sections, keyed into steel saddles. The waterline predates the cut.
    face=SIDE if s<0 else (pi/2,0,pi)
    for z,h,k in [(3.183,.23,'iron'),(2.967,.205,'teal')]:
        box((39.6,.382,h),(0,s*15.451,z),k,.018)
    for j in range(12):
        x=(j-5.5)*3.27
        low=1.76 if j in (1,4,7,10) else 1.57 if j not in (0,11) else 1.98
        # Broken arris and pockets in cast concrete.
        outline=[(-1.615,low+.224),(-1.403,low),(.706,low),(.791,low+.089),(.923,low+.061),
                 (1.012,low+.159),(1.232,low),(1.451,low),(1.615,low+.16),(1.615,3.042),(1.505,3.166),(-1.509,3.166),(-1.615,3.024)]
        bite=random.Random(281*j+s)
        for i in range(2,7):
            u,v=outline[i];outline[i]=(u+bite.uniform(-.029,.029),v+bite.uniform(-.05,.061))
        if j%3==0:outline=[(-u,v) for u,v in reversed(outline)]
        P(outline,.421,(x,s*15.425,0),'con','XZ',.029)
        # One continuous salt stain with small changes in depth. Ghost of harbour paint.
        z=2.191
        P([(-1.573,0),(-1.02,-.031),(-.664,-bite.uniform(.045,.169)),(-.203,-.051),(.38,-.073),(.82,-bite.uniform(.042,.175)),(1.599,-.054),(1.599,.046),(-1.573,.046)],.012,(x,s*15.638,z),'olive','XZ',0)
        box((3.135,.015,.026),(x,15.639*s,z+.049),'cream')
        for i in range(3):
            q=x-.77+.84*i
            box((.786,.018,.178),(q,s*15.641,2.913),'teal' if j%4 else 'blue')
        for t in S:
            q=x+t*1.363
            box((.148,.152,3.225-low),(q,s*15.667,(3.225+low)/2),'iron',.012)
            box((.321,.347,.131),(q,s*15.567,low+.05),'oxide',.007)
            for zz in (low+.169,2.79,3.081):pin((q,s*15.753,zz),'Y',.044)
            box((.184,1.224,.21),(q,s*15.135,3.201),'slate')
            bar((q,s*14.671,3.21),(q,15.24*s,low+.108),.133,'iron',.147,0)
            for dz in (2.462,2.739):
                drum((x+t*1.037,s*15.643,dz),.049,.026,'patina',10)
        for side in S:
            x0=x+1.038*side
            P([(-.036,.005),(.035,.005),(.014,-.047),(-.012,-bite.uniform(.09,.31))],.006,(x0,15.645*s,2.448),'oxide','XZ',0)
        if j in (2,6):
            txt('BERTH   6' if j==2 else 'NO   MOORING',.271,(x,s*15.663,2.566),face,'blue')
        if j in (0,4,7,11):
            box((1.72,.038,.322),(x,s*15.658,2.602),'black')
            strip(x,15.681*s,2.602,1.66,.273,8)
        if j in (1,5,10):
            # A loop torn out of the original concrete foot, ends still cast in.
            for i in range(3):
                a=x+.75+.158*i
                rod((a,s*15.5,low+.18),(a+.04,s*15.54,low-.19-i*.07),.022,'oxide',8)
                rod((a+.04,s*15.54,low-.19-i*.07),(a+.153,s*15.573,low-.24-i*.055),.022,'oxide',8)
        if j in (3,9):
            for i in range(6):
                box((.225 if i%2 else .36,.018,.032),(x-.742,s*15.661,1.793+.18*i),'cream')
    for x in (-16.35,-9.81,0,9.81,16.35):
        box((.468,.192,2.016),(x,s*15.705,2.253),'iron',.025)
        box((.308,.189,1.87),(x,s*15.839,2.275),'rubber',.036)
        for z in (1.538,3.02):box((.37,.052,.103),(x,15.917*s,z),'yellow')
        for z in (1.734,2.737):pin((x,15.941*s,z),'Y',.059,'patina')

SPAN=(146*.506-tau*1.30)/4
ROAD=[(j-13.5)*1.064 for j in range(28)]
RETURN=[(j-5)*2.66 for j in range(11)]
def wheel_rows():
    # Several road wheels and return rollers share X. Keep their row explicit.
    for x in ROAD:yield x,.723,True
    for x in RETURN:yield x,2.283,False
def crawler():
    box((35.54,2.054,.254),(0,0,3.196),'iron',.036)
    for x in range(-16,17,4):
        box((.57,2.35,.334),(x,0,3.441),'slate',.034)
        for s in S:box((.78,.221,.085),(x,s*1.115,3.577),'orange')
    for s in S:
        y=s*.953
        for h,z,k in [(.366,1.517,'teal'),(.093,1.292,'iron'),(.057,1.703,'yellow')]:
            box((32.84,.212,h),(0,y,z),k,.012)
        for x,z,low in wheel_rows():
            q=x+(.374 if x<0 else -.374)*(1 if low else -1)
            bar((x,y,z),(q,y,1.504),.133,'oxide' if low else 'slate',.106,.006)
            drum((x,s*.891,z),.126,.243,'iron',12)
            pin((x,s*1.021,z),'Y',.074)
            pin((q,s*1.073,1.52),'Y',.043,'black')
        for x in range(-16,17,2):
            box((1.923,.207,.365),(x,y,2.918),'teal',.017)
            box((1.78,.018,.086),(x,s*1.061,2.947),'cream')
            bar((x-.46,y,1.59),(x+.19,y,2.902),.131,'iron',.147,0)
            if not x%4:
                bar((x+.692,y,1.591),(x+.19,y,2.902),.128,'steel',.132,0)
                box((.41,.236,.28),(x+.193,y,2.766),'orange',.017)
        for t in S:
            x=t*SPAN
            for a in (-.827,.827):
                bar((x,y,1.503),(x+a,y,3.117),.161,'iron',.182,.008)
            drum((x,s*.913,1.503),.283,.263,'teal',18)
            drum((x,s*1.047,1.503),.207,.089,'oxide',16)
            pin((x,s*1.123,1.503),'Y',.106)
            for j in range(8):
                a=tau*j/8
                pin((x+.17*cos(a),s*1.1,1.503+.17*sin(a)),'Y',.024,'steel')
    for x,z,_ in wheel_rows():
        drum((x,0,z),.083,1.878,'slate',10)
    for t in S:drum((t*SPAN,0,1.503),.151,1.939,'slate',16)
def nose():
    g=group();old_nose();move(g,(6,0,0))
    for s in S:
        box((.392,8.61,.437),(23.802,s*11.116,2.967),'teal',.042)
        for j in range(5):
            y=s*(7.59+1.72*j)
            box((.143,1.61,.398),(24.039,y,2.963),'iron',.012)
            strip(24.115,y,2.966,1.542,.286,7,'X')
            box((.603,.179,.912),(23.746,y+.806*s,3.256),'slate',.014)
            for z in (2.975,3.535):pin((24.071,y+.806*s,z),'X',.047)
            bar((23.784,y,2.824),(22.371,y,3.737),.214,'iron',.18,.009)
def wing(s):
    p=V((26.745,s*6.79,0));q=V((24.33,s*16.081,0));d=q-p;ang=atan2(d.y,d.x)
    g=group()
    P([(-.191,.116),(.196,.116),(.158,.416),(.063,1.1),(.189,1.77),(.079,1.945),(-.116,1.797),(-.218,1.097),(-.143,.396)],d.length,(0,0,0),'yellow','YZ',.022)
    for z,y,h,k in [(.18,.048,.19,'steel'),(.431,-.045,.113,'oxide'),(1.793,.048,.18,'iron')]:
        box((d.length+.036,.43,h),(0,y,z),k,.016)
    for j in range(13):
        x=(j-6)*d.length/13
        box((.097,.461,1.67),(x,0,.995),'patina',.011)
        for z in (.324,1.595):pin((x,-s*.243,z),'Y',.047)
        if j<12:
            box((.593,.053,.338),(x+d.length/26,-s*.172,1.352),'black')
            strip(x+d.length/26,-s*.204,1.352,.56,.305,3)
    move(g,(p+q)/2,(0,0,ang))
    for f in (.075,.365,.653,.94):
        toe=p+d*f+Z*1.31;anchor=V((23.885,toe.y-s*.335,2.98))
        rod(toe,anchor,.117,'steel',12);rod(toe.lerp(anchor,.39),anchor,.175,'teal',12)
        for v in (toe,anchor):drum(v,.205,.322,'iron',9);drum(v,.126,.361,'orange',8)
        bar(toe-Z*.79,anchor-Z*.121,.136,'iron',.165,0)
table.update(Crawler=(crawler,25000,2048),Nose=(nose,12000,2048))
for label,s in [('R',-1),('L',1)]:
    table['Flank_'+label]=(lambda s=s:flank(s),12000,2048)
    table['SidePlough_'+label]=(lambda s=s:wing(s),3000,2048)


def path(d):
    d%=146*.506
    if d<2*SPAN:return V((d-SPAN,0,2.803)),0
    d-=2*SPAN
    if d<pi*1.3:a=d/1.3;x=SPAN
    elif d<pi*1.3+2*SPAN:return V((SPAN-(d-pi*1.3),0,.203)),pi
    else:a=(d-2*SPAN)/1.3;x=-SPAN
    return V((x+1.3*sin(a),0,1.503+1.3*cos(a))),a

