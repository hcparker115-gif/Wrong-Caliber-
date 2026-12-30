"""Service refit. Metres, deck-local except hull and rails. No transforms baked onto sockets."""
from bw_kit import *
import bw_kit_a as first,bw_kit_g as liftkit,bw_kit_b as belts,city
def flange(c,n,r=.012):
    rod(c-n*.002,c+n*.004,r*1.39,'iron',10)
    rod(c+n*.003,c+n*(r*.8+.003),r,'steel',6)
def tub():
    # Rolled skirt, lower rub rail, stepped tread flange. Original seating radii and heights.
    for r,z,h,k in [(1.34,-.389,.465,'iron'),(1.523,-.132,.312,'slate'),(1.62,-.185,.119,'iron'),(1.557,.034,.201,'black'),(1.5,.547,1.006,'teal'),(1.573,.256,.103,'patina'),(1.619,1.034,.146,'iron'),(1.592,1.115,.09,'floor'),(1.614,1.087,.014,'steel'),(1.576,.294,.021,'yellow')]:
        # Retain all 48 original rim vertices on the standing surface. Save the difference below deck.
        drum((0,0,z),r,h,k,48 if k=='floor' or r==1.62 else 32 if z<.3 or z==1.087 else 36,'Z')
    for j in range(20):
        a=j*pi/10;n=V((cos(a),sin(a),0))
        box((.068,.016,.83),n*1.526+Z*.578,'iron',0,a)
        box((.013,.063,.83),n*1.558+Z*.578,'teal',0,a)
        for z in (.364,.887):rod(n*1.562+Z*z,n*1.578+Z*z,.014,'steel',6)
        if j%2==0:
            box((.039,.294,.215),n*1.511+Z*.62,'black',.003,a)
            for i in (-1,0,1):B((.043,.257,.012),n*1.539+Z*(.62+i*.053),'patina',0,(0,.39,a))
    for j in range(-5,6):
        a=j*.285;n=V((cos(a),sin(a),0));u=Z.cross(n)
        cut=.257 if abs(j)<=1 else .104 if abs(j)==2 else 0
        top=2.144-cut;h=top-1.16
        # Folded plate, continuous toe, paired fishplates and a narrow capped channel.
        box((.023,.431,h-.011),n*1.526+Z*(1.16+(h-.011)/2),'guard' if j%3 else 'teal',.002,a)
        box((.141,.426,.015),n*1.47+Z*1.1675,'iron',0,a)
        box((.169,.431,.016),n*1.488+Z*(top-.008),'patina',.002,a)
        box((.011,.401,.027),n*1.41+Z*(top-.025),'yellow' if abs(j) in (2,5) else 'teal',0,a)
        box((.013,.405,.035),n*1.564+Z*(top-.026),'teal',0,a)
        for t in S:
            p=n*1.477+u*(t*.177)
            box((.106,.014,h-.02),p+Z*(1.16+(h-.02)/2),'teal',0,a)
            box((.012,.038,h-.038),p-n*.051+Z*(1.16+(h-.038)/2),'iron',0,a)
            for z in (1.235,top-.089):
                rod(n*1.412+u*(t*.177)+Z*z,n*1.427+u*(t*.177)+Z*z,.011,'steel',6)
        box((.015,.075,h-.04),n*1.544+Z*(1.154+h/2),'teal',0,a)
        for z in (1.245,top-.101):flange(n*1.55+Z*z,n,.013)
        for t in S:flange(n*1.447+u*(t*.107)+Z*1.175,Z,.012)
        if abs(j) in (2,5):
            box((.007,.25,.076),n*1.508+Z*(top-.137),'notice' if j<0 else 'stripe',0,a)
        if abs(j)==5:
            bar(n*1.474+Z*1.189,n*1.251+Z*1.919,.035,'iron',.047,.002)
            bar(n*1.251+Z*1.919,n*1.47+Z*1.919,.03,'teal',bev=0)
    for s in S:
        # Paired webs carrying the stop shoe, open between the side cheeks.
        y=s*.827
        for t in S:
            P([(.142,1.16),(.378,1.16),(.77,1.779),(.723,1.898),(.59,1.898)],.014,(0,y+.097*t,0),'teal','XZ',.002)
            bar((.158,y+t*.097,1.17),(.602,y+t*.097,1.895),.033,'patina',.039,0)
        box((.331,.262,.022),(.278,y,1.171),'iron',.002)
        box((.279,.224,.028),(.644,y,1.9),'iron',.002)
        drum((.649,y,1.82),.058,.241,'patina',16)
        for t in S:
            flange(V((.649,y+.12*t,1.82)),V((0,t,0)),.025)
            flange(V((.325,y+.066*t,1.182)),Z)
        rod((-1.538,.334*s,.122),(-1.538,.334*s,1.485),.037,'yellow',12)
        for z in (.477,1.039):bar((-1.531,.334*s,z),(-1.291,.334*s,z),.049,'iron',bev=0)
    for i in range(5):drum((-1.545,0,.187+i*.239),.029,.71,'steel',10)
    T(.703,.658,.045,(0,0,1.138),'safety','Z',48)
    for i in range(16):
        a=i*pi/8;n=V((cos(a),sin(a),0))
        box((.072 if i%4 else .127,.015,.002),n*.775+Z*1.161,'cream',0,a)
