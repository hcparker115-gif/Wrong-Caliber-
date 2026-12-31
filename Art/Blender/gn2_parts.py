"""G5 and G3, in Unreal centimetres. Moving connections are runtime only."""
from gn18_parts import *
iv='porcelain';red='rescue'
def dock(x,kind):
    # Mouth is 60 by 40. Stock stops behind the two rub strips.
    for s in sides:
        box(G,(x+18,0,45+23*s),(36,74,6),1)
        box(F,(x+18,33*s,45),(36,6,40))
        box(B,(x+1,33*s,45),(2.2,6,46))
        box(B,(x+1,0,45+23*s),(2.3,64,6))
        for z in [27,63]:nut((x-.4,s*33,z),'X',1.5)
    box(O,(x+33,0,45),(3,60,40))
    box(K,(x+16,0,26),(32,60,2))
    for y in [-24,24]:box(H,(x+15,y,28),(29,3,2))
    if kind==40:
        for y in [-16,0,16]:
            turned([B,B,F,iv],(x+2,y,33),[(0,6),(2,6),(2.2,5.6),(20,5.6),(27,4)],'X',12)
            cyl(P,(x+1.8,y,33),2.5,1,'X')
    else:
        box(F,(x+16,0,33),(24,43,11),2)
        box(kind,(x+14,0,41),(19,39,7),2)
        for y in [-16,16]:nut((x+3.4,y,34),'X',2,B)
def base(cx,w,d,z,k=G):
    box(F,(cx,0,4),(w,d,8),12,bevel=1.5)
    box(k,(cx,0,z/2+1),(w-18,d-25,z-4),14)
    box(S,(cx,0,z-2),(w-8,d-12,5),10,bevel=.8)
    for a in sides:
        for b in sides:
            x=cx+a*(w/2-17);y=b*(d/2-14)
            cyl(F,(x,y,10),14,17,'Z',8);cyl(P,(x,y,20),9,4,'Z',8);nut((x,y,24),'Z',6)
def label(x,y,z,r,s=1):
    box(F,(x,y,z),(r+10,5,r+10),1)
    box('badge16',(x,y+3*s,z),(r,.8,r))
    for a in sides:
        for b in sides:nut((x+a*r*.52,y+3*s,z+b*r*.52),'Y',1.65,B)
def stud(x,y,z,s=1,ax='Z',rad=6):
    v=axes[ax]*s
    for t,r,l,k in [(0,1.3,.85,F),(.6,1,.55,B),(1.2,.74,.8,D)]:
        cyl(k,V((x,y,z))+t*rad*v,rad*r,rad*l,ax,10)
