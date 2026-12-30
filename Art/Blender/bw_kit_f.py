"""Three-way bow. Origin follows Hull. Narrow centre ribbon threads the two old outlet rollers."""
from bw_kit import *
from bw2_points import points
def rows():return path_rows([V(p)*.01 for p in points])
def intake_m():
    path=rows()
    sweep(path,-.16,.16,-.116,-.009,'black')
    for s in S:
        def edge(y,d,z,t,k):sweep(path,y*s-d/2,y*s+d/2,z,t,k)
        edge(.178,.036,-.173,.094,'teal')
        edge(.18,.039,.093,.123,'yellow')
        edge(.183,.032,-.177,-.154,'iron')
        for p,n,d in path[1:-2]:
            box((.067,.024,.24),p+V((0,s*.199,-.037)),'slate',.005)
            pin(p+V((0,s*.205,-.051)),'Y',.017)
        for x,z in ((7.82,5.30),(8.23,4.91),(8.62,4.45)):
            plate(x,s*.475,4.234,.21,.231,'iron',.046)
            box((.096,.091,z-4.295),(x,s*.375,(z+4.173)/2),'slate',.009)
            bar((x,s*.375,z-.217),(x,s*.186,z-.09),.084,'teal',bev=.004)
            pin((x,s*.555,4.241))
        box((.73,.041,.132),(7.145,s*.178,5.453),'orange',.007)
        for j in range(4):
            y=s*(.25+j*.063)
            box((.036,.041,.28),(17.966,y,1.81),'yellow',.004)
        # Lintel bracing and hopper cheeks.
        for i in range(1,10):
            p,_,_=path[i]
            bar(p+V((0,.189*s,-.113)),p+V((0,.584*s,-.38)),.092,'slate')
        P([(17.96,1.84),(17.95,1.65),(17.31,1.81),(17.31,2.04)],.07,(0,s*.225,0),'oxide')
        rod((18.01,s*1.78,1.6),(16.64,s*1.35,3.7),.081,'steel',12)
        rod((18.01,s*1.78,1.6),(17.31,s*1.56,2.672),.128,'yellow',12)
    for p,n,d in path[1::2]:
        drum(p-Z*.148,.081,.362,'iron',12)
        for s in S:drum(p-Z*.148+n*s*.196,.046,.033,'steel',10)
    plate(7.14,0,5.398,.72,.321,'steel',.037)
def nose():
    # Cast armour arch. The shutters, number and lamps of 01 stay visible between stays.
    for s in S:
        for y in (2.2,6.66):
            y*=s
            g=group()
            P([(17.72,2.08),(18.025,1.773),(18.432,2.46),(18.432,3.29),(18.247,3.51),(17.78,3.51)],.268,(0,y,0),'iron','XZ',.036)
            P([(18.08,2.239),(18.444,2.602),(18.444,3.208),(18.253,3.489),(18.08,3.484)],.291,(0,y,0),'yellow','XZ',.015)
            for z in (2.721,3.104):pin((18.458,y,z),'X',.064,'black')
            if abs(y)<3:
                for o in bpy.context.scene.objects:
                    if o.as_pointer() not in g:o.location.z-=.37
                bar((18.174,y,2.931),(18.174,s*3.19,3.486),.188,'iron',.173,.011)
            drum((18,y,1.6),.343,.303,'slate',20)
            drum((18,y,1.6),.228,.314,'orange',16)
            bar((17.86,y,1.6),(17.84,y,2.69),.251,'iron',.261,.018)
        for z,h,k in [(3.579,.398,'teal'),(3.81,.102,'steel'),(3.371,.085,'iron')]:
            box((.406,3.94,h),(18.023,s*4.956,z),k,.019)
        box((.106,3.441,.271),(18.274,s*4.94,3.584),'black',.012)
        strip(18.332,s*4.94,3.584,3.38,.218,15,'X')
        for t in S:
            y=s*4.94+t*1.66
            bar((18.019,y,3.441),(17.865,y+t*.392,2.152),.14,'slate',.139,.016)
            box((.215,.27,.361),(18.241,y,3.597),'iron',.02)
            box((.061,.175,.197),(18.367,y,3.601),'lamp',.014)
            for i in S:box((.078,.19,.02),(18.378,y,3.601+i*.056),'steel')
        for z,h,k in [(1.096,.34,'teal'),(1.278,.066,'steel')]:
            box((.39,6.361,h),(17.745,s*3.394,z),k,.014)
        for j in range(6):
            y=(.62+j*1.066)*s
            box((.242,.168,.411),(17.904,y,1.088),'iron',.012)
            pin((18.041,y,1.11),'X',.045)
        for y in (2.2,6.66):bar((17.716,y*s,1.099),(17.899,y*s,1.549),.173,'steel')
        box((.16,.14,.655),(18.115,s*.53,2.267),'teal',.022)
    box((.219,1.246,.172),(18.111,0,2.653),'iron',.022)
    for i in (-1,0,1):box((.074,.238,.114),(18.245,i*.334,2.651),'lamp',.017)

def plough(s):
    p=V((20.745,s*6.79,0));q=V((18.28,s*10.06,0));d=q-p;a=atan2(d.y,d.x)
    n=V((-abs(sin(a)),s*cos(a),0));u=d.normalized()
    g=group()
    P([(-.191,.116),(.196,.116),(.158,.416),(.063,1.1),(.189,1.77),(.079,1.945),(-.116,1.797),(-.218,1.097),(-.143,.396)],d.length,(0,0,0),'yellow','YZ',.022)
    for z,y,h,k in [(.18,.048,.19,'steel'),(.431,-.045,.113,'oxide'),(1.793,.048,.18,'iron')]:
        box((d.length+.036,.43,h),(0,y,z),k,.016)
    for j in range(8):
        x=(j-3.5)*d.length/8
        box((.09,.461,1.665),(x,0,.997),'patina',.015)
        for t in S:
            for z in (.309,1.61):pin((x,.237*t,z),'Y',.039)
        if j<7:
            box((.376,.051,.354),(x+d.length/16,-s*.173,1.383),'black',.006)
            strip(x+d.length/16,-s*.204,1.383,.35,.318,2)
    move(g,(p+q)/2,(0,0,a))
    for f in (.18,.72):
        toe=p+d*f+Z*1.31
        anchor=V((17.782,toe.y-s*.28,3.53))
        rod(toe,anchor,.117,'steel',16);rod(toe.lerp(anchor,.39),anchor,.175,'teal',16)
        for v in (toe,anchor):drum(v,.205,.322,'iron',16);drum(v,.126,.361,'orange',12)
        bar(toe-Z*.79,anchor-Z*.121,.136,'iron',.165,.009)
table={'Intake_M':(intake_m,12000,2048),'Intake_M_Surface':(lambda:surface(rows(),.32),3000,2048),'Nose':(nose,12000,2048)}
for suffix,s in [('R',-1),('L',1)]:table['SidePlough_'+suffix]=(lambda s=s:plough(s),3000,2048)
