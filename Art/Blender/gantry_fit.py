"""Assembly hierarchy and mechanical checks, evaluated on imported triangles."""
from gantry_parts import *
from mathutils.bvhtree import BVHTree
from match_common import load,dest,old,shape
from itertools import combinations
from functools import lru_cache
import numpy as np
def pose(loadout='Crate',upgrade=False,fold=0,tilt=0,opening=0,pan=0,pitch=0,spin=0,blur=False,lid=0,armour=None):
    result={}
    def put(key,name,pos=(0,0,0),r=I,parent=None):
        result[key]=(name,V(pos),r,parent)
    put('Root','Frame')
    put('Bow','Nose',(97,0,81),I,'Root')
    put('Haul','WinchDrum',(0,0,99),I,'Root')
    if upgrade:put('Guard','NoseGuard',parent='Bow')
    for s in sides:
        side='L' if s>0 else 'R'
        put('Light'+side,'Lamp',(32,17*s,-6),I,'Bow')
        for t in sides:
            tag=('F' if t>0 else 'A')+side
            put('Arm'+tag,'BigDuct' if upgrade else 'Duct',(80*t,(67 if upgrade else 63)*s,89),rot('Z',0 if s>0 else 180)@rot('Y',tilt),'Root')
            hand=t*s
            put('Rotor'+tag,('BigFan' if upgrade else 'Fan')+('_R' if hand<0 else ''),r=rot('Z',spin*hand),parent='Arm'+tag)
            if blur:put('Blur'+tag,'FanBlur',r=rot('Z',spin*hand)@M.Diagonal((1.09,1.09,1)) if upgrade else rot('Z',spin*hand),parent='Arm'+tag)
            if armour if armour!=None else upgrade:
                put('Collar'+tag,'DuctArmour',r=M.Diagonal((1.09,1.09,1)) if upgrade else I,parent='Arm'+tag)
            put('Knee'+tag,'Leg',(80*t,76*s,60),rot('Z',0 if t>0 else 180)@rot('Y',fold)@M.Diagonal((1,s*t,1)),'Root')
    put('Tool',loadout,(0,0,58),I,'Root')
    if loadout=='Crate':put('Hinge','CrateLid',(-43,0,-5),rot('Y',-lid),'Tool')
    if loadout=='Survey':
        put('Azimuth','SurveyPan',(0,0,-7),rot('Z',pan),'Tool')
        put('Elevation','SurveyTilt',(0,0,-22),rot('Y',pitch),'Azimuth')
    if loadout=='Grab':
        for s in sides:
            r=rot('Z',0 if s>0 else 180)
            put('Slide'+str(s),'Slide',((24+opening*.5)*s,0,-10),r,'Tool')
            put('Jaw'+str(s),'Finger',((36+opening)*s,0,-10),r,'Tool')
    return result
def world(parts):
    out={}
    for k,(n,p,r,parent) in parts.items():
        if parent:
            _,a,b=out[parent]
            p,r=a+b@p,b@r
        out[k]=(n,p,r)
    return out