def chalk():
    g='ChalkLight';piece(g,'Foot')
    base(14,196,202,67);dock(-118,iv)
    for s in sides:
        hatch(-2,89*s,40,69,32,s,iv)
        for x in [-60,66]:beam(F,(x,s*93,9),(x,s*85,62),8,11)
    turned([D,G,G,F,B,D],(45,0,67),[(0,74),(8,74),(13,56),(39,46),(49,56),(56,56),(62.7,52)],'Z',28)
    circle(H,(45,0,76),65,'Z',10,3)
    piece(g,'Yoke',True)
    cyl(P,(0,0,5),53,9,'Z',28)
    box(G,(0,0,16),(72,187,17),8,bevel=2)
    for s in sides:
        panel(G,[(-30,10),(47,10),(165,66),(199,132),(196,153),(180,164),(154,159),(123,105),(-22,30)],s*87,19)
        panel(S,[(-16,17),(42,17),(159,74),(189,142),(169,149),(129,101)],s*97,3)
        for x,z in [(7,20),(55,38),(107,64),(153,84)]:nut((x,99*s,z),'Y',3.5,B)
        cyl(F,(177,87*s,143),26,21,'Y',20)
        flange((177,97*s,143),24,'Y',s)
        cyl(P,(177,76*s,143),15,6,'Y',20)
    stud(-11,57,26,1,'Z',5)
    for s in sides:
        beam(F,(-10,98*s,23),(129,98*s,89),3,5)
        beam(P,(38,98*s,14),(159,98*s,72),3,4)
        for x in (-19,22):nut((x,67*s,25),'Z',4,H,True)
    rim(B,(0,0,22),33,28,8,'Z',24)
    cyl(F,(0,0,24),28,3,'Z',24)
    circle(H,(0,0,26),22,'Z',8,2)
    piece(g,'Lamp',True)
    turned([B,D,F,G,G,G,P,G,F,F],null,[(-108,31),(-103,38),(-62,38),(-60,48),(-47,56),(20,61),(24,68),(32,68),(33,67),(57,67),(61,64)],'X',36)
    for x in [-99,-92,-85,-78,-71]:cyl(D,(x,0,0),41,3,'X',24)
    for x,r in [(27,69),(53,68)]:cyl(B,(x,0,0),r,5,'X',36)
    rim(B,(64,0,0),67,57,8,'X',36)
    rim(D,(69,0,0),61,57,3,'X',36)
    circle(H,(68.7,0,0),64,'X',12,1.8)
    for s in sides:
        cyl(F,(0,60*s,0),18,25,'Y',20)
        hatch(-72,s*42,0,54,42,s,F)
        box(iv,(-72,s*44.5,0),(40,2,27))
        box(P,(43,66*s,0),(27,6,14),2)
        for x in [34,52]:nut((x,s*70,0),'Y',2.6)
    # Curved sheet-metal eyebrow, rolled leading lip.
    def arc(t,depth):
        return [(39+(26+45*sin(pi*i/24))*t,(70+depth)*cos(pi*i/24),(70+depth)*sin(pi*i/24)) for i in range(25)]
    loft(F,list(zip(arc(0,0),arc(0,2),arc(1,2),arc(1,0))),roll=True)
    pipe(P,arc(1,1),1.6,6)
    for s in sides:
        box(G,(-26,0,57*s),(30,22,9),3)
        stud(-26,0,63*s,s,'Z',5)
    rim(F,(-109,0,0),30,24,6,'X',26)
    cyl(D,(-111,0,0),24,3,'X',22)
    for z in range(-18,19,6):box(G,(-114,0,z),(6,2*sqrt(24**2-z**2),3),1)
    circle(H,(-112,0,0),27,'X',8,1.5)
    rim(B,(-26,0,78),11,6,7,'Y',16)
    for angle in [35,145,215,325,270]:
        a=radians(angle);v=V((0,cos(a),sin(a)))
        # Hood keeps its own upper fasteners on the rolled seam.
        box(F,(43,67*cos(a),67*sin(a)),(28,8,10),2,rot('X',angle))
        nut(V((53,0,0))+v*72,v,2.9,B)
        nut(V((34,0,0))+v*72,v,2.1,H)
    for s in sides:
        for x in [-52,-92]:
            for z in [-15,15]:nut((x,s*46,z),'Y',1.9,B)
    stud(-72,40,-21,-1,'Z',5)
    piece(g,'Lamp_Lens')
    prof=[(-2,56),(1,56)]
    for j in range(7):
        r=56-j*7
        prof.extend([(2+j*.52,r-1),(5.5+j*.52,r-6.7),(2+j*.52,r-7)])
    turned(['opticBand']+['opticBand','lens16','opticDark']*7,null,prof,'X',40)
