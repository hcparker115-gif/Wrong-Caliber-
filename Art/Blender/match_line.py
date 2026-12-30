"""Replacement fabrications. Keep the source routes, step heights and mounting centres."""
from bw_kit import *
import bw_kit_a as first,bw_kit_b as belt,bw_kit_c as freight,bw_kit_j as ladder
import bw_kit_e as second,bw_kit_f as bow,bw_kit_l as third
import match_deck as deck,city
def conveyor(k):
    rows=belt.route(k);r=.28 if k=='EdgeTurn' else .35
    h=.048 if k=='EdgeTurn' else .088
    sweep(rows,-r,r,-.115,-.009,'black')
    for s in S:
        for mid,d,z1,z2,col in [(r+.009,.012,-.171,h-.009,'teal'),(r+.034,.068,h-.009,h,'patina'),
                (r+.033,.066,-.181,-.169,'iron'),(r+.061,.010,h-.029,h-.008,'yellow')]:
            sweep(rows,s*mid-d/2,s*mid+d/2,z1,z2,col)
        if len(rows)==25:anchors=[rows[i] for i in (7,17)]
        else:
            anchors=[(rows[0][0].lerp(rows[-1][0],i),V((0,1,0)),0)
                     for i in ([.105,.51,.895] if k=='BeltUp' else [.5])]
        for i,(p,n,u) in enumerate(anchors):
            ang=atan2(-n.x,n.y);along=V((n.y,-n.x,0))
            foot=p+n*s*(r-.044);foot.z=0;z=p.z-.143
            box((.053,.052,z),foot+Z*z/2,'teal',0,ang)
            box((.121,.121,.022),foot+Z*.011,'iron',0,ang)
            q=p+n*s*(r+.061)-Z*.071
            box((.085,.046,.117),q-n*s*.033,'iron',0,ang)
            rod(q-n*s*.012,q+n*s*.001,.036,'patina',8)
            rod(q,q+n*s*.009,.017,'steel',6)
            if len(rows)!=25:
                for j in S:drum(foot+along*j*.044+Z*.027,.009,.011,'steel',6,'Z')
            if k=='BeltUp':
                offset=.27 if i<2 else -.27
                bar(foot+Z*.079,foot+Z*(z+.5*offset+.039)+along*offset,.042,'iron',bev=0)
                box((.085,.075,.033),foot+Z*(z*.49),'yellow',0,ang)
    if len(rows)!=25:
        for i in (.2,.8) if k=='Belt50' else (.1,.5,.9):
            q=rows[0][0].lerp(rows[-1][0],i)-Z*.093
            drum(q,.081,2*r+.012,'patina',12)
        if k=='BeltUp':
            for i in range(9):
                q=rows[0][0].lerp(rows[-1][0],(i+.5)/9)
                for s in S:box((.024,.056,.055),q+V((0,s*(r+.038),.053)),'iron',.002)
def refine(obs,limit=.002,fac=1):
    for o in obs:
        for m in o.modifiers:
            if m.type=='BEVEL':m.width=min(limit/fac,m.width)
def mechanisms(n):
    key=n[3:];fn=belt.table[key][0];fn()
    obs=list(bpy.context.scene.objects);refine(obs)
    for o in obs:
        p=o.location;k=o['swatch']
        if k=='orange':o['swatch']='secondary' if key!='BeltEnd' else 'yellow'
        if k=='yellow' and key=='Feed':o['swatch']='teal'
        if key=='Picker' and k=='yellow' and abs(p.z-.485)>.001:o['swatch']='iron'
        if key=='Picker_Head' and k=='yellow':o['swatch']='safety'
    for s in S:
        if key=='BeltEnd':
            for x in (-.15,.105):
                drum((x,s*.408,.083),.013,.014,'steel',6)
            box((.397,.012,.017),(-.036,s*.409,.024),'patina')
            for x in (-.155,.155):drum((x,s*.334,.047),.012,.011,'steel',6,'Z')
        elif key=='Feed':
            box((.172,.009,.231),(.385,s*.22,.226),'secondary',.002)
            for z in (.137,.313):
                for x in (.323,.447):drum((x,s*.225,z),.008,.006,'steel',6)
            box((.17,.006,.047),(.385,s*.225,.226),'serial')
        elif key=='Picker':
            for t in S:
                for z in (.293,.845):drum((.397*t,.496*s,z),.012,.008,'steel',6)
                box((.015,.013,.39),(.397*t,.493*s,.563),'patina')
            box((.62,.012,.023),(0,.219*s,1.17),'yellow')
        elif key=='Picker_Head':
            for t in S:drum((s*.213,t*.116,-.101),.011,.008,'steel',6,'Z')
        elif key.startswith('Chute'):
            x=.198 if key.endswith('B') else -.198
            for t in S:drum((x,(.275 if x>0 else .31)*s+t*.052,.041),.009,.009,'steel',6,'Z')
            box((.021,.037,.231),(x,s*(.315 if x>0 else .35),.2),'teal')
