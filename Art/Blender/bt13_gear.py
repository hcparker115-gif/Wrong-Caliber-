from fk_common import *
def ladder(k):
    # All sections share a foot datum. In the nested pose all three top stops coincide.
    i=['Top','Mid','Low'].index(k);x=-11*i;y=42-5*i
    for s in S:
        b=s*y
        block('yellow',(x,b,257),(7,6,126),.65)
        block('iron',(x-3.5,b,257),(1.8,3.6,116))
        for z in (201,312):
            block('peacock',(x,b,z),(9,8,12),.55)
            bolt((x-4.5,b,z),'X',2)
        if i==0:
            for z in (216,301):
                block('iron',(9,b,z),(17,7,9))
                C('silver',(12,b,z),3.2,10,'Y',8)
        if i==2:block('rubber',(x,b,197),(8,7,6))
    for z in (210,236,262,288) if i else (210,236,262,288,314):
        C('silver',(x,0,z),2.4,y*2,'Y',8)
        block('rubber',(x,0,z+2),(3.3,44,1))
        for s in S:block('yellow',(x,s*(y-6),z),(5.4,6,5.4))


def Lamp():
    # Centre of the ball is the yaw and elevation pivot. Housing rotates as one rigid unit.
    L('iron',O,[(0,-29),(9,-29),(18,-24),(23,-13),(24,16),(23,22),(0,22)],'X',24)
    C('peacock',(2,0,0),24.35,29,'X',24)
    for x in (-14,13):
        ring('yellow',(x,0,0),25.5,23,3,'X',24)
    for x,r in [(-26,17),(-30,12),(-33,9)]:C('iron',(x,0,0),r,4,'X',16)
    ring('iron',(23,0,0),26.4,21,8,'X',32)
    ring('brass',(27,0,0),24,20,2,'X',32)
    for j in range(8):
        a=tau*j/8
        bolt((27.2,24.7*cos(a),24.7*sin(a)),'X',1.35)
        R('steel',(-13,24*cos(a),24*sin(a)),(19,24*cos(a),24*sin(a)),1.2,6)
    for t in S:
        C('iron',(0,24*t,0),8.5,8,'Y',16)
        C('yellow',(0,29*t,0),6,4,'Y',12)
        bolt((0,31*t,0),'Y',3.2)
    for y in (-12,0,12):R('iron',(30,y,-math.sqrt(23**2-y*y)),(30,y,math.sqrt(23**2-y*y)),.83,6)
    for z in (-10,10):R('iron',(30.4,-21,z),(30.4,21,z),.8,6)
    hose('steel',[(-12,0,24),(-9,0,30),(8,0,30),(11,0,24)],1.7,8)
    L('iron',(0,0,-20),[(0,-13),(6,-13),(10,-10),(11,-4),(8,1),(0,2)],'Z',16)
def Lamp_Lens():
    L('bulb',O,[(0,22.3),(21,22.3),(21,26),(14,27.5),(0,28.4)],'X',24)

def Mast():
    # Tapered angle truss, red obstruction bands, cable conduit, cross trees and wire stays.
    block('iron',(0,0,8),(176,144,16),2)
    block('peacock',(0,0,17),(161,130,11),1.3)
    def corner(j,z):
        a,b=[(1,1),(-1,1),(-1,-1),(1,-1)][j%4]
        return (a*(65-z*.085),b*(52-z*.064),z)
    for j in range(4):
        a,b,_=corner(j,0)
        block('iron',(a,b,24),(22,21,10),1)
        bolt((a+8,b,29),'Z',2)
        for i in range(7):
            z0,z1=20+80*i,100+80*i
            k=['teal','cream','cream','red','cream','red','cream'][i]
            u,v=corner(j,z0),corner(j,z1)
            beam(k,u,v,9 if i<4 else 7)
            beam('steel',u,corner(j+1,z0),5)
            beam('iron' if i%2 else 'peacock',u,corner(j+1,z1),5)
            if i<4:beam('iron',v,corner(j+1,z0),4)
            block('iron',u,(12,12,9))
        for z in (32,256,498):
            c=corner(j,z);block('yellow',c,(11,11,8))
        x,y=142*a/65,122*b/52
        block('iron',(x,y,4),(14,15,8),.8)
        R('steel',(x,y,6),corner(j,314),1.45,8)
        R('iron',(x,y,6),V((x,y,6)).lerp(V(corner(j,314)),.14),3.5,8)
    hose('black',[(14,0,19),(11,0,324),(2,0,520),(0,0,588)],5,8)
    for z in (151,275,471):
        beam('iron',corner(0,z),corner(3,z),7)
        beam('iron',corner(1,z),corner(2,z),7)
    # Eight-sided lookout and a shield salvaged from the same yard as the hull tubs.
    C('iron', (0,0,326),108,13,n=12)
    C('yellow',(0,0,331),109,5,n=12)
    C('deck',(0,0,334),105,4,n=12)
    for z,r,ri,h,k in [(344,106,100,18,'peacock'),(382,105,102,4,'steel'),(427,107,100,7,'yellow')]:
        ring(k,(0,0,z),r,ri,h,n=12)
    for j in range(12):
        a=tau*j/12;x,y=103*cos(a),103*sin(a)
        C('yellow',(x,y,380),2.8,94,n=8)
        if j in (0,1,4,5,6,10,11):
            p=(a+pi/12)
            block('teal',(100*cos(p),100*sin(p),366),(4,51,55),.65,(0,0,math.degrees(p)))
            block('cream',(102.3*cos(p),102.3*sin(p),385),(1,40,5),0,(0,0,math.degrees(p)))
    for t in S:
        beam('red',(0,0,482),(0,t*171,482),9,12)
        beam('cream',(0,t*23,439),(0,t*145,482),5)
        R('steel',(0,t*150,485),(0,t*19,557),1.55,6)
        C('iron',(0,t*158,489),9,13)
        C('cream',(0,t*158,534),3,90,n=10)
        C('red',(0,t*158,574),3.3,16,n=10)
        C('silver',(0,t*158,607),1.1,64,n=8)
        for j in range(4):
            block('iron',(0,t*158,524+13*j),(67-10*j,3,3))
    # The aft staff and halyard sit outside the bowl's swept volume.
    beam('iron',(-18,0,483),(-144,0,483),8)
    beam('peacock',(-33,0,435),(-129,0,483),6)
    C('cream',(-135,0,531),3.5,108)
    C('brass',(-135,0,586),6,8)
    R('black',(-140,0,581),(-140,0,484),1.2,6)
    for z,r,h,k in [(578,34,14,'iron'),(588,28,7,'yellow'),(595,24,8,'steel')]:C(k,(0,0,z),r,h,n=20)