def slow():
    g='SlowLane';piece(g,'Foot',True)
    base(12,192,263,65);dock(-118,U)
    for s in sides:
        y=s*54
        hatch(-10,119*s,36,83,28,s,iv)
        turned([F,iv,iv,iv,iv,F],(-18,y,115),[(-79,20),(-75,34),(-63,43),(-48,46),(49,46),(62,43),(73,29)],'X',24)
        for x in [-61,19]:
            cyl(G,(x,y,115),48,12,'X',24)
            for t in sides:
                box(F,(x,y+t*40,87),(13,10,49),2)
                nut((x,y+t*46,95),'Y',4,B)
        cyl(P,(-98,y,115),20,7,'X',16)
        cyl(G,(-103,y,115),15,5,'X',16)
        stud(-18,y,161,1,'Z',6)
        rail(J,[(47,y,115),(82,y,115),(82,0,115)],7)
    turned([F,G,G,F,B,D],(82,0,67),[(0,30),(11,30),(30,22),(64,23),(78,29),(89,29),(94.7,26)],'Z',20)
    rod(F,(71,0,100),(71,102,100),11)
    flange((71,102,100),17,'Y',1,G);cyl(B,(71,115,100),7,10,'Y')
    stud(20,-53,165,1,'Z',6)
    for s in sides:
        y=s*54
        circle(B,(-106,y,115),11,'X',6,1.9)
        rim(P,(-19,y,161),12,8,3,'Z',18)
        for x in [-61,19]:
            box(P,(x,102*s,116),(15,4,15),1)
            nut((x,105*s,116),'Y',3,B)
            box(F,(x,94*s,72),(24,20,9),2)
        hatch(-21,100*s,115,44,22,s,G)
        for z in [111,119]:box(iv,(-20,102.5*s,z),(31,1,3))
        for x in [-69,31]:
            box(S,(x,119*s,37),(12,10,56),2)
            nut((x,125*s,48),'Y',3,B)
    piece(g,'Valve')
    rim(A,null,35,29,7,'Y',32)
    for i in range(5):
        a=tau*i/5
        beam(A,(0,0,0),(32*cos(a),0,32*sin(a)),5,5)
    flange(null,12,'Y');cyl(P,(0,-6,0),8,7,'Y')
    cyl(D,(0,9,32),4,16,'Y');nut((0,18,32),'Y',3,B)
    circle(H,(0,4,0),31.8,'Y',10,1.4)
    piece(g,'Bar',True)
    cyl(G,(0,0,9),27,17,'Z',24)
    turned([F,G,G,F,P,F,G,B],(0,0,23),[(-25,13),(-14,22),(21,22),(30,17),(36,19),(47,19),(52,13),(111,13),(118,10)],'X',20)
    stud(0,0,45);stud(-21,0,24,-1,'X',6)
    for s in sides:
        rail(J,[(104,0,23),(104,99*s,23),(197,99*s,23),(197,0,23)],7.5)
        beam(G,(18,s*12,26),(117,s*85,20),7,10)
        for x in [114,179]:cyl(P,(x,99*s,23),10,8,'X')
        for x in [104,197]:cyl(F,(x,s*77,23),10,7,'Y')
    circle(B,(49,0,23),16,'X',8,1.8)
    for s in sides:
        for x in [125,167]:
            cyl(B,(x,99*s,23),9,3,'X')
        for x in [104,156,197]:
            cyl(P,(x,0,23),9,7,'Y',12)
    cyl(F,(0,0,57),13,11,'Y',20)
    cyl(B,(0,6,57),11,4,'Y',20)
    cyl(iv,(0,8.5,57),9,1.6,'Y',20)
    beam(D,(-2,10,55),(5,10,62),1,1.5)
    nut((0,10,57),'Y',1.6)
    for i in range(9):
        a=i*pi/8
        beam(D,(7*cos(a),10,57+7*sin(a)),(8.5*cos(a),10,57+8.5*sin(a)),1,.8)
    # Inboard lip reaches the hull. Outer lip casts farther down the street.
    for x,a in [(156,-.416),(197,.145)]:
        if x==156:rod(J,(156,-99,23),(156,99,23),6)
        for y in range(-84,85,14):
            d=V((a+.00115*abs(y) if x==156 else a,0,-1)).normalized()
            turned([P,B,F,B],(x,y,20),[(0,4.7),(8,4.7),(11,3.1),(17,3.1),(21,4.2)],d,8)
            cyl(O,V((x,y,20))+21.2*d,2.6,.6,d,8)