def checks(reg,root,strict):
    geo={};issues=set()
    for n,p in reg.items():
        ob=load(p.name,root)
        geo[n]=([ob.matrix_world@v.co*100 for v in ob.data.vertices],[tuple(f.vertices) for f in ob.data.polygons])
        if n=='Crate':
            labels=[f for f in ob.data.polygons if f.material_index==1]
            assert len(labels)==4 and ob.data.materials[1].name.startswith('M_DR_Crate_Label')
            for f in labels:
                for li in f.loop_indices:
                    q=ob.matrix_world@ob.data.vertices[ob.data.loops[li].vertex_index].co*100
                    u,v=ob.data.uv_layers.active.data[li].uv
                    assert abs(abs(q.x)-43.42)<.01
                    assert abs(u-(.5-np.sign(q.x)*q.y/15))<.00001 and abs(v-(.5+(q.z+25)/7))<.00001
            print('LABEL VERIFIED',len(labels),'triangles',flush=True)
        if n=='Controller':assert sum(f.material_index==1 for f in ob.data.polygons)==12
        bpy.data.objects.remove(ob,do_unlink=True)
    @lru_cache(360)
    def at(n,p,r):
        v,f=geo[n];a=M(r);t=V(p);v=[a@q+t for q in v];d=np.array(v)
        return BVHTree.FromPolygons(v,f,all_triangles=True),d.min(0),d.max(0)
    def tree(spec):
        n,p,r=spec
        return at(n,tuple(p),tuple(map(tuple,r)))
    def hit(a,b):
        ta,la,ha=tree(a);tb,lb,hb=tree(b)
        return (np.minimum(ha,hb)-np.maximum(la,lb)>.001).all() and bool(ta.overlap(tb))
    def test(a,b,how):
        if hit(a,b):
            k=(a[0],b[0])
            if k not in issues:
                n,p,r=b
                pts=np.array([p+r@geo[n][0][i] for _,j in tree(a)[0].overlap(tree(b)[0]) for i in geo[n][1][j]])
                print('CONTACT',k,how,pts.min(0).round(1),pts.max(0).round(1),flush=True)
            issues.add(k)
    def ext(assembly):
        tt=[tree(a) for a in assembly.values()]
        return np.min([x[1] for x in tt],0),np.max([x[2] for x in tt],0)
    loads=['Hook','Crate','FuelCell','Survey','Grab']
    tools=[];limits=[]
    for ld in loads:
        for u in (False,True):
            how=(ld,u);a=world(pose(ld,u))
            lo,hi=ext(a)
            count=sum(len(geo[n][1]) for n,p,r in a.values())
            print('KIT',how,count,lo.round(2),hi.round(2),(hi-lo).round(2))
            assert count<40000
            for k,l in combinations(a,2):
                n,m=a[k][0],a[l][0]
                if n in ('Frame','Nose','Grab','Crate','Survey','SurveyPan') and (m in ('Leg','Nose','NoseGuard','Lamp','WinchDrum','Finger','Slide','CrateLid','SurveyPan','SurveyTilt') or l=='Tool'):continue
                if n in ('BigDuct','Duct') and m in ('Fan','Fan_R','BigFan','BigFan_R','DuctArmour'):continue
                if n=='Slide' and m=='Finger' and k[5:]==l[3:]:continue
                test(a[k],a[l],how)
        samples=[]
        if ld=='Grab':samples=[dict(opening=j) for j in range(50)]
        if ld=='Survey':samples=[dict(pan=j,pitch=t) for j in range(0,360,15) for t in range(-25,91,5)]
        low=100;maxy=0
        for opts in samples or [{}]:
            a=world(pose(ld,**opts))
            objs={k:v for k,v in a.items() if v[0] in loads+['CrateLid','Finger','Slide','SurveyPan','SurveyTilt']}
            lo,hi=ext(objs);low=min(low,lo[2]);maxy=max(maxy,-lo[1],hi[1])
            if ld=='Grab':
                for k in ('Slide','Jaw'):
                    for l in ('Slide','Jaw'):test(a[k+'1'],a[l+'-1'],opts)
            if ld=='Survey':test(a['Tool'],a['Elevation'],opts)
        tools.append(maxy);print('PAYLOAD',ld,round(low,2),round(maxy,2));assert low>0
    miny=200;minsole=0;maxleg=0
    for f in range(83):
        a=world(pose(fold=f))
        for k,v in a.items():
            if v[0]!='Leg':continue
            _,lo,hi=tree(v)
            minsole=min(minsole,lo[2]);maxleg=max(maxleg,hi[2])
            miny=min(miny,lo[1] if lo[1]>0 else -hi[1])
            for l,b in a.items():
                if k!=l and b[0] in ('Leg','Nose','Duct','BigDuct'):test(v,b,f)
    print('GEAR Z RANGE',minsole,maxleg)
    assert minsole>-10
    print('LATERAL SEPARATION',miny,max(tools),miny-max(tools))
    assert miny>max(tools)
    for big in (False,True):
        fan='BigFan' if big else 'Fan';r=47 if big else 43
        rad=max(q.xy.length for q in geo[fan][0])
        print('BORE',fan,'gap',r*cos(pi/36)-rad)
        assert rad<r*cos(pi/36)
        for suffix,side in [('',1),('_R',-1)]:
            v,faces=geo[fan+suffix]
            coords=np.array(v);radii=np.linalg.norm(coords[:,:2],axis=1)
            assert np.max(radii)<r*cos(pi/36)
            # Bottom hub ring, independent of the deliberately asymmetric tip marking.
            hub=coords[abs(coords[:,2]+3)<.001]
            assert len(hub)==16 and np.linalg.norm(hub.mean(0)[:2])<.001
            for angle in (-7,7):
                ref=world(pose(upgrade=big,tilt=angle,blur=True))
                tag='FL' if side>0 else 'FR'
                duct=ref['Arm'+tag]
                n,p,m=duct
                fixed=tree(duct)[0]
                test(duct,ref['Blur'+tag],angle)
                for j in range(360):
                    verts=coords@np.array(m@rot('Z',side*j)).T+np.array(p)
                    spinning=BVHTree.FromPolygons(verts.tolist(),faces,all_triangles=True)
                    assert not fixed.overlap(spinning),(n,suffix,j,angle)
                print('SPIN',fan+suffix,angle,'360 poses. Hub error cm',np.linalg.norm(hub.mean(0)[:2]),flush=True)
        for angle in range(-7,8):
            a=world(pose(upgrade=big,armour=True,tilt=angle))
            limits.append(ext(a))
            for k,v in a.items():
                if not k.startswith(('Arm','Rotor','Collar')):continue
                for l in ('Root','Bow','Guard','KneeFL','KneeFR','KneeAL','KneeAR'):
                    if l in a:test(a[l],v,angle)
    pad=('Pad',V((0,0,-8)),I)
    for ld in loads:
        for opening in ([0,49] if ld=='Grab' else [0]):
            a=world(pose(ld,True,opening=opening))
            for k,v in a.items():
                if v[0]!='Leg':test(pad,v,ld)
    for f in range(83):
        a=world(pose(fold=f))
        v=a['KneeFL']
        for b in (False,True):
            for ang in (-7,0,7):
                b1=world(pose(upgrade=b,tilt=ang,armour=True))
                for q in ('ArmFL','RotorFL','CollarFL'):test(v,b1[q],(f,b,ang))
    for angle in range(-25,91):
        a=world(pose('Survey',pitch=angle))
        test(a['Azimuth'],a['Elevation'],angle)
    lo=np.min([q[0] for q in limits],0);hi=np.max([q[1] for q in limits],0)
    print('EXTREMA',lo,hi,hi-lo)
    for t,rails in enumerate(['BW_Rails_1','BW2_Rails','BW3_Rails']):
        for bulk,pad in enumerate(['City_Pad','BW2_Pad']):
            ob=load(rails,dest if (dest/rails).exists() else old)
            x=-1420-600*t-100*bulk
            rail=shape(ob)['bounds']
            deck=load(pad,dest if (dest/pad).exists() else old)
            z=420+shape(deck)['bounds'][1][2]
            gap=rail[0][0]-x-hi[0]
            print('PAD',t,bulk,'rail separation',round(gap,2),'deck top',z,'rail height from pad',round(rail[1][2]-z,2))
            assert gap>0 and lo[0]>-220 and max(-lo[1],hi[1])<322
    if strict:assert not issues,issues
    print('FIT',len(issues),'unresolved pairs',flush=True)

