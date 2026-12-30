"""Salvage refit. Use original centimetre socket transforms, including the moving groups."""
import sv16_models as sv,match_gun
from dress import B,C,P,R,S,O
from math import sin,cos,tau,atan
from match_line import refine
from mathutils import Vector, Matrix
import bpy

def copper_return(o,side):
    # Circular bends, both open ends buried inside the tank. Preserve the outer X datum.
    zaxis=Vector((0,0,1))
    out=Vector((side,.43,0)).normalized()
    across=zaxis.cross(out)
    phase=-side*atan(.43)
    r=1.5
    stations=[(-5,-tau/4,4.3)]
    stations += [(-3.5,-tau/4+i*tau/8,0) for i in range(3)]
    stations += [(5.5,i*tau/12,0) for i in range(4)]
    stations += [(7,tau/4,4.3)]
    v=[];f=[]
    for i,(z,a,inside) in enumerate(stations):
        c=Vector((side*5.75825,12,z))
        if inside:c-=out*inside
        else:c+=r*((cos(a)-1)*out+sin(a)*zaxis)
        radial=cos(a)*out+sin(a)*zaxis
        for j in range(8):
            b=j*tau/8+phase
            v.append(c+.86*(cos(b)*radial+sin(b)*across))
            if i:
                t=i*8+j;u=i*8+(j+1)%8
                f.append((t-8,u-8,u,t))
    o.matrix_world=Matrix.Identity(4)
    o.data.clear_geometry();o.data.from_pydata(v,[],f);o.data.update()
    o['swatch']='drawn';o['pipe']=True