def rollcall():
    g='RollCall';piece(g,'Mast',True)
    base(2,174,167,48);dock(-118,D)
    for s in sides:
        hatch(0,72*s,29,64,23,s,iv)
        for b in sides:
            beam(F,(s*70,b*62,44),(s*22,b*22,264),12,14,2)
            box(P,(s*68,b*61,58),(21,20,27),4)
            nut((s*68,b*72,59),'Y',4)
        for a,b,lo,hi in [(62,40,64,148),(40,21,148,245)]:
            for t in sides:
                beam(S,(s*a,t*(a-6),lo),(-s*b,t*(b-4),hi),6,8)
                beam(S,(t*a,s*(a-6),lo),(t*b,-s*(b-4),hi),6,8)
    for z,w in [(145,96),(253,69)]:box(G,(0,0,z),(w,w,12),6)
    turned([F,B,P],(0,0,258),[(0,37),(7,37),(12,31),(16.6,31)],'Z',24)
    box(G,(1,49,151),(106,36,98),6,bevel=2)
    hatch(1,68,152,99,89,1,F)
    box(D,(1,70,165),(94,2,53))
    box(iv,(1,71,129),(91,3,20),1)
    for x in [-22,24]:
        cyl(H,(x,74,166),4,5,'Y')
        cyl(F,(x,74,127),7,4,'Y')
        nut((x,78,127),'Y',4,B)
    for x in range(-10,14,5):box(K,(x,73.5,129),(2,2,9))
    for z in [119,140]:box(P,(60,49,z),(20,20,7),2)
    box(F,(64,49,137),(17,21,47),3)
    cyl(B,(64,49,164),13,9,'Z',16)
    for a in range(4):rod(F,(64+11*cos(a*pi/2),49+11*sin(a*pi/2),166),(64+11*cos(a*pi/2),49+11*sin(a*pi/2),192),1.2,6)
    cyl(F,(64,49,193),12,3,'Z',16)
    stud(-37,0,254,-1,'X',4)
    stud(-52,49,168,-1,'X',4)
    for s in sides:
        for x in [-47,47]:
            nut((x,70,196),'Y',2.1,B)
            nut((x,70,105),'Y',2.1,B)
            for z in [147,155]:nut((x,s*46,z),'Y',2.5)
        for z,l in [(96,52),(195,34)]:
            cyl(P,(0,s*l,z),9,6,'Y',12)
            nut((0,s*(l+4),z),'Y',4,B)
    for x in [-16,17]:
        box(F,(x,0,69),(13,39,43),2)
        for z in [56,66,76,86]:box(P,(x,20,z),(11,5,3))
    rail(F,[(-18,0,50),(-18,0,148),(-18,30,148)],5)
    stud(0,0,196)
    piece(g,'Lamp_Lens')
    turned('lamp',null,[(0,9),(17,9),(21,7),(22,4)],'Z',20)
    piece(g,'Reel')
    cyl(D,(0,4,0),16,7,'Y',24)
    cyl(P,(0,1,0),20,1.5,'Y',28)
    rim(iv,(0,8,0),21,16,2.5,'Y',28)
    for i in range(5):
        a=tau*i/5
        beam(iv,(0,8,0),(18*cos(a),8,18*sin(a)),2.5,7)
    cyl(iv,(0,8,0),9,3,'Y',16);nut((0,11,0),'Y',5,B)
    cyl(P,(14,10,0),2.5,3,'Y',8)
    piece(g,'Horns',True)
    cyl(F,(0,0,6),32,11,'Z',28);cyl(B,(0,0,13),30,4,'Z',28)
    box(G,(0,0,61),(41,43,95),6,bevel=3)
    for s in sides:
        flange((0,s*23,81),18,'Y',s,G)
        for z in [31,48,65]:box(F,(0,s*22,z),(30,4,6))
    for i in range(18):
        a=tau*i/18
        box(P,(31*cos(a),31*sin(a),11),(5,5,9),1,rot('Z',degrees(a)))
    for s in sides:
        for x in [-15,15]:
            for z in [32,98]:nut((x,24*s,z),'Y',2.3,B)
    stud(-17,-19,21,-1,'Y',4)
    def bell(pos,axis,r,L,k):
        p=V(pos);axis=V(axis).normalized()
        turned([D,G,P,F,B,F],p,[(-8,12),(7,17),(18,17),(23,14),(30,14),(33,13),(36,12)],axis,20)
        a=p+axis*34
        turned([k,k,k,k,k,P,k,k,k,k,D,D],a,[(0,12),(L*.32,.41*r),(.66*L,.60*r),(.87*L,.80*r),(L,r),(L+2,r+.4),(L+2,r-2),(.87*L,.80*r-2),(.66*L,.60*r-2),(.32*L,.41*r-2),(2,9),(0,9)],axis,30,True)
        rim(B if k==iv else P,a+axis*L,r+1,r-2,3,axis,32)
        turned([F,k,B],a,[(0,8),(.52*L,8),(.67*L,7),(.7*L,5)],axis,16)
    bell((18,0,85),(1,0,.03),47,93,red)
    bell((-17,0,88),(-1,.27,.13),30,53,iv)
    bell((0,16,26),(.17,1,.095),27,49,iv)
