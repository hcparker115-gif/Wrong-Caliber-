from fk_common import *
def Base():
    # Retain the original transaction window, controls, wipers, door and lower pressed panels.
    import city
    city.house()
    for o in list(bpy.context.scene.objects):
        k=o.get('swatch')
        if not k:continue
        z=round(o.location.z*100,2)
        if z>224 or z in (123.4,218.6):continue
        o.location*=100;o.scale*=100
        d.put(o,k)
    for s in S:
        for t in S:
            x,y=s*184,t*144
            block('iron',(x,y,150),(22,22,300),1.4)
            block('peacock',(x,y,154),(24,24,266),.8)
            for z in (14,222,287):
                block('iron',(x,y,z),(29,29,20),.84)
                for h in (-5,5):
                    bolt((x+s*14.55,y,z+h),'X',2.8)
                    bolt((x,y+t*14.55,z+h),'Y',2.8)
        for j in range(2):
            i=batch()
            a,b=(184,132) if j==0 else (144,172)
            block('cream',(a,0,155),(7,2*b,134))
            block('iron',(a+4,0,227),(13,2*b,11),.7)
            block('teal',(a,0,263),(12,2*b,64),.55)
            block('steel',(a+5,0,294),(13,2*b,9),.7)
            for u in range(-1,2):
                block('iron',(a+7,u*b*.61,263),(4,b*.53,37),.55)
                for z in range(249,279,7):block('slate',(a+10,u*b*.61,z),(5,b*.48,3),0,(0,20,0))
            group(i,O,90*j+(180 if s<0 else 0))
    for s in S:
        block('slate',(0,s*132,297),(364,52,6))
        block('slate',(s*150,0,297),(64,211,6))
        block('iron',(s*117,0,290),(6,211,20))
        block('iron',(0,s*105,290),(238,6,20))
        block('iron',(0,s*77,3.2),(355,15,6))
        for x in (-140,140):block('silver',(x,s*77,1),(22,23,2),.5)


def guard(a,b,count):
    p,q=V((*a,0)),V((*b,0))
    for z,k,w,h in [(326,'peacock',8,12),(367,'steel',4,4),(426,'yellow',8,8)]:
        mid=(p+q)/2
        block(k,(mid.x,mid.y,z),(abs(p.x-q.x)+w-(w+.08 if p.x!=q.x else 0),abs(p.y-q.y)+w,h),.6)
    for j in range(count):
        x,y,_=p.lerp(q,j/count)
        block('yellow',(x,y,374),(6,6,105),.5)
        block('iron',(x,y,334),(8,8,22))
        bolt((x+3.65,y,337),'X',1.65)

def washing():
    # Washing in the lee of the overhang.
    for x in (-82,150):
        beam('iron',(x,-107,546),(x,-155,575),4)
        R('steel',(x,-123,576),(x,-155,576),2)
    def z(x):return 561+15*((x-34)/116)**2
    hose('rubber',[(x,-155,z(x)) for x in range(-82,151,8)],.82,6)
    for j,(x,w,h,col) in enumerate([(-58,28,39,'claret'),(-25,13,26,'sailcloth'),(-6,13,26,'sailcloth'),(40,50,56,'denim'),(101,48,42,'oilskin')]):
        for t in S:block('wood',(x+t*w*.35,-155,z(x+t*w*.35)),(2,3,9),.23,(0,t*9,0))
        for m in range(6):
            u=x-w/2+w*m/6;v=u+w/6
            def pt(a,f):
                return (a+f*(5+j),-155+3*sin((a-x)*.49)-6*f,z(a)-h*f+f*2*sin(a))
            for t in range(3):
                k='sailcloth' if j==4 and t==1 else col
                f=t/3;g=f+1/3
                quad=[pt(u,f),pt(v,f),pt(v,g),pt(u,g)]
                mesh(k,quad,[(0,1,2,3)])
                mesh(k,[(x,y-.35,z) for x,y,z in quad],[(3,2,1,0)])
        if j in (1,2):block(col,(x+12,-161,z(x)-23),(15,2,8),.6,(0,-12,0))
        if j==3:
            for t in S:block(col,(x+t*30,-157,z(x)-12),(16,4,19),.7,(0,t*20,0))