def models(n):
    if n in ('BW_Belt50','BW_BeltLeft','BW_BeltRight','BW_BeltUp','BW_EdgeTurn'):conveyor(n[3:])
    elif n[3:] in belt.table:mechanisms(n)
    elif 'Rails' in n:
        path={'BW2_Rails':second.rails,'BW3_Rails':third.rails}.get(n,first.table.get(n[3:]))
        deck.rails(path)
    else:return detail(n)
    return 1

def plant(n):
    getattr(city,n[5:].lower())()
    obs=list(bpy.context.scene.objects);refine(obs,.0025)
    for o in obs:
        p=o.location;k=o['swatch']
        if k=='glass':o['swatch']='lens16'
        if k=='orange':o['swatch']='teal' if n=='City_Depot' else 'safety'
        if k=='yellow' and o.name.startswith('poly'):o['swatch']='teal' if n=='City_Shoe' else 'safety'
        if n=='City_House':
            if k=='cream' and o.name.startswith('poly'):o['swatch']='secondary' if p.z<2 else 'teal'
            if k=='yellow':o['swatch']='safety' if p.z<.2 or p.z>1.1 else 'yellow'
        if n=='City_Depot':
            if k=='yellow' and 1.1<p.z<1.6 and o.name.startswith('box'):o['swatch']='teal'
            if k=='yellow' and o.name.startswith('lathe'):o['swatch']='patina'
            if k=='slate' and p.x<-.9 and p.z>2:o['swatch']='teal'
            if k=='steel' and abs(p.z-.9675)<.001:
                # Fold the tub rims into lips. Keep outer width, mouth and upper stop.
                o.scale.z=.32;p.z=.9896;o['swatch']='patina'
            if k=='teal' and abs(p.z-.6615)<.001:
                i=0 if abs(p.x+1.95)>.2 else 1
                sign=math.copysign(1,p.x+1.95 if i==0 else p.y-round(p.y/.9)*.9)
                o.scale[i]=.32;p[i]+=sign*.0136
        if n=='City_Shoe' and k=='yellow' and o.name.startswith('box'):o['swatch']='safety'
    if n=='City_Depot':
        for i in range(5):
            y=(i-2)*.9
            for s in S:
                box((.011,.031,.557),(-2.397,y+s*.314,.66),'patina')
                for z in (.421,.924):drum((-2.409,y+s*.313,z),.011,.015,'steel',6,'X')
                box((.036,.032,.125),(-2.45,y+s*.173,.506),'iron',.002)
                for z in (1.743,2.057):drum((-1.26,(i-2)*.776+s*.307,z),.012,.018,'steel',6,'X')
            box((.007,.586,.011),(-2.436,y,.891),'patina')
        for s in S:
            # Bolted access cover with bored hub, witness line, cable glands.
            for r,h,y,k in [(.288,.031,2.404,'secondary'),(.144,.051,2.429,'iron'),(.103,.025,2.46,'patina'),(.077,.021,2.481,'black')]:
                drum((-.148,s*y,1.631),r,h,k,32)
            for j in range(12):
                a=j*pi/6
                drum((-.148+.245*cos(a),s*2.425,1.631+.245*sin(a)),.013,.022,'steel',6)
            for x in (-1.135,.712):
                for z in (.851,1.847):
                    box((.081,.03,.108),(x,s*2.322,z),'iron',.002)
                    drum((x,s*2.345,z),.014,.018,'steel',6)
            box((.373,.009,.115),(1.544,s*2.326,.913),'serial')
            for x in (1.23,1.85):
                for z in (.478,.934):drum((x,s*2.325,z),.012,.015,'steel',6)
            for j in range(5):
                y=(j-2)*.776
                for x in (-.574,.291):drum((x,y+s*.11,2.536),.014,.014,'steel',6,'Z')
    elif n=='City_House':
        for s in S:
            for x in (-1.27,-.656,-.042,.572,1.186):
                if s<0 and x<-.6:continue
                for t in S:
                    box((.014,.018,.916),(x+t*.26,s*1.507,1.531),'black')
                    for z in (1.088,1.979):drum((x+t*.274,s*1.506,z),.008,.021,'steel',6)
                box((.561,.043,.018),(x,s*1.511,2.044),'teal')
            for x in (-1.56,1.56):
                box((.022,.029,.769),(x,s*1.475,.509),'iron')
            box((3.311,.018,.022),(0,s*1.511,2.131),'yellow')
            for y in (-1.055,-.527,0,.527,1.055):
                if s<0 and abs(y)<1:continue
                for t in S:box((.017,.013,.908),(s*1.897,y+t*.228,1.536),'black')
            for z in (.44,1.84):
                drum((-1.369,-1.56,z+s*.068),.033,.019,'steel',10,'Z')
        for x in (-1.257,-.653):
            for z in (1.238,1.889):drum((x,-1.578,z),.009,.014,'steel',6)
        box((.335,.014,.019),(-.955,-1.576,.763),'teal')
        for j in range(7):box((.759,.011,.012),(-.51,.361+j*.094,2.669),'iron')
    elif n=='City_Bench':
        for j in range(3):
            z=.391+j*.159
            for s in S:
                box((.029,.018,.046),(.379,.548+s*.121,z+.006),'iron')
                drum((.404,.548+s*.121,z+.012),.007,.011,'steel',6,'X')
            for i in range(8):drum((.305+i*.012,-.694,1.095),.045,.005,'iron',12,'X') if not j else None
        for y in (-.981,.981):
            for x in (-.274,.274):drum((x,y,.949),.011,.002,'patina',6,'Z')
    else:
        for s in S:
            for x,z in ((0,0),(2.673,-.626)):
                for j in range(8):
                    a=j*pi/4
                    drum((x+.209*cos(a),1.993*s,z+.209*sin(a)),.016,.014,'iron',6)