def models(n):
    k=n[3:];sv.d.bits=[]
    if k in ('Sight_Scope','Cool_Loop'):
        match_gun.make(k)
        sides=iter(S)
        for o,t in list(sv.d.bits):
            if k=='Sight_Scope' and t=='blued' and o.location.z>10:o['swatch']='knurl'
            if k=='Sight_Scope' and o.name.startswith('lathe') and t=='blued':
                # Dish the steel backing under the existing glass. Its front plane used to
                # coincide with the ocular, causing a split reflection at grazing angles.
                centre,=[v for v in o.data.vertices if v.co.x < -4.99 and abs(v.co.y)+abs(v.co.z)<.001]
                centre.co.x+=.09
                o.data.update()
            if k=='Cool_Loop' and t=='copper':copper_return(o,next(sides))
            if k=='Cool_Loop' and t=='brass' and abs(o.location.y-12)<.001:
                sleeve=C(t,(5.75825 if o.location.x>0 else -5.75825,12,o.location.z),1.05,.68,'Z',6)
                sleeve['swatch']=t
                sv.d.bits.remove((o,t));bpy.data.objects.remove(o,do_unlink=True)
        return .01
    if k.startswith('Grab_'):
        import grab16_kit as grab
        grab.generate_grab(k)
    else:sv.generate(k)
    for o,t in sv.d.bits:
        p=o.location;box=o.name.startswith('box');cyl=o.name.startswith('cyl')
        tag={'olive16':'works16','oxide16':'works16','peacock':'secondary','linen':'fibre','bands':'stripe',
             'grind':'steel','rust':'oxide'}.get(t,t)
        if k.startswith('Mount'):
            if t in ('red','yellow'):tag='yellow' if box and abs(p.y)>20 else 'works16'
            if t=='cream':tag='secondary'
        if k.startswith('762_'):
            if t=='iron' and box and abs(p.y)>6:tag='secondary'
            if t=='linen':tag='grip'
            if t=='oxide16' and k=='762_C2_Action' and -13<p.x<-12:tag='company'
        if k=='Sight_Scanner' and t=='cream':tag='works16'
        if k in ('Cool_Fins','Cool_Sink') and t=='blued' and box:tag='works16'
        if k=='Cool_Fins' and t=='silver':tag='patina'
        if k=='End_Plain' and t=='blued':tag='works16'
        if k=='End_Inductor' and t=='cream':tag='works16'
        if t=='yellow' and o.get('slide'):tag='safety'
        if k=='DieHead' and t=='yellow':tag='works16'
        if k.startswith('Grab_'):
            if t=='oxide16':tag='red' if k=='Grab_Hopper' and p.z>105 else 'secondary'
            if t=='yellow':tag='safety' if not box else 'yellow'
            if t=='black':tag='rubber'
        elif k in ('HandJig','ReturnRack','ReturnBin','TestStand','SortGate','BenchVise','DieHead'):
            if t=='yellow' and k!='DieHead':tag='safety' if k=='SortGate' else 'yellow'
        if not k.startswith('Grab_') and not (k=='762_C1_Action' and o.name.startswith('poly') and len(o.data.vertices)==10):refine([o],.00085 if k not in sv.stock+sv.fixtures else .002,.01)
        o['swatch']=tag
    i=sv.batch()
    if k.endswith('_Action'):
        family=k[4];design=k[4:6]
        for s in S:
            B('blued',(-.3,5.96*s,9.68),(22.7,.27,.48),0)
            B('iron',(9.25,5.95*s,6.65),(7.36,.23,4.15),0)
            for x in (-10,3.9,12.7):C('silver',(x,6.13*s,9.66),.38,.27,'Y',6)
            B('company' if family=='C' else 'yellow' if family=='A' else 'secondary',(-16.6,s*6.98,6.8),(6.8,.04,.81),0)
        B('serial',(-4.16,6.02,6.45),(9.5,.25,3.74),0)
        if design=='A1':
            for x in (-18,-7):C('iron',(x,0,13.8),1.62,.58,'X',10)
        elif design=='A2':
            for s in S:
                for x in (-18.4,-9.7):C('brass',(x,s*4.03,18),.39,.27,'Y',6)
        elif design=='B2':
            for s in S:
                for x,z,r in [(-17.4,15.45,2),(-10.5,14.1,1.5)]:
                    for j in range(3):C('iron',(x+r*cos(j*tau/3),5.2*s,z+r*sin(j*tau/3)),.28,.15,'Y',5)
        elif design=='C1':
            for s in S:
                for z in (12.3,15.7):B('iron',(-14,s*4.83,z),(9.8,.32,.41),0)
                for x in (-18,-10):C('silver',(x,s*4.96,15.7),.36,.24,'Y',6)
        elif design=='C2':
            for x in (-19.23,-9.01):C('iron',(x,0,13.6),5.38,.36,'X',12)
    elif k.endswith('_Barrel'):
        if k[4]=='A':
            for x,r in ((3.64,4.62),(25.52,3.12)):C('patina',(x,0,0),r,.38,'X',12)
            for s in S:C('silver',(5,4.51*s,0),.38,.34,'Y',6)
            j=sv.batch();C('blued',(45.6,0,0),2.12 if k[5]=='1' else 2.84,.63,'X',10);sv.mark(j)
        if k[4]=='B':
            for x in (4.21,20.82):C('blued',(x,0,0),5.93,.42,'X',16)
            for x in (3,22):
                for s in S:C('silver',(x,s*6.05,0),.42,.4,'Y',6)
            j=sv.batch();C('silver',(31.68,0,0),4.03,.43,'X',14);sv.mark(j)
        if k[4]=='C':
            for x in ((5,29) if k[5]=='1' else (4.1,25.3,34)):
                if k[5]=='1':
                    for s in S:
                        B('company',(x-.96,2.51*s,0),(.44,.1,9.7),0)
                        for z in (-3.75,3.75):C('silver',(x+.78,2.56*s,z),.42,.29,'Y',6)
                else:
                    C('company' if x==34 else 'blued',(x-.82,0,0),6.59,.39,'X',16)
                    for j in range(5):
                        a=tau*(j+.5)/5
                        C('brass',(x+1.48,5.21*sin(a),5.21*cos(a)),.4,.25,'X',5)
    elif k.startswith('Mount'):
        for s in S:
            P('blued',[(-3.2,8),(-2.8,24),(-2.1,24),(-1.75,8)],.78,(0,s*12.5,0),'XZ',.06)
            for z in (11,23):
                C('iron',(0,s*12.97,z),1.16,.25,'Y',10)
                C('silver',(0,s*13.19,z),.73,.34,'Y',6)
            B('serial',(0,s*13.05,19.4),(3.74,.16,1.7),0)
            for j in range(4):
                a=tau*j/4
                C('silver',(2.96*cos(a),s*14.05,30+2.96*sin(a)),.38,.29,'Y',6)
        C('patina',(0,0,6.14),15.59,.29,'Z',20)
    elif k=='Trip_Cam':
        for s in S:
            C('iron',(-6,5.18*s,0),1.4,.26,'Y',10)
            C('silver',(-6,5.34*s,0),.8,.31,'Y',6)
    elif k=='Trip_Governor':
        for x in (-4,-6):C('patina',(x,0,0),4.93,.33,'X',14)
    elif k=='Sight_Twin':
        for s in S:
            for x in (-4.73,3.83):C('blued',(x,s*2.45,5.1),2.52,.45,'X',10)
            C('silver',(0,s*2.34,2.04),.44,.3,'Y',6)
    elif k=='Sight_Scanner':
        for s in S:
            B('secondary',(-.47,4.73*s,9.1),(8,.17,.52),0)
            for x in (-4.1,4.28):C('silver',(x,s*4.72,4.05),.36,.22,'Y',6)
    elif k=='Feed_Stick':
        for s in S:
            for z in (-5,5):C('silver',(s*3.7,-8.57,z),.41,.31,'Y',6)
            B('secondary',(s*5,-5.77,0),(.24,4.4,.43),0)
    elif k=='Feed_Drum':
        for j in range(10):
            a=tau*j/10;C('silver',(7.94*cos(a),-12.37,1+7.94*sin(a)),.43,.28,'Y',6)
        for s in S:B('secondary',(s*4.26,-12.36,1),(.58,.17,7.26),0)
    elif k=='Cool_Fins':
        for z in (-3.25,3.25):
            B('iron',(0,10.67,z),(12.69,.25,.53),0)
            for x in (-6,6):C('brass',(x,10.65,z),.42,.27,'Y',5)
    elif k=='Cool_Sink':
        for x in (-5,0,5):
            for z in (-4.17,5.21):C('blued',(x,9,z),2.43,.32,'Z',10)
    elif k=='End_Plain':
        for x in (1.38,2.81):C('iron',(x,0,0),2.35,.24,'X',10)
    elif k=='End_Inductor':
        for s in S:
            for x in (1.84,8.1):C('silver',(x,3.76*s,0),.49,.26,'Y',6)
        for x in (3.83,6.4):C('iron',(x,0,0),2.97,.45,'X',12)
    else:fixtures(k)
    for o,t in sv.d.bits[i:]:o['swatch']=t
    return .01