def Tower():
    outline=[(-290,-250),(290,-250),(290,250),(-290,250),(-290,-56),(-202,-56),(-202,-156),(-290,-156)]
    P('iron',outline,13,(0,0,311),'XY',.75)
    P('deck',outline,3,(0,0,318.5),'XY',.32)
    for x in (-180,-90,0,90,180,268):
        block('teal',(x,0,303),(11,494,6),.45)
        block('steel',(x,0,320.04),(1.4,490,.08))
    for s in S:
        block('slate',(0,s*190,302.5),(562,13,5),.4)
        for x in range(-250,280,45):
            bolt((x,s*190,300.34),'Z',2.65)
            block('cream',(x,s*220,320.07),(31,3,.12))
        block('yellow',(0,s*248,313),(577,4,6))
        block('peacock',(0,s*247,305),(576,5,9))
        for x in range(-240,280,80):
            bolt((x,s*249.55,305),'Y',1.95)
    for y,l in [(0,496)]:
        block('yellow',(288,y,313),(4,l,6))
        block('peacock',(287,y,305),(5,l,9))
        tag('bands',(289.61,y,307),141,12)
    for y,l in [(97,306),(-203,94)]:
        block('yellow',(-288,y,313),(4,l,6))
        block('peacock',(-287,y,305),(5,l,9))
    for a,b,count in [((-206,-160),(-286,-160),1),((-286,-160),(-286,-246),1),
                       ((-286,-246),(286,-246),6),((286,-246),(286,246),5),
                       ((286,246),(-286,246),6),((-286,246),(-286,-52),3),
                       ((-286,-52),(-206,-52),1)]:guard(a,b,count)
    block('yellow',(-206,-52,374),(6,6,105),.45)
    block('yellow',(-196,-106,320.11),(11,100,.2))
    # A duplicate owner's notice on the inside of the bow rail is readable from the walk.
    block('iron',(284.8,-147.6,405),(4.8,187,28),.36)
    tag('view',(282.2,-147.6,405),183,24,180)
    for y in (-237,-58):
        for z in (396,414):bolt((282.35,y,z),'X',1.55)
    # A narrow back wall leaves a full-width landing behind the chart room.
    block('iron',(33,0,454),(250,216,268),2)
    for s in S:
        for t in S:
            x=33+124*s;y=107*t
            block('peacock',(x,y,454),(10,10,268),.9)
            for z in (333,540,579):block('iron',(x,y,z),(13,13,15),.6)
    for j in range(4):
        i=batch();a,b=(125,108) if j%2==0 else (108,125)
        block('teal',(a+1,0,377),(5,b*2-6,107),.6)
        block('cream',(a+1,0,496),(6,b*2-6,131),.6)
        block('yellow',(a+4,0,427),(5,b*2-4,6))
        block('peacock',(a+3,0,565),(7,b*2-2,34),.5)
        block('iron',(a+4,0,331),(5,b*2-4,18))
        for u in range(-2,3):
            y=u*(b-8)*.4
            block('steel',(a+4,y,380),(4,3,77))
            for z in (347,411):bolt((a+6,y,z),'X',1.55)
        for u in (-1,0,1):
            y=u*(b-8)*2/3;wid=(b-8)*2/3-3
            block('iron',(a+5,y,490),(6,wid,87),1.2)
            block('blind' if (u+j)%3 else 'glass',(a+8,y,491),(1.5,wid-8,75))
            block('steel',(a+9,y,509),(2,wid-5,3))
            block('iron',(a+9,y,490),(2,3,78))
            block('steel',(a+8,y,446),(8,wid+1,4),.45)
        if j in (0,2):
            sign('charts' if not j else 'cable',a+9,0,563,149,25,'iron',5)
            block('teal',(a+6,0,376),(7,90,71),1)
            for s in S:
                for t in S:bolt((a+9.5,s*39,376+t*30),'X',2)
            tag('deckno',(a+9.8,0,376),49,52)
        else:
            for u in (-66,58):
                block('oxide',(a+5,u,380),(5,55,64),0,(4,0,0))
                block('armour',(a+8,u,381),(4,51,60),0,(4,0,0))
                for s in S:
                    for t in S:bolt((a+10,u+s*20,381+t*23),'X',1.8)
        group(i,(33,0,0),90*j)
    # Gasketed steel access door and exposed armoured cable loom, port side.
    block('iron',(-29,119,431),(95,6,216),1)
    block('peacock',(-29,123,431),(84,4,206),1)
    block('iron',(-29,126,475),(64,4,84),1.5)
    block('glass',(-29,128,475),(55,2,75))
    block('yellow',(-29,126,326),(82,6,10))
    block('brass',(-57,129,421),(20,5,5),.8)
    for z in (350,510):C('steel',(13,126,z),3,18)
    for i in range(3):
        x=92+11*i
        hose('rubber',[(x,117,580),(x,123,548),(x,124,394),(x-9,124,381),(x-31,122,379-10*i),(x-37,121,326)],3.7,8)
    for z in (414,527):block('steel',(103,124,z),(43,10,6),.6)
    washing()
    block('iron',(18,0,589),(335,268,12),1)
    for s in S:
        block('cream',(18,s*132,590),(335,6,8))
        for x in (-80,136):
            block('iron',(x,s*120,575),(35,14,12),.7)
            block('bulb',(x,s*122,570),(27,10,7),.7)