def ringdeck(z):
    base(0,304,259,76);dock(-187,40)
    for s in sides:
        hatch(-50,s*118,43,75,33,s)
        for x in [-119,119]:beam(F,(x,s*119,11),(x,s*115,67),13,16)
    turned([F,B,G,P],(0,0,77),[(0,124),(10,124),(16,117),(z-84,117),(z-77.3,108)],'Z',32)
    circle(H,(0,0,88),121,'Z',16,3)
def lobber(l,r):
    # Deep bore and a flared wear ring.
    turned([F,G,G,G,B,F,G,G,G,B,B,P,D,D,D],null,[(-59,r*.53),(-53,r*.83),(-33,r),(.21*l,r),(.25*l,r*1.12),(.28*l,r*1.12),(.31*l,r*.92),(.74*l,r*.9),(.91*l,r),(l-6,r*1.14),(l,r*1.14),(l,r*.83),(l-9,r*.79),(.4*l,r*.71),(-15,r*.65)],'X',36)
    for x in [-39,14]:cyl(P,(x,0,0),r*1.05,5,'X',28)
    for s in sides:
        cyl(F,(0,s*(r+4),0),r*.58,16,'Y',20)
def sector(k,y,d,lo,hi,a,b,n=40):
    def strip(t):
        u,v=cos(radians(t)),sin(radians(t))
        return [(r*u,y+q,r*v+117) for r,q in [(lo,-d/2),(hi,-d/2),(hi,d/2),(lo,d/2)]]
    loft(k,[strip(a+(b-a)*j/n) for j in range(n+1)],roll=True)