def station():
    L([(0,0),(.57,0),(.57,.064),(.526,.103),(.43,.103),(.37,.29),(.37,1.22),(.45,1.31),(.45,1.43),(0,1.43)],(0,0,0),'teal','Z',40)
    for z,r,h,k in [(.076,.566,.058,'iron'),(.32,.393,.036,'black'),(1.126,.385,.023,'yellow'),(1.388,.47,.069,'black'),(1.485,.489,.13,'patina'),(1.425,.491,.014,'steel'),(1.521,.491,.018,'iron')]:
        C(r,h,(0,0,z),k,'Z',40 if z==1.485 else 32)
    for i in range(12):
        a=i*pi/6;n=V((cos(a),sin(a),0))
        flange(n*.503+Z*.105,Z,.019)
        box((.057,.013,.748),n*.39+Z*.708,'iron',0,a)
        box((.01,.051,.748),n*.416+Z*.708,'teal',0,a)
        if i%3==0:box((.013,.062,.023),n*.386+Z*1.191,'cream',0,a)
    for t in S:
        y=t*.532
        P([(-.24,.24),(.37,.24),(.47,.42),(.47,1.27),(.36,1.45),(-.12,1.45),(-.24,1.22)],.022,(0,y,0),'secondary','XZ',.002)
        box((.48,.121,.013),(.12,y,1.445),'patina',.002)
        for x in (-.12,.29):
            box((.016,.111,1.187),(x,y,.844),'teal')
        for z in (.434,1.242):
            box((.511,.023,.062),(.087,t*.599,z),'iron',.002)
            box((.431,.148,.013),(.087,t*.461,z),'iron')
            for x in (-.12,.29):
                drum((x,t*.617,z),.023,.011,'patina',10)
                drum((x,t*.62765,z),.014,.012,'steel',6)
        box((.251,.007,.102),(.079,t*.546,.914),'serial')
    for i in range(8):
        a=i*pi/4;flange(V((.412*cos(a),.412*sin(a),1.531)),Z,.014)
def rails(path=None):
    # Reuse path breakpoints and existing shoe centres, including the hatch and two stern gaps.
    if path:path()
    else:first.rails(1)
    joints=set()
    for o in list(bpy.context.scene.objects):
        p=o.location.copy();a=o.rotation_euler.z;u=V((cos(a),sin(a),0));n=Z.cross(u)
        d=[max(v.co[i] for v in o.data.vertices)-min(v.co[i] for v in o.data.vertices) for i in range(3)]
        l,b,h=d
        if o.name.startswith(('lathe','cyl')):
            o.scale.x=o.scale.y=.46
            continue
        if abs(h-.174)<.0001 or abs(h-1.086)<.001:
            key=tuple(round(c,4) for c in p)+(round(abs(u.x),3) if h<.2 else 0,)
            if key in joints:
                bpy.data.objects.remove(o,do_unlink=True)
                continue
            joints.add(key)
            if h<.2:continue
        bpy.data.objects.remove(o,do_unlink=True)
        if abs(h-1.086)<.001:
            box((.046,.046,h),p,'teal',0,a)
            box((.066,.065,.038),p+Z*.507,'patina',0,a)
        elif abs(h-.082)<.001:
            rod(p-u*l/2+Z*.013,p+u*l/2+Z*.013,.028,'patina',8)
        elif abs(h-.043)<.001:box((l,.023,.032),p,'iron',0,a)
        elif abs(h-.114)<.001:
            box((l,.013,h),p,'teal',0,a)
            box((l,.063,.012),p+Z*.05,'iron',0,a)
        elif abs(h-1.399)<.001:
            box((l,.021,h),p,'guard',.002,a)
            for t in S:
                for x in (-.29,0,.29):
                    box((.012,.056,1.348),p+n*t*.036+u*l*x,'teal',0,a)
        elif abs(h-1.394)<.001:
            # The narrow tier-three gate uses the 9 mm shoulders as its stop.
            gate=path and l<.101 and abs(p.x+23.53)<.7 and abs(p.y+4.46)<1
            box((.017,.176 if gate else .194,h),p,'iron',0,a)
            for t in S:box((.074,.014,h),p+n*(.090 if gate else .091)*t,'teal',0,a)
        elif abs(h-.079)<.001:
            for t in S:box((l,.015,.045),p+n*.072*t,'patina',0,a)
        elif abs(h-.097)<.001:
            for t in S:box((l,.004,h),p+n*.013*t,'stripe',0,a)
        elif abs(h-.086)<.001:
            box((l,b,.017),p+Z*.0345,'patina',.0015 if path and l<1 else 0,a)
            for t in S:box((l,.012,.036),p+n*.081*t+Z*.015,'yellow',0,a)
        elif path and abs(h-.156)<.001:
            box((l,.016,h),p,'teal',0,a)
            box((l,.081,.012),p+Z*.072,'patina',0,a)
        elif path and abs(h-1.138)<.001:
            box((l,.022,h),p,'guard',.002,a)
            for t in S:
                box((.016,b,h),p+u*t*(l/2-.015),'iron',0,a)
                for z in (-.41,.41):box((l,.027,.036),p+n*t*.02+Z*z,'teal',0,a)
        elif path and abs(h-.096)<.001:
            box((l,b,.018),p+Z*.039,'patina',.002,a)
            for t in S:box((l,.012,.078),p+n*t*(b/2-.006)-Z*.009,'yellow',0,a)
        elif path and abs(h-1.212)<.001:box((l,b,h),p,'iron',.009,a)
        elif path and abs(h-.091)<.001:box((l,b,h),p,'iron',0,a)
        else:raise ValueError(d)