def cargo(n):
    if 'Intake' in n:intake(1 if n.endswith('L') else -1)
    else:freight.table[n[3:]]() if n!='BW_Crate' else freight.crate()
    obs=list(bpy.context.scene.objects);refine(obs)
    for o in obs:
        k=o['swatch'];p=o.location
        if k=='yellow' and o.name.startswith('poly'):o['swatch']='safety'
        if k=='orange':o['swatch']='yellow'
        if k=='yellow' and n=='BW_PartBox':o['swatch']='secondary'
        if k=='yellow' and 'Intake' in n:
            o['swatch']='patina' if o.name.startswith('fold') else 'teal'
        if n=='BW_Crate' and k=='yellow':o['swatch']='secondary'
    for s in S:
        if n=='BW_Board':
            for t in S:
                for z in (1.017,2.02):drum((.076,.942*t,z),.011,.014,'steel',6,'X')
                box((.011,.019,.991),(-.063,s*.889,1.515),'iron')
            box((.031,.032,1.142),(-.074,s*.816,1.51),'iron')
        elif n=='BW_Dock':
            for x in (-1,0,1):
                for t in S:drum((x+.298*t,.554*s,.085),.012,.014,'steel',6,'Z')
                box((.844,.019,.015),(x,.497*s,.162),'teal')
        elif n=='BW_Crate':
            for x in (-.293,.293):
                for z in (.113,.614):drum((x,s*.44,z),.01,.014,'steel',6)
            box((.77,.013,.015),(0,s*.439,.677),'yellow')
        elif n=='BW_PartBox':
            for x in (-.429,.429):
                drum((x,s*.542,.799),.014,.014,'iron',6)
                box((.011,.013,.513),(x,s*.539,.485),'patina')
            for x in (-.62,.62):
                for z in (.242,.805):drum((x,s*.547,z),.012,.006,'steel',6)
        elif 'Intake' in n:
            rows=intake_rows(1 if n.endswith('L') else -1)
            sweep(rows,s*.464-.005,s*.464+.005,.117,.137,'yellow')
            for i in [5,10,15,20,24,27,28,31,33,37,41,45,49,54,58,62]:
                p,u,_=rows[i]
                for z in (-.159,.071):rod(p+u*s*.5+Z*z,p+u*s*.516+Z*z,.012,'steel',6)
def detail(n):
    if n in ('City_Depot','City_House','City_Bench','City_Shoe'):plant(n)
    elif n in ('BW_Board','BW_Dock','BW_Intake_L','BW_Intake_R','BW_PartBox','BW_Crate'):cargo(n)
    elif n.startswith(('Courier','Dress')) or n=='City_Pad':return props(n)
    elif 'Ladder' in n or n=='BW_PadArm':return climbing(n)
    else:ship(n)
    return 1