def Dish():
    C('iron',(0,0,605.25),28,11.5,n=22)
    C('peacock',(0,0,617),21,14,n=20)
    for s in S:
        beam('yellow',(0,s*12,616),(0,s*26,702),9,12)
        beam('iron',(0,s*16,627),(-17,s*26,678),7)
        C('iron',(0,s*26,698),14,12,'Y',16)
        C('steel',(0,s*34,698),7,6,'Y',12)
    i=batch()
    # Backing ribs follow the actual parabolic profile. Vertex 12 ahead of trunnion.
    def depth(r):return 12+.0036*r*r
    L('cream',O,[(r,depth(r)) for r in range(0,101,10)]+[(r,depth(r)-3.2) for r in range(100,-1,-10)],'X',36)
    ring('iron',(46.5,0,0),102,98,6,'X',36)
    ring('yellow',(49.6,0,0),101,96,1.5,'X',36)
    C('iron',(3,0,0),24,18,'X',18)
    for j in range(12):
        a=tau*j/12
        def pt(r):return (depth(r)-4,r*cos(a),r*sin(a))
        for r in (20,46,72):beam('peacock',pt(r),pt(r+26),3,4)
        if j%4==0:R('iron',(48,97*cos(a),97*sin(a)),(87,0,0),1.7)
    C('red',(86,0,0),9,20,'X',16)
    C('silver',(75,0,0),11,4,'X',16)
    C('iron',(98,0,0),5,6,'X',12)
    turn(i,(0,0,698),(0,-18,0))

def Flag():
    # Sewn from odd lots, patched on both faces. The missing bites are in the silhouette.
    def p(i,j,off=0):
        t=i/16;u=j/8
        cut=(0,1,0,2,0,0,1,0,0)[j] if i==16 else 0
        return (-146*t+cut*3,off+(3+11*t)*sin(t*8-u*1.7)*t*1.5,-76*u-12*t+5*t*sin(10*t+u*3))
    cols=['claret','sailcloth','sea','oilskin','denim']
    for j in range(8):
        for i in range(16):
            k=cols[[[2,2,1,0,0],[1,1,1,0,3],[2,4,3,1,3],[2,2,3,0,0]][j//2][min(i//3,4)]]
            if i==0:k='sailcloth'
            if i in (6,7) and j in (4,5,6):k='claret'
            for s in S:
                v=[p(i,j,s*.26),p(i+1,j,s*.26),p(i+1,j+1,s*.26),p(i,j+1,s*.26)]
                mesh(k,v,[(0,1,2,3) if s<0 else (3,2,1,0)])
    for j in (0,7):
        for s in S:
            for i in range(16):
                a,b=p(i,j+(j>0),s*.31),p(i+1,j+(j>0),s*.31)
                q=V((0,0,1.7 if j else -1.7))
                mesh('sailcloth',[a,b,V(b)+q,V(a)+q],[(0,1,2,3) if (s<0)^(j>0) else (3,2,1,0)])
    for z in (-5,-70):
        ring('brass',(-3,0,z),4,2,3,'Y',10)
        R('sailcloth',(-3,0,z),(6,0,z),1.5,6)

