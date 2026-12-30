"""Mounted, readback-only mechanical checks. All transforms are in Blender metres."""
import os,sys
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from match_batch2 import *
from itertools import product,combinations
from mathutils.bvhtree import BVHTree
report={}
def pair(n):
    clear();return load(n,old),load(n,dest)
def get(o):
    return [o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons]
def tree(model,z=0):
    vs,fs=model
    return BVHTree.FromPolygons([V((v.x,v.y,v.z+z)) for v in vs],fs,all_triangles=True)
def ray(o,x,y,z,d):
    hit,p,*_=o.ray_cast((x,y,z),(0,0,-1),distance=d)
    return p.z if hit else -99
def floor(n,l,w,h,hatch=None):
    a,b=pair(n);lost=filled=common=0;delta=0
    for x in np.arange(-l+.025,l,.05):
        for y in np.arange(-w+.025,w,.05):
            za,zb=[ray(o,x,y,h+.045,.09) for o in (a,b)]
            if za<-90:filled+=zb>-90
            elif zb<-90:lost+=1
            else:common+=1;delta=max(delta,abs(za-zb))
    hatchRays=0
    if hatch:
        for x,y in product(np.linspace(-.53,.53,25),repeat=2):
            assert abs(ray(a,hatch+x,y,5,5)-ray(b,hatch+x,y,5,5))<.001,(n,x,y)
            hatchRays+=1
    report[n]=dict(common=common,lost=lost,filled=filled,maxDeltaMM=round(delta*1000,4),hatchRays=hatchRays)
    print('FLOOR',n,report[n],flush=True)
    assert not lost and delta<.03
def spans(o,l,w):
    v,f=get(o);tri=np.array(v)[np.array(f)]
    rows=[]
    for axis,y in [(0,w),(0,-w),(1,l),(1,-l)]:
        t=tri[np.abs(tri[:,:,1-axis]-y).max(1)<.14]
        t=t[(t[:,:,2].max(1)>5.28)&(np.ptp(t[:,:,axis],axis=1)>.15)]
        intervals=sorted(zip(t[:,:,axis].min(1),t[:,:,axis].max(1)))
        merged=[]
        for lo,hi in intervals:
            if not merged or lo>merged[-1][1]+.0001:merged.append([lo,hi])
            else:merged[-1][1]=max(hi,merged[-1][1])
        rows.append(np.round(np.array(merged)*100,2).tolist())
    return rows
def ribbon(n):
    a,b=pair(n);skin=load(n+'_Surface',old)
    verts,fs=get(skin);samples=0;hits=0
    for ids in fs:
        u,v,w=[verts[i] for i in ids]
        for i in range(1,10):
            for j in range(1,11-i):
                p=u+(v-u)*i/11+(w-u)*j/11
                samples+=1
                z=ray(b,p.x,p.y,p.z+.16,.18)
                if z>p.z+.0002 and z>ray(a,p.x,p.y,p.z+.16,.18)+.0002:hits+=1
    report[n]=dict(treadSamples=samples,newIntrusions=hits)
    print('TREAD',n,report[n],flush=True);assert not hits,n
def ladder_run(prefix,base,slide):
    clear();counts=[]
    for directory in (old,dest):
        models=[get(load(prefix+'_Ladder_'+k,directory)) for k in ('Top','Mid','Low')]
        # Exact gate section is 5 cm. Show separation on X or Z for the entire 0..84 degree rotation.
        if prefix=='BW':assert min(v.x for vs,_ in models for v in vs)>-.10+.025
        else:assert max(v.z for vs,_ in models for v in vs)<base+.58-.025*math.sqrt(2)
        contacts=[set() for _ in range(3)]
        top=tree(models[0])
        for i in range(101):
            e=i/100
            trees=[top,tree(models[1],-slide[0]*e),tree(models[2],-slide[1]*e)]
            for j,(a,b) in enumerate(combinations(trees,2)):
                if a.overlap(b):contacts[j].add(i)
        counts.append(contacts)
    new=[sorted(b-a) for a,b in zip(*counts)]
    report[prefix+'_Ladder']=dict(poses=101,slideCM=np.round(np.array(slide)*100).astype(int).tolist(),
        gateSweepDegrees=84,sourceContacts=list(map(len,counts[0])),refitContacts=list(map(len,counts[1])),newContactPoses=new)
    print('SLIDE',prefix,report[prefix+'_Ladder'],flush=True);assert not any(new),prefix
def machines():
    a,b=pair('BW_Picker_Head');distances=[]
    for o in (a,b):
        vs,_=get(o)
        distances.append([round(100*(min(v.z for v in vs)+1.01-.15*sin(i*pi/100)-.44),4) for i in range(101)])
    assert distances[0]==distances[1] and min(distances[1])>0
    report['BW_Picker_Head']=dict(poses=101,minTreadGapCM=min(distances[1]))
    a,b=pair('Courier_Fan')
    for o in (a,b):
        vs,_=get(o);r=max(math.hypot(v.x,v.y) for v in vs)
        assert r<.63 and 1.12+min(v.z for v in vs)>1.045
    report['Courier_Fan']=dict(minThroatGapCM=round((.63-r)*100,3),hubGapCM=round((1.12+min(v.z for v in vs)-1.045)*100,3))
    a,b=pair('City_Depot')
    for x,y in product(np.linspace(1.066,2.134,23),np.linspace(-1.28,1.28,51)):
        for o in (a,b):assert abs(ray(o,x,y,1.165,.6)-.70)<.001,(x,y)
    report['City_Depot']=dict(hopperRays=1173,bedCM=70)
    a,b=pair('BW_Dock');lever=get(load('BW_Dock_Lever',old));tests=[]
    for o in (a,b):
        dock=tree(get(o));motion=[]
        for i in range(56):
            vs,fs=lever;rot=Matrix.Rotation(math.radians(i),3,'Y')
            # Exclude the shared hub seated in the dock. Test the exposed handle.
            outer=[f for f in fs if min(vs[j].z for j in f)>.12]
            exposed=tree(([rot@p+V((0,-.55,.96)) for p in vs],outer))
            if exposed.overlap(dock):motion.append(i)
        tests.append(motion)
    report['BW_Dock']=dict(poses=56,sourceContacts=tests[0],refitContacts=tests[1]);assert not set(tests[1])-set(tests[0])
def check():
    for n,l,w,h in [('BW_Hull',12,8,-10.4),('BW2_Hull',18,10,-16.4),('BW3_Hull',24,16,-22.4)]:
        floor(n,l,w,4.2,h)
    floor('BW2_Section',6,2,.78);floor('City_Pad',3.3,2.2,.075)
    for n,l,w in [('BW_Rails_3',11.89,7.884),('BW_Rails_4',11.89,7.884),('BW2_Rails',17.89,9.884),('BW3_Rails',23.89,15.884)]:
        a,b=pair(n);before,after=[spans(o,l,w) for o in (a,b)]
        print('RAIL',n,before,after,flush=True)
        assert before==after,n
        report[n]=dict(runExtentsCM=after)
    for n in review:
        if n.endswith('_Surface'):ribbon(n[:-8])
    for p,z,s in [('BW',0,(1.37,2.75)),('BT',3.2,(.97,1.94)),('UP',3.3,(1.02,2.04))]:ladder_run(p,z,s)
    machines()
    (proof/'batch2_clearance.json').write_text(json.dumps(report,indent=2))
    print('CLEARANCE PASS',flush=True)
check()
