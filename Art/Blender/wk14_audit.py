"""Readback only. All probes and rigid transforms in UE cm."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wk14_kit import *
from mathutils.bvhtree import BVHTree

def audit():
    init()
    pts={}
    faces={}
    total=0
    for k in list(limits)+['BW_Belt100','BW_Belt100_Surface','GS_Chute']:
        n='WK_'+k if k in limits else k
        o=h.load(n)
        assert np.allclose(o.matrix_world,np.eye(4),atol=1e-5)
        if k in limits:
            total+=verify(o,n)
            assert len(list((Path(w.EXPORT)/n).glob('T_*.png')))==4
        pts[k]=h.points(o)
        faces[k]=np.array([p.vertices[:] for p in o.data.polygons])
    print('Unique',total,'installed',total+2*sum(len(faces[k]) for k in ['Press_Ram','Press_Wheel']))
    for k,r in [('Press',[440,200]),('Assembly',[190,190])]:
        v=np.vstack((pts[k],pts[k+'_Lens']))
        assert (np.abs(v[:,:2])<=np.array(r)+.001).all() and v[:,2].max()<=560 and v[:,2].min()>=-.001
    def tree(k,v=None):
        return BVHTree.FromPolygons((pts[k] if v is None else v).tolist(),faces[k].tolist(),all_triangles=True)
    hall=tree('Press')
    shop=tree('Assembly')
    failures=set()
    def probe(label,k,vs,base,other,accept=lambda p:False):
        contacts=base.overlap(tree(k,vs))
        for a,b in contacts:
            p=vs[faces[k][b]]
            if accept(p):continue
            if label not in failures:
                print('CONTACT',label,'at',p.mean(0).round(2),'fixed triangle',pts[other][faces[other][a]].round(2),flush=True)
                failures.add(label)
            break
    for s in S:
        for y in range(-54,55,2):
            for z in range(1,94 if s<0 else 98,2):
                assert not hall.ray_cast((s*441,y,z),(-s,0,0),60.98)[0],(s,y,z)
        for k in ('BW_Belt100','BW_Belt100_Surface'):
            probe(k+str(s),k,pts[k]+[430.02*s,0,0],hall,'Press')
        hit=hall.ray_cast((s*379.99,0,85),(0,0,-1),60)[0]
        assert hit and abs(hit.z-44)<.02,hit
    print('Ports and matching sections',flush=True)
    for x in range(-60,61,3):
        for y in range(-60,61,3):
            hit=shop.ray_cast((x,y,230),(0,0,-1),137)[0]
            assert hit and abs(hit.z-95)<.01,(x,y,hit)
    print('Bench: 1681 top probes',flush=True)
    def rot(axis,a):
        return np.array(Matrix.Rotation(rd(a),3,axis)).T
    for x in stations:
        for z in range(61):
            v=pts['Press_Ram']+[x,56,230-z]
            # At full stroke the die sits exactly on the anvil.
            probe('ram','Press_Ram',v,hall,'Press',lambda p:z==60 and p[:,2].min()<84.001)
        for a in range(0,360,5):
            v=pts['Press_Wheel']@rot('Y',a)+[x,151,263]
            probe('wheel','Press_Wheel',v,hall,'Press',lambda p:np.linalg.norm(p.mean(0)[[0,2]]-[x,263])<26)
    v=pts['Pocket']
    print('Pocket and wheel radii',np.linalg.norm(v[:,1:],axis=1).max(),np.linalg.norm(pts['Press_Wheel'][:,[0,2]],axis=1).max())
    for a in range(0,360,2):
        v=pts['Pocket']@rot('X',a)+[-405,0,190]
        probe('pocket','Pocket',v,hall,'Press',lambda p:np.linalg.norm(p.mean(0)[1:]-[0,190])<20)
    for yaw in range(10,51,2):
        arm=rot('Z',yaw)
        shoulder=np.array([-79,-94,260])
        elbow=np.array([126,0,0])@arm+shoulder
        v=pts['Assembly_Arm']@arm+shoulder
        probe('arm','Assembly_Arm',v,shop,'Assembly',lambda p:p[:,2].min()<241.01 and np.linalg.norm(p.mean(0)[:2]-shoulder[:2])<25)
        for pitch in range(-18,19,3):
            v=pts['Assembly_Fore']@rot('Y',-pitch)@arm+elbow
            probe('fore','Assembly_Fore',v,shop,'Assembly')
    print('Sweeps complete',failures,flush=True)
    assert not failures
    if '--png' in args:
        subprocess.run(['python','-B','-c',
          'import cv2,sys,scenery_audit as s;cv2.setNumThreads(2);[s.maps(k) for k in sys.argv[1:]]',
          *['WK_'+k for k in limits]],cwd=here,check=True,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
        print('52 images decoded and verified',flush=True)
if __name__=='__main__':audit()