def belt(edge):
    r=.28 if edge else .35;top=.488 if edge else .528
    box((1,r*2,.106),(0,0,.378),'black')
    for s in S:
        for b,y,h,z,k in [(.012,.009,top-.265,(top+.265)/2,'teal'),(.068,.034,.009,top-.0045,'patina'),
                          (.066,.033,.012,.265,'iron'),(.01,.061,.023,top-.016,'yellow'),
                          (.012,.055,.025,.28,'teal')]:
            box((1,b,h),(0,s*(r+y),z),k)
        for t in S:
            x=.325*t;y=s*(r-.044)
            box((.053,.052,.273),(x,y,.16),'teal')
            box((.121,.121,.022),(x,y,.011),'iron',0)
            box((.085,.046,.117),(x,s*(r+.028),.368),'iron')
            drum((x,s*(r+.052),.369),.036,.018,'patina',8)
            drum((x,s*(r+.064),.369),.017,.012,'steel',6)
            for j in S:drum((x+j*.044,y,.027),.009,.011,'steel',6,'Z')
            box((.063,.012,.023),(x,s*(r+.061),top-.016),'black')
    for x in (-.4,0,.4):drum((x,0,.347),.081,r*2+.012,'patina',12)
def bucket():
    drum((0,0,0),.029,.683,'steel',12)
    box((.158,.492,.009),(.099,0,-.067),'teal',0)
    box((.012,.494,.146),(.023,0,.003),'patina',0)
    B((.009,.492,.125),(.162,0,-.006),'teal',.0015,(0,.217,0))
    drum((.176,0,.055),.0095,.533,'yellow',8)
    for s in S:
        P([(0,-.033),(.021,-.073),(.159,-.073),(.178,.059),(.017,.082),(-.025,.034)],.009,(0,s*.249,0),'teal','XZ',.004)
        drum((0,.263*s,0),.028,.022,'iron',10)
        pin((0,.274*s,0),'Y',.017,'patina')
        for x in (.051,.134):drum((x,s*.255,-.049),.008,.007,'steel',6)
