"""Bulk storage and landing deck. Silo gauge local -Y. Fill datum at base of sight glass."""
from bw_kit import *
def silo():
    # Spun shell, buckled belt bands, four angle legs and a gate below the cone.
    L([(0,.986),(.29,.986),(.314,1.22),(1.174,2.042),(1.192,4.88),(1.125,5.007),(.411,5.346),(.281,5.346),(0,5.346)],(0,0,0),'teal','Z',24)
    for z,r,h,k in [(2.042,1.234,.156,'iron'),(4.85,1.232,.142,'yellow'),(5.407,.409,.148,'iron'),(5.521,.383,.095,'orange')]:
        C(r,h,(0,0,z),k,'Z',24)
    for z in (2.265,4.62):C(1.202,.041,(0,0,z),'steel','Z',24)
    for i in range(8):
        a=i*pi/4+pi/8
        box((.071,.098,2.81),(1.177*cos(a),1.177*sin(a),3.446),'slate',0,a)
        box((.103,.161,.185),(1.193*cos(a),1.193*sin(a),2.077),'yellow',0,a)
    for s in S:
        for t in S:
            x=.832*t;y=.832*s
            plate(x,y,.088,.429,.39,'iron',.088,0)
            box((.157,.155,2.013),(x,y,1.071),'slate')
            box((.173,.179,.253),(x,y,.204),'yellow')
            bar((x,y,.872),(.387*t,.387*s,1.485),.121,'iron',bev=0)
            box((.24,.231,.108),(x,y,1.947),'teal')
        # Painted backing with a replaceable blank plate on both flanks.
        box((.117,1.286,.576),(1.152*s,0,3.484),'black',.02)
        box((.055,1.191,.483),(1.231*s,0,3.484),'cream',.009)
        for t in S:pin((1.259*s,.542*t,3.484),'X',.025)
        bar((-.821,s*.831,.276),(.831,s*.831,1.807),.077,'teal',bev=0)
        box((.122,.085,.085),(s*.23,.0,5.557),'steel')
    box((.513,.104,2.652),(0,-1.194,3.455),'iron')
    box((.331,.046,2.452),(0,-1.263,3.46),'shadow')
    for t in S:
        box((.052,.135,2.47),(t*.193,-1.26,3.46),'steel')
        box((.481,.198,.115),(0,-1.221,3.46+t*1.264),'yellow')
    for i in range(13):
        box((.148 if i%3==0 else .073,.019,.026),(.276,-1.252,2.26+i*.2),'cream')
    # Service ladder and a guarded inspection hatch on the blind side.
    for s in S:
        box((.05,.063,3.56),(s*.264,1.257,3.296),'iron')
        for z in (2.065,3.39,4.86):box((.068,.235,.085),(s*.264,1.189,z),'slate')
    for j in range(12):box((.516,.055,.04),(0,1.271,1.589+j*.307),'yellow' if j in (0,11) else 'steel')
    for s in S:
        for t in S:
            for z in (2.07,4.85):pin((.854*s,.881*t,z),'Y',.046)
    box((.281,.236,.331),(.419,-.4,1.183),'orange',.012)
    T(.171,.126,.061,(.426,-.547,1.184),'iron','Y',12)
    for j in range(3):B((.274,.043,.033),(.426,-.547,1.184),'yellow',0,(0,j*pi/3,0))
    drum((.426,-.549,1.184),.059,.146,'steel',10)
    box((.694,.76,.298),(0,0,1.153),'iron',.026)
    box((.785,.81,.077),(0,0,1.016),'yellow')
    for s in S:
        P([(-.3,.968),(2,.569),(2,.787),(-.3,1.287)],.065,(0,s*.304,0),'teal','XZ',.012)
        bar((-.28,s*.305,1.281),(2,s*.305,.785),.062,'yellow',bev=0)
        bar((.893,s*.811,1.271),(1.286,s*.302,.821),.069,'iron',bev=0)
    P([(-.3,.934),(2,.539),(2,.594),(-.3,.989)],.567,(0,0,0),'steel','XZ',0)
    drum((.336,0,1.185),.094,.915,'orange',12)
    pin((.336,-.482,1.185),'Y',.071)
def fill():
    box((.276,.036,.01),(0,0,.005),'lamp')
    box((.047,.013,.01),(-.086,-.019,.005),'cream')
def pad():
    # Notch on starboard gives the stair full headroom. Datum at centre of 640 x 860 envelope.
    for i in range(6):
        for j in range(8):
            if j==0 and i>=2:continue
            x=(i-2.5)*6.4/6;y=(j-3.5)*1.075
            plate(x,y,.073,6.4/6,1.075,'deck' if (i+j)%5 else 'slate',.073,.008)
            for s in S:
                for t in S:drum((x+s*.463,y+t*.465,.074),.018,.005,'steel',6,'Z')
    for y,x,l in [(-3.10,1.0667,4.224),(-4.161,-2.133,2.056),(4.155,0,6.36)]:
        box((l,.163,.011),(x,y,.074),'black')
        for i in range(round(l/.271)):
            box((.106,.161,.008),(x+l*((i+.5)/round(l/.271)-.5),y,.078),'yellow',0,.31)
    for x,y,d in [(-3.081,0,8.4),(3.081,.5375,7.276),(-1.195,-3.69,1.017)]:
        box((.175,d,.013),(x,y,.074),'black')
        for i in range(round(d/.278)):
            box((.165,.136,.009),(x,y+d*((i+.5)/round(d/.278)-.5),.078),'yellow',0,-.34)
    for s in S:
        for t in S:
            box((.683,.077,.006),(s*2.241,t*2.102,.076),'cream')
            box((.077,.677,.006),(s*2.547,t*1.801,.076),'cream')
            for y in ((-2.686,-1.212,1.212,2.686,3.676) if t==1 else ()): 
                plate(2.864*s,y,.081,.147,.385,'rubber',.012,.003)
                plate(2.864*s,y,.087,.093,.29,'lamp',.009,.002)
                for u in S:box((.131,.018,.008),(2.864*s,y+u*.099,.085),'steel')
            if t==1:
                bar((-3.047,s*3.722,-.129),(-1.056,s*3.104,-.133),.119,'iron',.134,0)
        box((2.037,.157,.216),(-2.181,s*3.104,-.107),'iron',.012)
        box((2.029,.171,.081),(-2.183,s*3.104,-.211),'teal')
        box((.221,.083,.007),(0,s*1.52,.079),'yellow')
    box((.155,7.144,.181),(-2.941,0,-.089),'teal',.012)
    T(1.485,1.373,.004,(0,0,.075),'cream','Z',64)
    for s in S:box((.205,1.631,.005),(.507*s,0,.076),'cream')
    box((.865,.196,.005),(0,0,.076),'cream')
    box((.166,8.536,.169),(-3.105,0,-.082),'teal',.012)
    box((.043,3.519,.211),(-3.177,0,-.077),'iron',.008)
    txt('01   /   KEEP CLEAR',.231,(-3.2,0,-.064),BACK)
table={'Silo':(silo,3000,2048),'Silo_Fill':(fill,3000,1024),'Pad':(pad,12000,2048)}