def fixtures(k):
    for s in S:
        if k=='HandJig':
            for x in (-16,16):
                for z in (105,113):C('silver',(x,54.22*s,z),1.05,1.16,'Y',6)
            for x in (-45,45):
                B('iron',(x,51.52*s,32),(4,1,17),0)
                for z in (26,38):C('silver',(x,52*s,z),.93,1.09,'Y',6)
        if k=='DieHead':
            C('iron',(0,s*20,.31),5.07,.94,'Z',12)
            B('secondary',(s*12,0,-11.12),(.5,56,1.3),0)
        if k=='ReturnRack':
            for z in (6,46,86,126):
                B('iron',(26.03,s*66,z),(1.5,6,7),0)
                C('silver',(27,s*66,z),1.13,.9,'X',6)
        if k=='ReturnBin':
            for t in S:
                for z in (16,34):
                    C('silver',(s*43,57.75*t,z),.97,.46,'Y',6)
                    C('silver',(s*57.75,t*43,z),.97,.46,'X',6)
        if k=='BenchVise':
            for x in (-9,9):
                C('iron',(x,s*17.91,30),1.1,.61,'Y',8)
                C('patina',(x,s*18.27,30),.71,.44,'Y',6)
        if k=='TestStand':
            for x in (-28,28):
                C('silver',(x,s*30.79,75),1.16,.97,'Y',6)
                B('secondary',(x,s*30.47,75),(4.6,.85,12.5),0)
        if k=='SortGate':
            for x in (20,42):C('silver',(x,2.32*s,10),.8,.3,'Y',6)