def bookmark():
    g='Bookmark';piece(g,'Foot',True)
    ringdeck(99)
    for s in sides:
        for x in [-108,89]:
            box(F,(x,s*119,43),(18,14,49),2)
            for z in [30,56]:nut((x,s*127,z),'Y',3.1,B)
        for x in [16,29,42,55]:box(D,(x,s*117,40),(6,4,30),1)
    piece(g,'Sector',True)
    cyl(G,(0,0,10),110,19,'Z',32)
    circle(H,(0,0,20),99,'Z',14,3)
    start=len(h.part.vertices)
    for s in sides:
        panel(G,[(-85,17),(86,17),(81,40),(28,129),(14,141),(-15,141),(-66,53)],s*67,22)
        beam(F,(-59,s*81,34),(-9,s*81,122),6,11)
        cyl(F,(0,69*s,117),31,24,'Y',24)
        cyl(B,(0,55*s,117),20,9,'Y',24)
        flange((0,s*83,117),26,'Y',s)
        for x in [-63,45]:
            box(F,(x,s*67,26),(31,32,18),3)
            for y in [52,82]:nut((x,y*s,35),'Z',3.5)
    box(G,(86,0,60),(64,123,84),6,bevel=3)
    for s in sides:
        box(F,(93,85*s,61),(69,58,82),5,bevel=2)
        label(93,s*115,61,52,s)
        for z in [44,75]:box(B,(125,s*116,z),(10,7,18),2)
        for y in [27,50]:nut((120,y*s,57),'X',3,B)
    for z in [40,53,66,79]:box(F,(120,0,z),(6,38,6),2)
    rim(B,(83,0,111),12,7,7,'Y',16)
    for v in h.part.vertices[start:]:
        v.z+=44*max(0,min(1,(v.z-44)/60))
    start=len(h.part.vertices)
    # Eccentric quadrant on right cheek. Pointer stands proud of its indexed face.
    sector(G,91,20,97,150,122,282)
    sector(F,103,5,102,139,124,279)
    sector(iv,106,3,105,137,126,278)
    for a in range(128,279,3):
        sector(D,108,1.2,108 if (a-128)%15==0 else 120,134,a,a+.64,1)
    for r in [103,139]:sector(B,107,6,r-2,r+2,124,280)
    for a in range(130,250,10):
        sector(P,91,19,148,164,a,a+5,3)
    for a in [123,278]:
        x,z=122*cos(radians(a)),117+122*sin(radians(a))
        cyl(F,(x,91,z),20,22,'Y',18);nut((x,105,z),'Y',9,B)
    for a in [130,205]:
        x,z=116*cos(radians(a)),117+116*sin(radians(a))
        beam(F,(x,87,z),(x*.15,80,117+(z-117)*.15),11,19)
    cyl(F,(0,103,117),11,17,'Y',18)
    for v in h.part.vertices[start:]:
        v.z+=44
    piece(g,'Tube',True);lobber(213,38)
    circle(H,(61,0,0),38,'X',12,1.95)
    for x in [66,176]:rim(P,(x,0,0),37.6,32,3,'X',32)
    for s in sides:
        cyl(P,(0,s*45,0),19,10,'Y',24)
        hatch(33,37*s,0,21,18,s,F)
    piece(g,'Pointer')
    panel(B,[(-148,0),(-121,-11),(-119,-6),(-5,-9),(6,-6),(6,6),(-5,9),(-119,6),(-121,11)],0,6)
    cyl(P,(0,0,0),16,9,'Y',20);flange((0,6,0),13)
    beam(P,(-101,3.5,0),(-23,3.5,0),1.3,3)
    nut((-115,4,0),'Y',5,F)