def lift():
    for s in S:
        y=s*.384
        plate(0,y,.064,.92,.199,'iron',.064,0)
        for t in S:
            flange(V((t*.383,y,.064)),Z,.017)
            bar((t*.372,y,.061),(t*.078,y,.909),.043,'teal',.038,0)
            box((.017,.081,1.84),(t*.1,y,.982),'teal')
            box((.037,.052,1.12),(t*.225,s*.301,1),'rubber')
        box((.208,.014,1.839),(0,y,.986),'teal',.002)
        box((.046,.065,1.55),(0,y,.954),'iron')
        for z in (.44,1.56):
            drum((0,s*.303,z),.238,.061,'black',16)
            drum((0,s*.425,z),.138,.061,'teal',16)
            drum((0,s*.459,z),.092,.016,'patina',12)
            drum((0,s*.47,z),.058,.015,'iron',12)
            drum((0,s*.4829625,z),.036,.025925,'steel',6)
            for t in S:
                for j in S:drum((.079*j,s*.458,z+t*.079),.013,.012,'steel',6)
        box((.153,.02,.43),(0,s*.426,1),'stripe')
        box((.446,.099,.036),(0,y,1.982),'teal',0)
        box((.224,.088,.035),(0,y,1.947),'iron')
        for z in (.154,1.844):
            box((.39,.095,.052),(0,y,z),'yellow',0)
            for t in S:
                bar((t*.147,y,z),(0,y,.44 if z<1 else 1.56),.033,'iron',bev=0)
                drum((t*.146,s*.435,z),.013,.016,'steel',6)
    for z in (.44,1.56):drum((0,0,z),.119,.812,'slate',16)
    box((.152,.81,.099),(0,0,1.01),'iron',.003)
def panel():
    city.panel()
    for o in list(bpy.context.scene.objects):
        for m in o.modifiers:
            if m.type=='BEVEL':m.width=min(.0025,m.width)
        if o.name.startswith(('lathe','cyl')) and o['swatch']=='steel':
            # Reduce across flats, keeping each washer seat and the depth of its hole.
            for v in o.data.vertices:
                for j in ([1,2] if o.location.x>.1 or o.location.z>.2 and o.location.x<0 else [0,1]):v.co[j]*=.68
        if o['swatch']=='yellow':o['swatch']='safety'
        if o.name.startswith('poly') and o['swatch']=='iron':o.scale.y=.24
        if o['swatch']=='black' and o.location.z>.64 and o.location.x>0:
            o.scale.x=.24;o.location.x=.073
        if o['swatch']=='slate' and o.location.x>0:o['swatch']='teal'
    for y in (-1.37,-.49,.49,1.37):
        B((.011,.082,1.044),(-.096,y,.699),'teal',0,(0,.089,0))
        for z in (.371,1.082):box((.102,.092,.012),(.006,y,z),'iron')
    for z in (.371,1.082):
        box((.086,2.942,.01),(.024,0,z),'teal')
    box((.01,.584,.172),(-.003,0,.71),'notice')
    box((.011,2.946,.018),(-.049,0,1.292),'yellow')
    for t in S:
        box((.019,.029,1.147),(.047,t*1.466,.666),'teal')
        box((.025,.052,1.159),(.008,t*.269,.686),'iron')
        for z in (.52,.895):flange(V((-.005,t*.269,z)),V((-1,0,0)),.011)
def hull():
    # Keep the load-bearing slabs, shaft, gratings, lights and service hatches in their exact bays.
    first.hull()
    idx=0
    for o in list(bpy.context.scene.objects):
        p=o.location
        if o['swatch']=='yellow':o['swatch']='walk' if p.z>4.199 else 'safety'
        if p.z<3.05 or (abs(p.x+10.4)<.57 and abs(p.y)<.56):continue
        for m in o.modifiers:
            if m.type=='BEVEL':m.width=min(m.width,.007 if o['swatch']=='con' else .003)
        if o.name.startswith('box') and abs(p.z-4.02)<.0001 and o['swatch'] in ('deck','slate'):
            o['swatch']=['deck','deck2','deck3','deck'][idx%4];idx+=1
            dx,dy=[max(v.co[i] for v in o.data.vertices) for i in (0,1)]
            # Thin perimeter welds below the existing stud heads.
            for t in S:
                box((2*dx-.036,.008,.0026),(p.x,p.y+t*(dy-.011),4.2005),'weld')
                for s in S:drum((p.x+s*(dx-.073),p.y+t*(dy-.073),4.2002),.025,.002,'patina',8,'Z')
        if o.name.startswith('box') and o['swatch']=='teal' and abs(p.z-4.066)<.001:
            for z in (4.012,4.136):box((1.971,.013,.019),(p.x,math.copysign(8.036,p.y),z),'yellow' if z>4.1 else 'patina')
            for t in S:
                box((.083,.022,.164),(p.x+t*.815,math.copysign(8.043,p.y),4.066),'iron')
                for z in (4.025,4.106):drum((p.x+t*.815,math.copysign(8.059,p.y),z),.014,.016,'steel',6)
models={'BW_Tub':tub,'BW_Station':station,'BW_Rails_1':rails,'BW_Hull':hull,'City_Panel':panel,
        'BW2_Lift':lift,'BW2_Lift_Bucket':bucket,'BW_Belt100':lambda:belt(False),'BW_Edge100':lambda:belt(True)}