def plan(a,b,c):
    return [(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c),(-a+c,-b),(a-c,-b),(a,-b+c)]
def pilothouse():
    # Matching chamfers at each of the eight corners. The smoked hinged top panes
    # and half-lowered sashes leave actual sight lines through the opaque UE material.
    for z,a,b,c,h,k in [(602,195,159,38,14,'iron'),(611,190,154,37,6,'steel'),
            (617,175,139,35,8,'deck'),(648,167,131,33,61,'peacock'),(676,172,136,34,9,'cream'),
            (684,175,139,35,7,'iron'),(846,207,171,43,10,'iron'),(868,211,175,43,42,'cream'),
            (889,221,185,46,9,'peacock'),(896,224,188,47,8,'iron')]:
        if z in (648,676,684):
            # Continuous hollow sill. The cabin floor is 621, below the full steering wheel.
            verts=[(x,y,level) for level in (z-h/2,z+h/2)
                   for edge in (plan(a,b,c),plan(159,123,31)) for x,y in edge]
            faces=[]
            for u in range(8):
                v=(u+1)%8
                faces.extend([(u,v,16+v,16+u),(8+v,8+u,24+u,24+v),
                              (16+u,16+v,24+v,24+u),(u,8+u,8+v,v)])
            mesh(k,verts,faces)
        else:P(k,plan(a,b,c),h,(0,0,z),'XY',1.2)
    for j in range(4):
        i=batch();x,y=(167,131) if j%2==0 else (131,167)
        for u in (-.72,-.36,0,.36,.72):
            block('teal',(x+.8,(y-33)*u,647),(3,(y-34)*.35,45),.6)
            for z in (630,663):bolt((x+2.4,(y-33)*u,z),'X',1.7)
        sign('brname',x+48,0,868,2*(y-5),39,'iron',6)
        group(i,O,90*j)
    lo=plan(171,135,34);hi=plan(204,168,42)
    for j in range(8):
        count=(4 if j%4==3 else 5) if j%2 else 1
        def p(t,f):
            u=V((*lo[j],686)).lerp(V((*lo[(j+1)%8],686)),t)
            v=V((*hi[j],844)).lerp(V((*hi[(j+1)%8],844)),t)
            return u.lerp(v,f)
        for m in range(count):
            a,b=m/count,(m+1)/count
            beam('cream' if not m else 'iron',p(a,0),p(a,1),10 if not m else 6,8,.55)
            f=.82 if (j+m)%3 else .77
            def pane(k,g,h):
                v=[p(a,g),p(b,g),p(b,h),p(a,h)]
                mesh(k,v,[(0,1,2,3)])
            pane('twilight',f,1)
            beam('steel',p(a,f),p(b,f),3.8,4)
            h=.095 if j in (7,1,5) else .18
            if j in (0,2,4,6) or (j==3 and m in (0,3)):h=f
            pane('glass',0,h)
            if h<f:beam('steel',p(a,h),p(b,h),3,3)
            if j==7:
                C('steel',p(a+.04,f)+V((2.5,0,0)),3.7,6,'X',10)
                R('iron',p(a+.04,f)+V((3,0,0)),p(a+.13,.45)+V((3,0,0)),1.35)
                R('black',p(a+.13,.28)+V((3,0,0)),p(a+.13,.63)+V((3,0,0)),1.78)
    for y in (-81,81):
        block('iron',(179,y,589),(8,5,21))
    sign('view',184,0,581,179,19,'iron',6)
    # Independently finished belly and drip edges. Ribbing stops short of the mast foot.
    for s in S:
        for x in (-146,-76,0,76,146):
            block('slate',(x,s*133,596),(7,36,5),.45)
            block('steel',(x,s*119,900.6),(3,114,1.8))
        for x in (-145,145):
            block('iron',(x,s*137,603),(29,17,11),.5)
            bolt((x,s*138,597.5),'Z',3)
        block('iron',(148,s*165,878),(26,26,24),1)
        C('iron',(148,s*165,893),10,8)
        C('port' if s>0 else 'stbd',(148,s*165,903),8,14,n=16)
        C('iron',(148,s*165,911),9.4,3)
        # Searchlight base, gusset and spherical seat at bow corners.
        block('peacock',(186,s*166,893),(43,70,12),1.7)
        beam('iron',(181,s*145,852),(190,s*193,891),8,9,.45)
        C('iron',(190,s*187,902),18,8,n=16)
        C('yellow',(190,s*187,908),14,5,n=16)
        C('steel',(190,s*187,914),7,9,n=12)
    for j in range(2):
        y=(j*2-1)*86;z=934-6*j
        block('iron',(-120,y,914),(11,12,28),.7)
        C('red',(-125,y,z),14,25,'X',16)
        L('brass',(-113,y,z),[(6,0),(6,14),(9,35),(14,47),(22,58),(22,61),(20,61),(12,49),(7,35),(4,5),(4,0)],'X',20)
        C('black',(-89,y,z),6.9,2,'X',16)
        ring('iron',(-52,y,z),23,20,3,'X',20)