def fling():
    g='Fling';piece(g,'Foot',True)
    cyl(D,(0,0,5),150,10,'Z',32)
    box(G,(0,0,16),(350,233,13),14,bevel=2)
    box(F,(0,0,24),(332,220,6),12);dock(-187,40)
    for s in sides:
        y=s*67
        panel(G,[(-152,26),(-117,44),(-70,168),(-57,179),(-34,179),(2,151),(72,139),(105,116),(140,50),(161,27)],y,27)
        panel(S,[(-138,33),(-107,49),(-60,162),(-45,165),(2,141),(66,133),(106,97),(133,35)],s*82,6)
        beam(F,(-114,s*85,43),(-58,s*85,158),8,11)
        cyl(F,(-48,s*66,158),32,40,'Y',26)
        cyl(P,(-48,s*46,158),20,4,'Y',20)
        flange((-48,89*s,158),29,'Y',s)
        box(F,(51,84*s,78),(102,28,99),4,bevel=2)
        label(51,100*s,79,67,s)
        for x in [-142,-94,122,151]:
            cyl(F,(x,s*94,29),11,11,'Z',8)
            nut((x,s*94,38),'Z',6,B)
        rim(B,(143,s*64,57),14,8,10,'Y',18)
        for z in [45,65,85,105]:
            nut((-77+(z-69)*.39,s*85,z),'Y',3.2)
    for s in sides:
        for z in [55,96]:
            box(B,(94,s*101,z),(9,8,21),1)
            nut((95,s*106,z),'Y',2)
        box(P,(-110,s*82,39),(26,17,19),3)
        nut((-110,s*82,51),'Z',5,H,True)
        for x in [-143,128]:box(G,(x,0,33),(18,115,16),2)
    # Recuperator drum behind open fairlead.
    turned([G,B,D,B,G],(112,0,77),[(-51,27),(-41,27),(-39,22),(39,22),(41,27),(51,27)],'Y',24)
    for y in range(-32,32,8):cyl(F,(112,y,77),23.5,4,'Y',20)
    for y in [-26,26]:beam(F,(112,y,64),(141,y,121),10,11)
    cyl(B,(141,0,121),8,58,'Y')
    for s in sides:
        for a in range(12):
            b=a*pi/6
            box(P,(112+28*cos(b),s*41,77+28*sin(b)),(8,8,8),1,rot('Y',-30*a))
        cyl(P,(141,27*s,121),11,7,'Y',16)
    piece(g,'Spoon',True)
    panel(red,[(-53,-22),(-48,-22),(-23,-24),(222,-16),(258,-21),(269,18),(13,24),(-53,19)],0,33)
    for s in sides:
        panel(red,[(-53,-22),(-24,-25),(197,-19),(240,-20),(240,19),(2,24),(-53,22)],18*s,4)
        beam(P,(-53,21*s,-20),(225,21*s,-16),3,4)
        for x in range(-48,234,24):
            for z in [-12,12]:nut((x,20.6*s,z),'Y',2,H)
        cyl(F,(0,s*29,0),26,28,'Y',20)
        box(F,(228,s*21,0),(18,6,40),2)
        nut((228,s*26,0),'Y',6,B)
        cyl(P,(-91,s*40,0),16,18,'Y',16)
        box(red,(-68,s*37,0),(69,12,36),4)
        box(red,(-43,s*24,0),(20,24,39),3)
    rim(B,(188,0,-27),12,6,8,'Y',16)
    # Raised iron mouth with a chipped porcelain lining, level at the loading stop.
    turned([P,red,red,red,red,red,B,iv,iv,iv,iv],(315,0,0),[(-43,18),(-39,36),(-28,54),(-13,67),(9,75),(26,78),(30,80),(30,75),(14,71),(-7,63),(-23,50),(-34,28)],(sin(radians(19)),0,cos(radians(19))),36)
    for s in sides:
        beam(red,(232,18*s,0),(298,26*s,-32),10,16)
    axis=V((sin(radians(19)),0,cos(radians(19))))
    rim(P,V((315,0,0))+axis*29,81,75,4,axis,36)
    for s in sides:
        flange((-91,s*45,0),11,'Y',s,G)
        for x in [56,182]:
            box(P,(x,0,0),(7,45,38),2)
            nut((x,s*23,0),'Y',3,B)
    piece(g,'Weight')
    turned([P,iv,iv,iv,P],null,[(-30,25),(-28,30),(-25,32),(25,32),(28,30),(30,25)],'Y',24)
    for s in sides:
        cyl(P,(0,s*22,0),33,5,'Y',24)
        cyl(P,(0,s*29,0),9,1,'Y',16)
        circle(H,(0,s*28,0),21,'Y',6,2)
