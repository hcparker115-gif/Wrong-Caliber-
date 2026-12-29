"""Blender scenery, cm. Ground-centred. Baths front faces Blender +Y / Unreal -Y.
Run world_maps.py outside Blender first, then blender -b -noaudio -P cityworld.py -- <names> --final
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from world_kit import *
from random import uniform as U, choice as pick, random as chance, randint
def debris(x,y,z,rx,ry,count,scale=1,materials=('ash','spall','brick','con','dark')):
    # Clusters of fractured convex chunks, larger and deeper towards the centre.
    groups={k:([],[]) for k in materials}
    for _ in range(count):
        a=U(0,tau);d0=chance()**.67
        xx=x+rx*d0*cos(a);yy=y+ry*d0*sin(a)
        r=(1.3-.67*d0)*U(6,39)*scale;l=r*U(.43,1.13);h=r*U(.39,1.12)
        b=U(0,tau);n=randint(4,7);v,f=groups[pick(materials)];idx=len(v)
        for j in range(n):
            q=tau*(j+U(-.24,.24))/n
            X=r*cos(q);Y=l*sin(q);sx=X*cos(b)-Y*sin(b);sy=X*sin(b)+Y*cos(b)
            v.extend([(xx+sx,yy+sy,z),(xx+sx*.69+r*.17,yy+sy*.84,z+h*U(.58,1.15))])
        f.append(tuple(idx+2*j for j in reversed(range(n))))
        f.append(tuple(idx+2*j+1 for j in range(n)))
        for j in range(n):
            i=idx+j*2;k=idx+2*((j+1)%n);f.append((i,k,k+1,i+1))
    for k,(v,f) in groups.items():
        if f:mesh(k,v,f)
def pane(x,y,z,wid,h,state):
    if state<.24:B('glass',(x,y,z),(wid,3,h),0)
    elif state<.7:
        # A few wedges cling to the glazing channel.
        for t in S:
            if chance()<.39:continue
            p=wid*.5;q=h*.5
            P('glass',[(-p,-q*t),(p,-q*t),(p,(-q+U(.12,.76)*h)*t),(U(.08,.88)*p,(-q+U(.016,.23)*h)*t),
                       (U(-.91,-.04)*p,(-q+U(.08,.54)*h)*t),(-p,(-q+U(.02,.24)*h)*t)],2,(x,y,z),'XZ',0)
def window(x,y,z,wid,h,cols,rows,m='iron'):
    for i in range(cols+1):
        xx=x-wid/2+i*wid/cols
        B(m,(xx,y,z),(6 if i in (0,cols) else 4,10,h+6),0)
    for j in range(rows+1):B(m,(x,y,z-h/2+j*h/rows),(wid+4,11,5),0)
    for i in range(cols):
        for j in range(rows):
            pane(x+wid*((i+.5)/cols-.5),y,z+h*((j+.5)/rows-.5),wid/cols-2,h/rows-2,chance())
def snapped(k,at,wid,h,depth):
    # Local wall, rough descending fracture edge.
    profile=pick([[.1,.2,.76,.92],[.65,.16,.19,.96],[.96,.85,.24,.1],[.86,.55,.15,.29],[.08,.29,.13,.91]])
    pts=[(-wid/2,0),(wid/2,0)]
    for i in range(16):
        j=min(2,i//5);u=(i-j*5)/5
        pts.append((wid*(.5-i/15),h*max(.045,min(.99,profile[j]*(1-u)+profile[j+1]*u+U(-.12,.12)))))
    P(k,pts,depth,at,'XZ',.55)
def truss(x):
    for s in S:
        beam('rust',(x,0,1083),(x,s*795,872),19,15)
        beam('iron',(x,0,960),(x,s*795,842),16,12)
        for j in range(8):
            y1=j*98;y2=y1+98
            def top(y):return 1083-y*.265
            def bottom(y):return 960-y*.149
            beam('iron',(x,s*y1,top(y1) if j%2 else bottom(y1)),(x,s*y2,bottom(y2) if j%2 else top(y2)),8,8)
    B('iron',(x,0,1022),(17,17,126),.7)


@model(156,8,(9.8,1.4,4.01),4.4)
def Baths():
    B('ash',(0,0,12),(3600,1800,24),2)
    # Drained basin. The collapsed spectator side exposes the tiled tank in section.
    B('con',(0,-658,116),(3530,442,192),2)
    for s in S:
        B('con',(s*1480,154,116),(566,1186,192),2)
        B('tile',(1194*s,151,115),(14,1168,182),0)
        B('cream',(1200*s,151,213),(40,1174,13),1)
        B('blue',(1185*s,151,176),(5,1166,17),0)
    for j in range(6):
        B('tile',(-1000+400*j,-431,117),(399,16,186),0)
        B('tile',(-1000+400*j,148,25),(399,1151,3),0)
        B('cream',(-1000+400*j,-438,213),(399,51,13),1)
    for y in (-270,-40,190,420,650):
        B('blue',(0,y,27),(2180,17,1),0)
        for s in S:B('blue',(s*1090,y,27.2),(17,87,1),0)
    B('blue',(0,-420,176),(2388,6,17),0)
    for x in (-975,-830,-211,663,835):
        for t in S:
            y=-408
            curve('silver',[(x+t*32,-480,211),(x+t*32,-480,278),(x+t*32,-426,296),(x+t*32,-386,272),(x+t*32,-386,57)],4,n=8)
        for j in range(6):C('silver',(x,-386,81+j*31),3,64,'X',8)
    # Cast diving tower, long board and ladder with safety rails
    P('cream',[(1250,212),(1450,212),(1390,265),(1320,506),(990,506),(990,474),(1180,438),(1262,329)],151,(0,140,0),'XZ',4)
    B('yellow',(1022,140,514),(653,103,18),3)
    B('cream',(1022,140,524),(651,101,4),1)
    for t in S:B('blue',(998,140+t*52,514),(485,3,7),.5)
    for x in (-1280,-560,361,1230):
        curve('rubber',[(x,-2,1080),(x-19,214,838),(x+19,446,769),(x+51,777,852)],3,6)
        C('iron',(x-15,205,789),3,100,n=8)
        C('iron',(x-15,205,727),33,24,n=16,end=13)
        C('cream',(x-15,205,714),27,4,n=16)
    for x,y,z,a in [(-1040,385,984,-25),(-952,355,961,-31),(890,327,970,-21),(116,326,957,-31)]:
        B('rust',(x,y,min(z,1088-347*abs(sin(rd(a))))),(71,694,7),1,(a,0,4))
    for x,y in [(-670,181),(-173,-56),(414,465),(705,-312)]:
        P('ash',[(-180,4),(-70,-33),(-20,-28),(37,-89),(148,-56),(99,10),(129,68),(0,108),(-50,55)],2,(x,y,27.5),'XY',0)
        debris(x,y,28,134,81,34,.55)
    for j in range(3):
        x=-1020+255*j
        B('cream',(x,-594,265),(160,57,11),1)
        for s in S: B('iron',(x+s*61,-594,239),(9,46,54),1)
    B('cream',(704,140,514),(20,105,19),2)
    for t in S:
        y=140+66*t
        curve('iron',[(965,y,505),(965,y,583),(1010,y,604),(1330,y,604),(1380,y,568),(1495,y,214)],5)
        beam('silver',(1320,y,506),(1430,y,212),8,8)
        for x in (1060,1200,1320):C('iron',(x,y,553),4,105,n=10)
    for j in range(10):C('silver',(1423-j*10.4,140,232+28*j),4,140,'Y',10)
    # Masonry end walls and broken clerestory. The +Y long elevation has fallen away.
    for t in S:
        i=batch()
        for j in range(4):
            x=-585+390*j
            B('spall',(x,0,246),(390,49,448),2)
            B('teal',(x,0,282),(388,52,121),.5)
            window(x,0,650,338,341,4,3)
        for x in (-780,-390,0,390,780):
            B('con',(x,0,442),(55,69,840),2)
        B('con',(0,0,859),(1610,59,62),2)
        P('spall',[(-790,880),(790,880),(0,1092)],36,O,'XZ',1)
        group(i,(t*1760,0,0),90*t)
    for j in range(9):
        x=-1560+j*390
        B('spall',(x,-851,226),(389,52,412),2)
        B('teal',(x,-851,310),(388,56,156),1)
        window(x,-851,641,343,412,4,4)
    for j in range(10):
        x=-1755+j*390
        B('con',(x,-848,446),(58,69,852),2)
        B('spall',(x,776,439 if j in (0,1,8,9) else 95),(57,62,852 if j in (0,1,8,9) else 168),2)
        if j not in (0,1,8,9):
            for t in S:
                curve('rust',[(x+13*t,775,165),(x+13*t,776,221),(x+U(-50,50),U(736,789),U(226,292))],2.2,6)
        if j in (0,1,2,4,7,8,9):truss(x)
    for s in S:
        B('iron',(0,787*s,863),(3560,41,49),1)
        for i in range(4):
            y=173*i+88
            B('rust',(0,s*y,1082-.265*y),(3520,12,14),.6)
        for j in range(9):
            if (s==1 and j in (2,3,4,5,6)) or (s==-1 and j in (3,5)):continue
            x=-1560+j*390
            B('ash',(x,s*393,983),(389,811,9),1,(-14.83*s,0,0))
            for q in range(7):B('iron',(x-174+q*56,s*393,989),(6,812,5),0,(-14.83*s,0,0))
    B('iron',(0,0,1092),(3580,40,16),2)
    # Entrance canopy and enamel letters, all surviving at the exposed front.
    B('con',(0,763,871),(3594,69,79),2)
    B('teal',(0,845,816),(3572,110,22),1)
    for j in range(18):B('silver',(-1700+j*200,845,829),(6,109,6),0)
    B('iron',(182,810,937),(2220,35,192),4)
    tag('baths',(182,830,937),2200,179,90,7)
    for x in (-1350,-850,-350,150,650,1150,1540):
        beam('rust',(x,780,906),(x,884,819),8,8)
    for x in (-1560,1560):
        B('brick',(x,776,303),(342,42,166),1)
        window(x,778,590,330,406,4,3)
    for j in range(6):
        x=-970+j*380
        if j in (0,4):snapped('spall',(x,739,24),338,151,42)
        debris(x,732,24,272,115,84,1.35)
    for x,y,z in ((-855,310,27),(-388,-288,27),(81,330,27),(989,475,27),(1517,-228,212),(-1433,351,212)):
        debris(x,y,z,174,170,61,1.18)
    for x,y,z in ((-761,532,44),(217,479,43),(-619,142,51)):
        B('rust',(x,y,z),(489,22,18),1,(0,3,U(-50,50)))
    for x in (-1300,1340):
        for s in S:
            B('iron',(x+s*111,738,304),(7,7,99),.4)
            beam('iron',(x+s*111,738,351),(x+s*111,877,137),7,7,.4)
            B('iron',(x+s*111,877,90),(7,7,98),.4)
        B('spall',(x,703,253),(216,124,78),2)
        for j in range(4):B('ash',(x,708+j*48,193-j*46),(267,47,43),1)



def facade(kind,wid,h,lvl,damaged):
    # Wall runs along local X, exterior is local -Y.
    k=('brick','plaster','ash')[kind]
    if damaged:
        if chance()<.62:
            snapped(pick([k,'spall']),O,wid,U(.36,.95)*h,28)
            for j in range(4):
                x=U(-.41,.41)*wid
                beam('rust',(x,0,5),(x+U(-16,16),U(-8,8),U(50,h*.78)),2.5,3)
        else:
            B('spall',(0,0,21),(wid,39,42),1)
            beam('rust',(-wid*.47,0,9),(wid*.27,0,h*.63),7,9)
        return
    foot=(77,53,60)[kind] if lvl else 36
    lintel=(53,42,65)[kind]
    gap=h-foot-lintel
    B(k,(0,0,foot/2),(wid,31,foot),.9)
    B(k,(0,0,h-lintel/2),(wid,31,lintel),.9)
    B('con',(0,-12,foot),(wid+5,28,10),1)
    if kind==0:
        for t in S:
            B('brick',(t*wid*.42,0,foot+gap*.5),(.16*wid,32,gap),.6)
            window(t*wid*.175,0,foot+gap*.5,.29*wid,gap,2,2)
        B('brick',(0,0,foot+gap*.5),(.06*wid,34,gap),.6)
        B('buff',(0,-14,h-17),(wid,14,17),.8)
    else:
        window(0,0,foot+gap*.5,wid-7,gap,4 if kind==1 else 3,3 if kind==1 else 2,'iron')
        if kind==2:
            B('teal',(0,-16,h-31),(wid-3,6,41),1)
            for x in (-.32*wid,0,.32*wid):B('silver',(x,-19,h/2),(5,10,h-2),0)
        else:B('red',(0,-16,h-19),(wid-3,5,18),0)
def slab(x,y,z,dx,dy,side):
    # Retain a full support edge. The other side is a torn, irregular cantilever.
    if side is None:
        B(pick(['con','ash','spall']),(x,y,z-15),(dx-.5,dy-.5,30),1)
        return
    i=batch()
    u,v=(dx,dy) if side in (0,180) else (dy,dx)
    pts=[(-u/2,v/2),(u/2,v/2)]
    for j in range(14):
        pts.append((u*(.5-j/13),v*(-.25+.22*sin(j*.39)+U(-.12,.12))))
    P('spall',pts,32,(0,0,-16),'XY',1)
    for j in range(6):
        a=U(-.4,.4)*u
        R('rust',(a,.15*v,-17),(a+U(-22,22),-.48*v,U(-70,-11)),2.4,6)
    group(i,(x,y,z),side)
def block(kind,wid,depth,height,plan):
    random.seed(164+kind)
    ny=len(plan);nx=len(plan[0]);levels=max(map(max,plan))
    dx=(wid-156)/nx;dy=(depth-156)/ny
    # Reserve roof space for parapets or the broken north-light ridge.
    story=(height-(143 if kind==1 else 67))/levels
    def Lvl(i,j):return plan[j][i] if 0<=i<nx and 0<=j<ny else 0
    def xy(i,j):return (i-nx/2)*dx,(j-ny/2)*dy
    B('ash',(0,0,12),(wid,depth,24),1)
    for i in range(nx+1):
        for j in range(ny+1):
            x,y=xy(i,j)
            n=max(Lvl(i+s,j+t) for s in (-1,0) for t in (-1,0))
            if not n:continue
            B('spall' if chance()<.5 else 'con',(x,y,n*story/2),(42,45,n*story),1.7)
            for z in range(n):
                B('ash',(x,y,z*story+32),(51,52,63),1)
            if n<levels:
                h=U(55,story*.58)
                B('spall',(x,y,n*story+h*.5),(40,42,h),1)
                for t in S:
                    R('rust',(x+t*13,y,n*story+h),(x+t*20,y+U(-19,19),n*story+h+U(31,89)),2.1,6)
    for i in range(nx):
        for j in range(ny):
            x,y=xy(i+.5,j+.5)
            num=Lvl(i,j)
            for l in range(num):
                z=l*story
                sides=[(0,-1,0,dx),(1,0,90,dy),(0,1,180,dx),(-1,0,-90,dy)]
                outside=[a for di,dj,a,span in sides if Lvl(i+di,j+dj)<=l and 0<=i+di<nx and 0<=j+dj<ny]
                broken=bool(outside) and chance()<.78
                slab(x,y,z+story,dx,dy,pick(outside) if broken else None)
                for di,dj,a,span in sides:
                    adjacent=Lvl(i+di,j+dj)
                    if adjacent>l and (di<0 or dj<0):continue
                    u=x+di*dx/2;v=y+dj*dy/2
                    idx=batch()
                    if adjacent<=l:
                        failure=a in outside or chance()<(.27 if kind!=2 else .18)
                        facade(kind,span-39,story-30,l,failure)
                        if not failure or chance()<.52:
                            B('ash',(0,0,story-29),(span,48,49),1.5)
                        if l==num-1 and not broken and kind!=1:
                            B('spall',(0,0,story+26),(span,31,52),1)
                            B('con',(0,0,story+59.5),(span+1,39,15),1)
                    else:
                        B('ash',(0,0,story-41),(span,34,37),1)
                        if chance()<.32:
                            snapped(pick(['brick','plaster','soot']),O,span-32,story-41,21)
                    group(idx,(u,v,z),a)
                if (not l or l==num-1 or outside) and chance()<.83:
                    debris(x,y,z if l else 24,dx*.41,dy*.44,34,.96)
                if l and outside and chance()<.6:
                    B('spall',(x,y,z+64),(dx*.82,dy*.51,23),2,(0,U(-18,18),U(-21,21)))
            if num and kind==1 and num==levels:
                for t in S:
                    P('ash',[(-dx*.5,0),(dx*.5,0),(dx*.27,126)],14,(x,y+t*(dy*.5-10),num*story),'XZ',.5)
                beam('iron',(x-dx*.5,y,num*story+4),(x+dx*.27,y,num*story+128),dy-5,13)
                B('rust',(x+dx*.27,y,num*story+133),(17,dy,20),1)
                for j1 in range(7):
                    yy=y+dy*(j1-3)/7
                    beam('iron',(x+dx*.27,yy,num*story+126),(x+dx*.5,yy,num*story+3),8,8)
            if not num:debris(x,y,24,dx*.47,dy*.48,74,1.38)
    # Broken rooftop utilities, fallen screens, edge spill and a fire escape.
    for i in range(nx):
        for j in range(ny):
            n=Lvl(i,j)
            if n==0 or n==levels:continue
            x,y=xy(i+.5,j+.5);z=story*n
            debris(x,y,z,dx*.32,dy*.34,44,1.19)
            if (i+j)%2:
                B('spall',(x,y,z+45),(dx*.72,dy*.36,24),1,(8,14,17))
                for q in range(4):
                    beam('rust',(x-dx*.25,y+q*11,z+15),(x+dx*.4,y+q*11,z+U(18,77)),4,4)
            else:
                B('soot',(x,y,z+14),(114,92,29),2)
                B('iron',(x,y,z+39),(97,68,35),2)
                for q in range(6):B('silver',(x-40+q*16,y,z+59),(8,65,7),.6)
    for s in S:
        for i in range(nx):
            j=0 if s==-1 else ny-1
            x,y=xy(i+.5,0 if s==-1 else ny)
            n=Lvl(i,j)
            if not n:continue
            for l in range(n):
                z=story*l
                if kind==0 and i in (0,nx-1):
                    B('iron',(x,y+s*44,z+19),(dx*.92,61,11),1)
                    for q in range(8):B('rust',(x+(q-3.5)*dx*.119,y+s*70,z+62),(4,4,89),0)
                    for a in (63,106):B('iron',(x,y+s*70,z+a),(dx*.9,5,5),0)
                    if l<n-1:
                        for a in (-25,25):C('rust',(x+a,y+s*51,z+story*.5),3,story,n=8)
                        for q in range(11):C('iron',(x,y+s*51,z+15+q*story/11),2.5,55,'X',8)
                if kind==2:
                    B('spall',(x,y+s*42,z+story-43),(dx-8,61,13),1,(s*6,0,0))
                    for q in (-1,1):
                        beam('iron',(x+q*dx*.38,y,z+story-78),(x+q*dx*.38,y+s*68,z+story-37),5,5)
                if kind==1 and l==0:
                    B('teal',(x,y+s*41,z+story-57),(dx-7,69,11),1,(s*-9,0,0))
                    for q in (-1,1):
                        beam('rust',(x+q*dx*.39,y,z+story-12),(x+q*dx*.39,y+s*70,z+story-59),5,5)
    for s in S:
        for i in range(nx):
            x,y=xy(i+.5,0 if s==-1 else ny)
            debris(x,y,24,dx*.42,39,26,.87)
        for j in range(ny):
            x,y=xy(0 if s==-1 else nx,j+.5)
            debris(x,y,24,39,dy*.43,26,.85)
    # Downpipes, clips and slack service lines on the surviving corners.
    for ii,jj in ((0,0),(nx,0),(0,ny),(nx,ny)):
        x,y=xy(ii,jj);sign=1 if ii else -1
        n=Lvl(ii-1 if ii else 0,jj-1 if jj else 0)
        if n:
            z=n*story-17
            C('rust',(x+sign*35,y,z/2+15),8,z-30,n=12)
            for j in range(n*2):
                C('iron',(x+sign*35,y,72+j*story*.5),10,10,n=12)
                B('iron',(x+sign*27,y,72+j*story*.5),(23,9,7),0)
            curve('dark',[(x,y,z),(x-sign*dx*.28,y,z-94),(x-sign*dx*.66,y,z-118),(x-sign*dx,y,z-25)],2.6,6)
@model(-33,16,(-2.8,-4.8,6.2),5.3)
def Ruin_A():block(0,2400,1400,1500,[[4,4,2,0,1,2],[4,4,3,2,2,3],[3,4,4,3,3,3]])
@model(-36,18,(2.1,-4.85,4.1),4.4)
def Ruin_B():block(1,1800,1600,900,[[1,1,0,2],[2,1,1,2],[2,2,2,2],[2,2,1,1]])
@model(-30,15,(-1.7,-4.8,9.5),6.5)
def Ruin_C():block(2,3000,1400,2000,[[1,2,3,5,5,2,0],[2,3,4,5,5,4,2],[2,2,4,4,5,5,4]])


@model(-35,14,(11.36,-1.8,9.3),4.2)
def Overpass():
    random.seed(89)
    for x in (-892,631):
        B('ash',(x,0,31),(363,671,62),6)
        B('spall',(x,0,76),(281,547,81),6)
        P('con',[(-208,116),(208,116),(154,250),(154,693),(391,800),(391,843),(-391,843),(-391,800),(-154,693),(-154,250)],187,(x,0,0),'YZ',5)
        for t in S:
            for y in (-133,133):
                B('spall',(x+t*94,y,429),(22,36,566),2)
            B('ash',(x+t*94,0,434),(8,187,535),1)
            for j in range(6):B('con',(x+t*99,-76+j*30,434),(8,10,539),.7)
            B('yellow',(x,164*t,191),(198,46,36),1)
        for y in (-305,-103,103,305):
            B('iron',(x,y,867),(146,98,52),3)
            for z in (849,881,895):B('rust',(x,y,z),(168,113,10),2)
        debris(x,0,0,302,366,106,1.15,('ash','con','spall'))
    edge=[(1320,-450),(1342,-391),(1311,-364),(1375,-288),(1360,-240),(1432,-191),(1399,-172),(1448,-101),(1412,-36),(1500,29),(1392,58),(1444,114),(1372,142),(1366,211),(1282,245),(1304,311),(1220,344),(1271,381),(1200,450)]
    outline=[(-1500,-450)]+edge+[(-1500,450)]
    P('spall',outline,65,(0,0,932.5),'XY',0)
    P('tar',[(x-4 if x>0 else x,y*.99) for x,y in outline],15,(0,0,972.5),'XY',0)
    for y in (-372,-172,172,372):
        B('ash',(-145,y,920),(2710,64,40),1.5)
    for (x,y),(u,v) in zip(edge,edge[1:]):
        for z in (918,947):
            a=(x+u)/2;b=(y+v)/2
            if a>1415:continue
            hose('rust',[(a-41,b,z),(a+13,b,z),(min(1492,a+U(41,119)),b+U(-23,23),z-U(7,99))],2.1,6)
    for t in S:
        B('cream',(-150,348*t,980.4),(2700,9,.8),0)
        for j in range(9):
            B('yellow',(-1350+j*300,10*t,980.4),(161,8,.8),0)
        for j in range(14):
            x=-1404+j*192
            B('con' if j%4 else 'spall',(x,411*t,1004),(190,73,49),2,t=(1,.71))
            B('iron',(x,413*t,1067),(12,12,95),1)
            B('silver',(x,413*t,1037),(25,26,10),1)
            for z in (1061,1108):
                B('rust',(x,414*t,z),(192,13,12),.7)
            if j%3==0:B('yellow',(x,t*422,1103),(28,6,17),1)
        for z in (1061,1108):
            k=(z-1061)*1.35
            curve('rust',[(1187,414*t,z),(1265+k,t*419,z-10),(1355+k,t*435,z-85),(1338+k,t*407,z-272)],5.3)
        for x in (-865,620):
            for l in (-150,150):
                B('rust',(x+l,445*t,931),(23,8,57),1)
                for q in (912,949):bolt((x+l,t*449,q),'Y',2.2,'iron')
        for j in range(7):
            x=-1370+j*393
            B('ash',(x,t*449,934),(4,2,60),0)
        for j in range(3):
            x=-1310+j*951
            C('rust',(x,434*t,950),8,100,n=12)
            curve('rust',[(x,434*t,907),(x,434*t,877),(x-30,410*t,846),(x-74,404*t,843)],8)
    # Chipped precast beam ends and exposed conduit beside the fracture.
    for j in range(5):
        y=-342+j*161
        beam('rust',(1090,y,910),(1264,y,902),12,13)
        hose('iron',[(1210,y,911),(1290,y,876),(1320,y+27,814),(1264,y+19,787)],3.2)
    for t in S:
        for q in range(4):
            x=1165+q*25
            B('spall',(x,391*t,985+q*2),(23,38,10+q*4),2,(0,4*q,7*q))
        B('yellow',(1170,t*413,1043),(26,21,77),2,(0,-12,0))
        for z in (1030,1063):B('iron',(1170-(z-1043)*.21,t*413,z),(28,22,12),.5,(0,-12,0))
    for x,y in ((-1390,-271),(1027,153),(811,-335),(1144,-193),(1086,269)):
        debris(x,y,981,91,77,53,.64,('ash','con','spall'))


@model(-51,39,(5.20,-.77,1.38),1.58)
def Bus_Wreck():
    random.seed(533)
    # Build upright then rotate the entire coach onto its right side about X.
    start=batch()
    B('iron',(0,0,67),(1066,194,31),4)
    B('dark',(0,0,93),(1066,223,21),3)
    for t in S:
        B('iron',(0,t*73,45),(983,22,31),2)
        if t==1:
            for j in range(12):B('rust',(-473+j*86,0,51),(8,221,10),.7)
        for x in (-348,334):
            i=batch()
            L('rubber',(x,t*108,53),[(22,-18),(41,-18),(48,-13),(50,-7),(50,8),(47,15),(42,18),(22,18),(22,-18)],'Y',36)
            C('iron',(x,t*108,53),25,32,'Y',28)
            ring('silver',(x,t*124,53),24,20,4,'Y',28)
            C('rust',(x,t*125,53),12,9,'Y',16)
            for j in range(8):bolt((x+15*cos(j*pi/4),t*127,53+15*sin(j*pi/4)),'Y',2.1)
            for j in range(30):
                a=j*tau/30
                B('rubber',(x+50*cos(a),t*108,53+50*sin(a)),(1.8,28,5),0,(0,-12*j,7))
        # Skirt with two actual arch openings per side.
        for left,right in ((-529,-405),(-291,277),(391,529)):
            B('teal',((left+right)/2,t*119,74),(right-left,12,67),1.7)
        B('teal',(0,t*119,131),(1062,13,51),2)
        B('cream',(0,t*120,155),(1064,14,21),1)
        B('red',(0,t*127,146),(1063,1.4,6),.3)
        for x in (-348,334):
            hose('iron',[(x+56*cos(j*pi/14),t*123,53+56*sin(j*pi/14)) for j in range(15)],4)
        B('cream',(0,t*117,291),(1060,19,33),3,n=2)
        for j in range(10):
            x=-477+j*106
            if t==1 and j in (4,9):
                for s in S:
                    B('iron',(x+s*25,127,179),(49,6,182),1)
                    B('glass',(x+s*25,131,210),(38,3,94),1)
                    B('teal',(x+s*25,131,121),(38,3,51),.6)
                    B('silver',(x+s*25,133,167),(39,2,6),.4)
                continue
            window(x,t*118,220,98,106,1,1)
            B('cream',(x-51,t*118,220),(9,14,111),.8)
            B('silver',(x,t*121,247),(99,7,4),0)
            if min(abs(x+348),abs(x-334))>99:
                B('iron',(x,t*126,78),(90,2,38),1)
                B('teal',(x,t*127,78),(87,2,35),1)
                B('silver',(x,t*128,90),(17,2,3),.3)
            if j in (1,3,8) and t==1:
                P('glass',[(-43,-21),(41,-23),(42,4),(15,19),(-16,12)],3,(x,t*128,210),'XZ',0)
        for x in (-533,533):
            B('cream',(x,t*114,210),(17,16,185),3,n=2)
        for j in range(7):
            x=-422+j*114
            B('seat',(x,t*72,144),(61,74,16),5,n=2)
            B('seat',(x-29,t*72,170),(13,74,75),4,(0,-8,0),2)
            C('iron',(x,t*72,125),5,43)
            if j%2==0:C('yellow',(x,t*31,193),2.4,188)
        C('yellow',(0,t*44,261),2.5,1010,'X')
    for x in (-348,334):
        C('iron',(x,0,53),16,215,'Y',16)
        C('rust',(x,0,53),26,48,'Y',18)
    C('rust',(-20,0,46),8,644,'X',12)
    for x in (-348,334):
        for t in S:
            for k in range(3):
                curve('iron',[(x-79+k*8,t*66,54),(x,t*66,23-3*k),(x+79-k*8,t*66,54)],3.2,6,5)
            C('rust',(x,t*65,22),12,17,'Y',12)
            C('silver',(x,t*76,22),7,6,'Y',8)
    for x in (-39,86,189):
        C('iron',(x,-44,36),15,88,'X',18,b=1.8)
        for t in S:ring('rust',(x+t*31,-44,36),16.5,14,7,'X',16)
    curve('rust',[(-462,42,36),(-282,46,33),(-87,41,30),(104,39,29),(308,38,36),(404,35,31),(459,18,6)],5.2,8)
    for j in range(5):C('silver',(17+j*8,41,29),6.3,3,'X',12)
    B('iron',(-194,0,36),(142,96,40),3)
    for j in range(7):B('rust',(-250+j*18,0,15),(5,93,5),.6)
    B('cream',(0,0,301),(1069,238,17),6,n=2)
    for j in range(15):B('silver',(-495+j*70,0,310),(4,216,3),.6)
    for t in S:
        B('teal',(0,t*101,310),(1041,12,2.5),.6)
        for j in range(7):
            B('rust',(-480+j*133,t*109,311),(39,4,4),.5)
    for x in (-89,377):
        B('iron',(x,0,313),(113,91,8),3)
        B('teal',(x,0,320),(107,85,9),2,(0,3,0))
        for t in S:B('silver',(x+52,t*26,321),(14,9,7),.55)
    for x in (-305,150):
        B('ash',(x,0,321),(162,155,25),5,n=2)
        for q in (-35,35):
            C('iron',(x+q,0,334),31,4,n=24)
            for j in range(8):B('silver',(x+q,-25+j*7,337),(47,2,2),0)
    for s in S:
        B('teal',(s*532,0,100),(16,234,114),4)
        B('iron',(s*539,0,52),(22,254,23),4)
        B('cream',(s*535,0,281),(18,233,44),4)
        k=batch()
        window(0,0,208,216,104,2,1)
        group(k,(536*s,0,0),s*90)
        tag('route',(545*s,0,281),201,37,0 if s==1 else 180,2)
        for t in S:
            B('iron',(541*s,t*90,95),(7,42,30),3)
            for y in (81,99):C('cream' if s==1 else 'red',(546*s,t*y,95),7.9,5,'X',16,b=.6)
        for j in range(6):B('iron',(541*s,0,79+j*8),(3,101,4),.7)
    for t in S:
        curve('iron',[(543,t*85,162),(547,t*68,193),(546,t*40,212)],1.8,6)
        beam('rubber',(546,t*79,206),(546,t*11,221),3,3)
    turn(start,(0,153,129.5),(90,0,0))
    for x in (-431,-145,327,440):
        debris(x,-133,0,83,129,71,.70,('ash','glass','rust','dark'))


@model(-39,13,(2.13,-1.60,18.4),4.85)
def Water_Tower():
    random.seed(17)
    # Riveted municipal tank and spun conical roof. Crown cap is the 24 m datum.
    L('cream',O,[(0,1510),(63,1510),(173,1548),(279,1635),(331,1732),(336,1800),(336,2203),(0,2203)],n=64)
    L('teal',O,[(0,2199),(358,2199),(362,2211),(48,2346),(0,2346)],n=64)
    for z in (1760,1812,1945,2076,2197):
        r=340 if z>1770 else 335
        ring('rust',(0,0,z),r,r-11,10,n=64)
    for z in (1848,2168):ring('red',(0,0,z),337.5,334,43,n=64)
    C('iron',(0,0,2352),46,51,n=28)
    C('rust',(0,0,2387),70,26,n=32,end=14)
    for j in range(24):
        a=tau*j/24
        def pt(r,z):return (r*cos(a),r*sin(a),z)
        beam('iron',pt(358,2212),pt(40,2347),5,5)
        beam('rust',pt(337,1807),pt(337,2200),4,4)
        for z in (1820,1938,2084,2188):R('silver',pt(338,z),pt(342,z),2.6,6)
        beam('iron',pt(306,1603),pt(410,1734),10,10)
        if j:C('iron',pt(407,1791),4,114,n=8)
    ring('iron',(0,0,1735),416,326,18,n=64)
    for z in (1782,1844):
        hose('rust',[(407*cos(tau*j/64),407*sin(tau*j/64),z) for j in range(1,64)],4,8)
    for s in S:
        curve('iron',[(407,s*40,1736),(407,s*40,1842),(424,s*32,1867),(424,s*28,1780)],4,8)
        for j in range(4):
            z=244+j*390
            beam('rust',(424,0,z),(357-.082*z,0,z-102),7,7)
    for j in range(8):
        a=j*pi/4
        C('iron',(375*cos(a),375*sin(a),97),19,29,n=8)
        for t in S:
            x=375*cos(a)+28*t*sin(a);y=375*sin(a)-28*t*cos(a)
            bolt((x,y,87),'Z',6,'silver')
    # Service riser and return bend
    C('rust',(-289,0,833),10,1666,n=14)
    for j in range(8):
        z=77+j*200
        C('iron',(-289,0,z),14,13,n=10)
        beam('iron',(-289,0,z),(-375+.082*z,0,z),7,7)
    curve('rust',[(-289,0,15),(-289,-37,50),(-297,-149,54),(-322,-248,30),(-326,-252,10)],9,10)
    for j in range(8):
        a=j*pi/4
        def pt(r,z,ang=a):return (r*cos(ang),r*sin(ang),z)
        B('cream',pt(375,39),(119,120,78),5,(0,0,j*45),t=(.73,.73))
        B('rust',pt(375,80),(87,86,12),1,(0,0,j*45))
        beam('iron',pt(375,84),pt(246,1652),29,29,1)
        for n in range(4):
            z=98+n*390;u=373-n*32
            beam('rust',pt(u,z),pt(u,z,a+pi/4),14,17)
            for s in (0,1):
                beam('iron',pt(u,z,a+pi/4*s),pt(u-32,z+390,a+pi/4*(1-s)),7,8)
            C('rust',pt(u,z),26,27,n=8)
        beam('iron',pt(253,1562),pt(318,1730),18,19)
    C('iron',(0,0,803),43,1606,n=28)
    for z in range(80,1500,210):C('rust',(0,0,z),51,15,n=20)
    curve('rust',[(0,0,253),(0,96,175),(0,305,173),(0,423,127),(0,439,12)],16,12)
    # Shutoff casting, flanges and handwheel on the low cross-feed.
    for y in (154,231):
        C('iron',(0,y,174),26,9,'Y',20)
        for j in range(8):bolt((21*cos(j*pi/4),y+5,174+21*sin(j*pi/4)),'Y',3)
    C('rust',(0,192,174),28,38,'Y',20)
    C('iron',(35,192,174),8,55,'X',14)
    ring('red',(64,192,174),33,29,5,'X',28)
    for j in range(6):R('red',(64,192,174),(64,192+31*cos(j*pi/3),174+31*sin(j*pi/3)),2,8)
    # Caged ladder on the service side, plus a pipe riser and stay brackets.
    for y in (-28,28):C('iron',(424,y,950),4,1840,n=10)
    for i in range(58):C('silver',(424,0,52+i*31),3,58,'Y',8)
    for i in range(12):
        z=238+i*127
        hose('rust',[(425+71*sin(j*pi/12),-41*cos(j*pi/12),z) for j in range(13)],3,6)
        if i%2==0:beam('iron',(375-.082*z,0,z),(424,0,z),9,9)
    for y in (-31,0,31):C('rust',(496 if not y else 471,y,936),2.6,1396,n=8)
    for s in S:
        B('iron',(0,341*s,2011),(215,18,188),3)
        tag('tank',(0,352*s,2011),206,177,s*90,5)
        for x in (-92,92):
            for z in (1938,2084):bolt((x,s*355,z),'Y',5)

if __name__=='__main__':run()