def cabin():
    # The tiller wheel, raised teak chair, brass binnacle and the pilot's domestic arrangements.
    block('walnut',(113,0,657),(45,183,77),2.4)
    block('honey',(113,0,694),(52,196,7),1)
    for s in S:
        block('iron',(108,63*s,705),(28,45,18),1,(0,-12,0))
        for y in (-10,10):
            C('brass',(94,63*s+y,706),8,4,'X',16)
            C('bulb',(91,63*s+y,706),6,2,'X',16)
            R('black',(89.8,63*s+y,706),(89.8,63*s+y+3.5*s,709),.57,6)
            C('iron',(89.7,63*s+y,706),1,1,'X',8)
        R('silver',(106,77*s,711),(94,77*s,735),1.6)
        C('red',(94,77*s,735),4,6,'Y',10)
    C('brass',(114,0,712),14,29,n=20)
    C('iron',(114,0,729),18,8,n=20)
    C('cream',(114,0,734),15,3,n=20)
    C('steel',(80,0,703),7,61,'X',16)
    ring('walnut',(57,0,703),42,37,6,'X',36)
    ring('brass',(53.8,0,703),41,39,1,'X',32)
    C('brass',(57,0,703),11,12,'X',16)
    for j in range(8):
        a=tau*j/8
        def p(r):return (57,r*cos(a),703+r*sin(a))
        R('honey',p(9),p(49),2.6,8)
        R('walnut',p(42),p(53),3.6,8)
    C('iron',(-17,0,625),28,9,n=16)
    C('steel',(-17,0,649),8,45,n=16)
    block('walnut',(-17,0,673),(55,58,8),2)
    B('claret',(-16,0,682),(52,56,14),5,n=3)
    B('walnut',(-44,0,713),(8,57,79),3,(0,-9,0))
    B('claret',(-38,0,718),(11,50,62),5,(0,-9,0),n=2)
    for s in S:
        C('brass',(-16,30*s,691),2.6,37)
        block('honey',(-15,30*s,711),(48,7,6),1)
    # Full chart, pencil, rolled sheets, mug and a task light.
    for x in (-126,-55):
        for y in (64,106):block('walnut',(x,y,658),(7,7,81))
    block('honey',(-90,84,700),(96,63,7),1.5)
    block('nautical',(-90,84,704),(75,51,.65),0,(0,0,-5))
    for x in (-132,-124):C('sailcloth',(x,84,708),4,61,'Y',10)
    block('red',(-81,75,705),(28,1.6,1.6),0,(0,0,19))
    C('cream',(-50,105,710),6,14)
    C('black',(-50,105,717),5,1)
    ring('cream',(-44,105,711),4.4,3,2,'Y',12)
    hose('brass',[(-113,111,705),(-113,110,741),(-107,102,749),(-89,88,749)],1.8)
    C('teal',(-89,88,745),14,10,n=16,end=6)
    C('bulb',(-89,88,740),11,2,n=16)
    for y in (-75,75):
        block('iron',(0,y,840),(113,19,7),.6)
        block('bulb',(0,y,835),(103,12,5),.8)
    block('teal',(-119,-79,661),(51,65,91),2)
    for z in (644,662,680,698):
        block('iron',(-91,-79,z),(6,58,14))
        block('brass',(-87,-79,z),(3,19,4))
    sign('watch',-89,-79,726,60,20,'iron',4)
    block('iron',(-94,-79,716),(3,5,28))
def Wheelhouse():
    pilothouse();cabin()