def plumb():
    g='PlumbLine';piece(g,'Frame',True)
    dock(-187,40)
    box(F,(-142,0,9),(77,93,18),6,bevel=2)
    for y in [-38,38]:
        for x in [-172,-112]:nut((x,y,21),'Z',4,B)
    box(G,(-135,0,45),(40,78,60),5,bevel=2)
    rail(G,[(-135,0,45),(-135,-162,45),(0,-162,45)],14)
    for y in [-46,-129]:
        cyl(P,(-135,y,45),18,10,'Y',16)
        box(F,(-135,y,17),(30,16,34),2)
    hatch(-135,40,45,28,37,1,F)
    for s in sides:
        y=159*s
        box(F,(0,y,10),(136,62,20),7,bevel=2)
        box(G,(0,y,27),(119,58,16),5)
        for a in sides:
            for b in sides:nut((a*49,y+b*21,36),'Z',5,B)
        def taper(k,rings):
            loft(k,[[(x,y+u,z) for x,u in rect(w,d,5)] for z,w,d in rings])
        taper(G,[(33,101,52),(42,99,51),(150,74,43),(162,74,43)])
        taper(iv,[(155,74,42),(175,73,42),(355,47,36),(372,47,36)])
        for a in sides:
            beam(S,(a*50,y,44),(a*37,y,156),24,4)
            beam('cream',(a*36,y,170),(a*23,y,351),17,4)
            panel(S,[(-25,49),(25,49),(18,143),(-18,143)],y+a*24,4)
            panel(iv,[(-23,174),(23,174),(12,349),(-12,349)],y+a*20,4)
            for z in [53,136,183,336]:nut((0,y+a*(27 if z<150 else 23),z),'Y',2.5,B)
        box(F,(0,y,158),(82,48,12),4)
        box(iv,(0,y,378),(64,52,50),6,bevel=3)
        for a in sides:flange((33*a,y,378),18,'X',a,P)
        cyl(P,(0,y,406),21,7,'Z',16)
        turned(B,(0,y,409),[(0,9),(5,14),(12,15),(20,12),(24,6)],'Z',20)
    box(G,(0,0,378),(36,310,33),4)
    for z in [362,394]:box(F,(0,0,z),(46,294,6),2)
    for s in sides:
        box(P,(0,126*s,378),(52,12,44),4)
        cyl(F,(0,s*36,378),29,13,'Y',20)
    cyl(G,(0,0,378),32,78,'X',26)
    cyl(B,(42,0,378),29,6,'X',24)
    flange((-42,0,378),27,'X',-1)
    for s in sides:
        y=159*s
        for t in sides:
            nut((t*39,y,158),'X',7,B,True)
            for z in [366,390]:nut((t*20,y+26*s,z),'Y',3,P)
            for x in [-42,42]:nut((x,y+27*t,64),'Y',4,B)
        for z in [37,152,349]:
            box(P,(0,y,z),(104 if z==37 else 79 if z==152 else 54,52 if z==37 else 44,4),4)
    piece(g,'Swing',True)
    flange((52,0,0),36,'X',1,B)
    cyl(P,(64,0,0),17,9,'X',22)
    rod(B,(65,0,-19),(65,0,-218),7,14)
    for z in [-37,-83,-172,-202]:
        cyl(F,(65,0,z),12,7,'Z',14)
        cyl(B,(65,0,z-5),9,5,'Z',14)
    box(G,(65,0,-127),(76,85,76),9,bevel=3)
    for s in sides:
        label(65,43*s,-127,48,s)
        cyl(P,(65,s*29,-127),15,39,'X',12)
        beam(F,(86,s*35,-143),(122,s*35,-111),10,16)
        cyl(F,(122,s*35,-111),19,11,'Y',20)
        flange((122,42*s,-111),15,'Y',s)
    flange((25,0,-127),21,'X',-1,G)
    for s in sides:
        box(F,(42,s*23,-90),(21,17,11),2)
        nut((42,s*23,-83),'Z',4,B)
    turned(B,(65,0,-232),[(33*sin(pi*(j/12-.5)),33*cos(pi*(j/12-.5))) for j in range(1,12)],'Z',28)
    cyl(P,(65,0,-232),34,6,'Z',28)
    for i in range(12):
        v=V((cos(i*pi/6),sin(i*pi/6),0))
        nut(V((65,0,-232))+34*v,v,2,H)
    piece(g,'Tube')
    turned([F,G,G,G,B,F,G,G,P,B,D,D],null,[(-8,15),(-6,17),(4,19),(18,19),(22,21),(26,21),(30,17),(85,16),(94,19),(97,22),(102,22),(102,17),(19,12)],'X',30)
    for s in sides:cyl(F,(0,s*21,0),11,16,'Y',16)
    circle(H,(28,0,0),19,'X',8,1.45)
    for x in [42,86]:rim(P,(x,0,0),17.6,15,3,'X',24)
def make():
    registry.clear()
    for fn in (chalk,slow,rollcall,bookmark,fling,plumb):fn()
    for p in registry.values():
        for v in p.vertices:v.y*=-1
        p.maps=[(k,[(1-u,v) for u,v in xy] if k[0] in ('notice','badge16') else xy) for k,xy in p.maps]
    return registry
