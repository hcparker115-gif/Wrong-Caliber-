"""Fresh FBX readback, mesh and interface checks. All calculations here are UE cm."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from up15_kit import *
from up15_models import seats
from mathutils.bvhtree import BVHTree
from up15_review import bucket
bt.limits=limits
def rot(axis,a):return np.array(Matrix.Rotation(rd(a),3,axis)).T
pts={}
faces={}
def tree(k,pos=O,yaw=0,pitch=0):
    v=pts[k]@rot('Y',-pitch)@rot('Z',yaw)+pos
    return BVHTree.FromPolygons(v.tolist(),faces[k].tolist(),all_triangles=True)
def empty(t,p,q):
    hit=t.ray_cast(p,V(q)-V(p),(V(q)-V(p)).length)[0]
    assert hit is None,(p,q,hit)
def read():
    init()
    total=0
    for k in list(limits)+'BW3_Rails BW_Station BW2_Lift_Bucket BW2_Edge2_100 BW2_Pad BW_Tub BW_Ramp_4 BW_Crate'.split():
        n='UP_'+k if k in limits else k
        o=h.load(n)
        assert np.allclose(o.matrix_world,np.eye(4),atol=1e-5)
        if k in limits:
            total+=verify(o,n)
            path=Path(w.EXPORT)/n
            assert {p.name for p in path.iterdir()}=={'SM_'+n+'.fbx'}|{'T_'+n+'_'+c+'.png' for c in ['BaseColor','Roughness','Metallic','Normal']}
        pts[k]=h.points(o)
        faces[k]=np.asarray([p.vertices[:] for p in o.data.polygons])
    print('TOTAL',total,flush=True)
    for k in ('Bench','Planter','PostBox'):
        assert (abs(pts[k][:,:2])<=[80.001,30.001]).all()
    assert sum(len(faces['Ladder_'+s]) for s in ('Top','Mid','Low'))<=2000
    assert len(faces['Cradle'])+2*len(faces['Davit'])<=8000
    assert len(faces['StreetLamp'])+len(faces['StreetLamp_Lens'])<=2000
def gallery():
    gallery=tree('Gallery')
    rail=tree('Gallery_Rail')
    tr=tree('Trough')
    side=tree('BW3_Rails',(0,-1500,-420))
    for x in range(-449,450,5):
        for y in range(-94,95,5):
            if abs(x)<50 and y<-6:empty(gallery,(x,y,335),(x,y,320))
            else:
                hit=gallery.ray_cast((x,y,335),(0,0,-1),7)[0]
                assert hit and 329.99<=hit.z<332,(x,y,hit)
    for x in range(-49,50,2):
        for z in range(332,441,3):empty(rail,(x,-100,z),(x,3,z))
    print('PASS gallery deck and 100 cm opening',flush=True)
    for k in ('Gallery','Gallery_Rail','Trough','Lift','Ladder_Top','Ladder_Mid','Ladder_Low'):
        if k=='Lift':v=pts[k]+[200,-200,0]
        elif k.startswith('Ladder'):v=pts[k]@rot('Z',90)+[0,-18,0]
        else:v=pts[k]
        low=v[ v[:,2]<299.999 ]
        if len(low):assert ((low[:,1]<-145)|(low[:,1]>-55)).all(),k
    for y in range(-145,-54,2):
        for z in range(1,301,3):empty(gallery,(-451,y,z),(451,y,z))
    for i,k in enumerate(('Top','Mid','Low')):
        v=pts['Ladder_'+k]
        if i:assert v[:,0].max()<pts['Ladder_'+('Top','Mid')[i-1]][:,0].min()
        assert abs(v[:,2].min()-204)<.001 and abs(v[:,2].max()-330)<.001
        for dz in range(0,i*102+1,2):
            ladder=tree('Ladder_'+k,(0,-18,-dz),90)
            if i:assert not ladder.overlap(gallery)
            assert not ladder.overlap(rail) and not ladder.overlap(tr)
    print('PASS 90 cm lower walk through 300 high, ladder tracks and travel',flush=True)
    for y in (25,35):
        for x in (-220,220):
            for pitch in range(-20,21):
                for yaw in range(-50,51,2):
                    p=V((x,y,185))
                    q=p+V((sin(rd(yaw)),cos(rd(yaw)),math.tan(rd(pitch))))*160
                    empty(gallery,p,q)
                    if abs(yaw)>44:continue # old armoured BW3 rail limits oblique downward fire
                    for cx in (-1350,-450,450,1350):
                        empty(side,p+V((cx,0,0)),q+V((cx,0,0)))
    for x in seats:
        station=tree('BW_Station',(x,25,331),90)
        assert not station.overlap(rail),x
        # Allow contact at the seat plane, but no hardware through the foot.
        for _,face in station.overlap(gallery):
            assert pts['Gallery'][faces['Gallery'][face],2].max()<=331.001,(x,face)
        for pitch in range(-20,21):
            empty(rail,(x,25,516),(x,121,516+96*math.tan(rd(pitch))))
    print('PASS gun rays and upper station fit',flush=True)
    lift=tree('Lift')
    for x in (-100,100):assert not lift.overlap(tree('BW2_Edge2_100',(x,0,0)))
    assert not lift.overlap(tree('Trough',(200,200,0)))
    # BW2 axles and drive chains engage. Check the carried body against all other parts.
    low=1e5;high=-1
    for j in range(560):
        p,a=bucket((752+48*pi)*j/560)
        v=pts['BW2_Lift_Bucket']@rot('Y',-math.degrees(a))+p
        low=min(low,v[:,2].min());high=max(high,v[:,2].max())
        scoop=tree('BW2_Lift_Bucket',p,0,math.degrees(a))
        for l,m in lift.overlap(scoop):
            f=v[faces['BW2_Lift_Bucket'][m]]
            g=pts['Lift'][faces['Lift'][l]]
            if np.max(abs(f[:,1]))>=27.0 and np.min(abs(g[:,1]))>=26.9:continue
            raise AssertionError(('scoop',j,g,f))
    print('PASS belt interfaces, bucket sweep',low,high,flush=True)
def stern():
    cradle=tree('Cradle')
    fixed=[tree('BW2_Pad',(-2720,0,420)),tree('BW_Tub',(-2359,-1559,420),-135),
           tree('BW_Ramp_4',(-2400,0,92),0,-math.degrees(math.asin(92/580)))]
    parked=[]
    for k,y,z in [('Train_Loco',-658,385),('Train_Lens',-658,385),('Train_Wagon',-966,385),
                  ('Train_Wagon',-1266,385),('Train_Claw',-1351,459)]:
        parked.append(tree(k,(-2750,y,z),90))
        v=pts[k]@rot('Z',90)+[-2750,y,z]
        assert v[:,1].max()<=-480 and v[:,1].min()>=-1450 and v[:,0].max()<-2400
    for other in fixed:
        for t in parked+[cradle]:assert not t.overlap(other)
    for y in (-816,-1116):
        for pitch in range(36):
            arm=tree('Davit',(-2510,y,385),0,pitch)
            for t in fixed+(parked if pitch<=15 else []):assert not arm.overlap(t),(y,pitch)
            for f,g in arm.overlap(cradle):
                p=pts['Cradle'][faces['Cradle'][g]].mean(0)
                assert np.linalg.norm(p[::2]-[-2510,385])<56,(p,pitch)
    print('PASS stern, pad, tub, ramp, davit pitch',flush=True)
    wagon=tree('Train_Wagon')
    for x in (-57,50):assert not tree('BW_Crate',(x,0,74.1)).overlap(wagon)
    for yaw in range(-14,15):
        assert not tree('Train_Claw',(-85,0,74.1),yaw).overlap(wagon),yaw
    print('PASS crate bay and claw swing',flush=True)
if __name__=='__main__':
    read()
    failures=[]
    for fn in (gallery,stern):
        try:fn()
        except AssertionError as exc:
            import traceback
            traceback.print_exc()
            failures.append(fn.__name__)
    assert not failures,failures
    if '--png' in args:
        subprocess.run(['python','-B','-c','import cv2,sys,scenery_audit as s;cv2.setNumThreads(2);[s.maps(k) for k in sys.argv[1:]]',
          *['UP_'+k for k in limits]],cwd=here,check=True,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
        print('PASS 84 maps',flush=True)
