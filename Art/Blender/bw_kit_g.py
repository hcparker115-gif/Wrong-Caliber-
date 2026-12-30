"""Twin edge belts. Pivot centre on straight and entry on right hand bend.
Bucket pivot on link axle, local X out from chain and +Z along travel."""
from bw_kit import *
from bw_kit_b import route
def ribbon(turn,s):
    rows=route('EdgeTurn' if turn else 'Edge100')
    return surface([(p+n*s*.22,n,u*(1+s*.44 if turn else 1)) for p,n,u in rows],.394)
def edge(turn):
    rows=route('EdgeTurn' if turn else 'Edge100')
    sweep(rows,-.422,.422,-.123,-.009,'black')
    sweep(rows,-.022,.022,-.09,.019,'iron')
    sweep(rows,-.019,.019,.019,.038,'cream')
    for s in S:
        for mid,d,z1,z2,k in [(.431,.026,-.18,.018,'teal'),(.431,.028,.018,.058,'yellow'),(.431,.028,-.192,-.157,'iron')]:
            sweep(rows,s*mid-d/2,s*mid+d/2,z1,z2,k)
        for p,n,u in ([rows[12]] if turn else [(V((x,0,.44)),V((0,1,0)),0) for x in (-.312,.312)]):
            a=atan2(-n.x,n.y)
            q=p+n*s*(.317 if turn else .353)
            box((.085,.079,.29),q-Z*.276,'slate',.007,a)
            box((.143,.146,.049),q-Z*.4155,'iron',.006,a)
            box((.108,.161,.113),q-Z*.158,'teal',0,a)
            if turn or s==1:continue
            rod(p+n*s*.439-Z*.071,p+n*s*.47-Z*.071,.047,'steel',10)
            rod(p+n*s*.467-Z*.071,p+n*s*.48-Z*.071,.022,'oxide',6)
    if not turn:
        for x in (-.334,0,.334):drum((x,0,.34),.078,.83,'patina',12)
def bucket():
    # Rolled lip and triangular gussets. The trunnions span both side chains.
    drum((0,0,0),.029,.683,'steel',12)
    box((.158,.492,.023),(.099,0,-.061),'teal',.005)
    box((.034,.494,.146),(.029,0,.003),'patina',.006)
    B((.03,.492,.125),(.155,0,-.006),'teal',.004,(0,.217,0))
    box((.031,.533,.028),(.17,0,.055),'yellow',.005)
    for s in S:
        P([(0,-.033),(.021,-.073),(.159,-.073),(.178,.059),(.017,.082),(-.025,.034)],.024,(0,s*.254,0),'yellow','XZ',.004)
        pin((0,.274*s,0),'Y',.026,'black')
def lift():
    for s in S:
        y=s*.384
        plate(0,y,.064,.92,.199,'iron',.064,.008)
        for t in S:
            pin((t*.383,y,.073),'Z',.032)
            bar((t*.372,y,.061),(t*.078,y,.909),.093,'teal',.068,0)
        box((.213,.081,1.58),(0,y,.872),'teal',.019)
        box((.066,.094,1.44),(0,y,.917),'slate')
        for z in (.44,1.56):
            drum((0,s*.303,z),.238,.061,'black',16)
            drum((0,s*.425,z),.138,.079,'yellow',16)
            pin((0,s*.462,z),'Y',.059,'iron')
        for t in S:box((.037,.052,1.12),(t*.225,s*.301,1),'rubber')
        for j in range(5):box((.153,.036,.068),(0,s*.441,.735+.133*j),'yellow' if j%2 else 'iron')
        box((.446,.099,.084),(0,y,1.958),'teal',.009)
        box((.224,.088,.035),(0,y,1.907),'iron')
        for z in (.154,1.844):
            box((.39,.095,.111),(0,y,z),'orange',.01)
            for t in S:bar((t*.147,y,z),(0,y,.44 if z<1 else 1.56),.053,'iron',bev=0)
    for z in (.44,1.56):drum((0,0,z),.119,.812,'slate',16)
    box((.152,.81,.099),(0,0,1.01),'iron',.01)
def chain(d):
    d%=(2.24+tau*.24)
    if d<1.12:return V((.24,0,.44+d)),0
    d-=1.12
    if d<pi*.24:a=d/.24;z=1.56
    elif d<pi*.24+1.12:return V((-.24,0,1.56-(d-pi*.24))),-pi
    else:a=(d-1.12)/.24;z=.44
    return V((.24*cos(a),0,z+.24*sin(a))),-a
table={'Lift':(lift,3000,2048),'Lift_Bucket':(bucket,3000,1024)}
for turn,k in [(False,'100'),(True,'Turn')]:
    name='Edge2_'+k
    table[name]=(lambda t=turn:edge(t),3000,1024)
    for suff,s in [('A',1),('B',-1)]:table[name+'_Surface_'+suff]=(lambda t=turn,s=s:ribbon(t,s),3000,1024)
