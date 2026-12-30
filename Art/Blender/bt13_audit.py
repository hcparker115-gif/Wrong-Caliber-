"""Independent readback. No objects from the modelling scene. UE cm in all reports."""
import sys,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bt13_kit import *
from mathutils.bvhtree import BVHTree

def audit():
    init();obs={};points={};total=0
    for k in limits:
        n='BT_'+k
        o=obs[k]=h.load(n);total+=verify(o,n);points[k]=h.points(o)
        assert np.allclose(o.matrix_world,np.eye(4),atol=1e-5)
        assert len(list((Path(w.EXPORT)/n).glob('T_'+n+'_*.png')))==4
    print('UNIQUE',len(obs),total,flush=True)
    def tree(k,v=None):
        if v is None:v=points[k]
        return BVHTree.FromPolygons(v.tolist(),[p.vertices[:] for p in obs[k].data.polygons],all_triangles=True)
    # Nested tracks have non-overlapping X intervals for every possible extension.
    parts=[points['Ladder_'+k] for k in ('Top','Mid','Low')]
    for a,b in zip(parts,parts[1:]):assert a[:,0].min()-b[:,0].max()>1.6
    assert abs(parts[-1][:,2].min()-194)<.001
    for v in parts:
        assert v[:,1].min()+106>55 and v[:,1].max()+106<156
    assert sum(len(obs['Ladder_'+k].data.polygons) for k in ('Top','Mid','Low'))<3000
    # Reimported aisle and footwell must go all the way down to the real cabin floor.
    cabin=tree('Wheelhouse')
    for x,y in [(33,0),(74,45),(-64,3),(-30,75)]:
        foot=cabin.ray_cast((x,y,692),(0,0,-1),90)[0]
        assert foot and abs(foot.z-621)<.01,(x,y,foot)
    # Test through the rectangular ladder notch and at the foot of every rail run.
    floor=tree('Tower')
    for y in range(60,155,5):
        for x in range(-283,-204,5):assert floor.ray_cast((x,y,321),(0,0,-1),24)[0] is None,(x,y)
    n=0
    for x in range(-280,282,5):
        for y in range(-240,242,5):
            if -104<=x<=170 and -133<=y<=133:continue
            if x<=-202 and 47<=y<=161:continue
            hit=floor.ray_cast((x,y,321),(0,0,-1),3)[0]
            assert hit and abs(hit.z-320)<.3,(x,y,hit)
            n+=1
    for x,y in [(286,0),(-286,-155),(-286,190),(84,-246),(-103,246),(-229,52),(-229,160)]:
        hit=floor.ray_cast((x,y,432),(0,0,-1),10)[0]
        assert hit and abs(hit.z-430)<.01
    print('FLOOR',n,'samples at 5 cm, 7 rails, notch and three nested tracks OK',flush=True)
    # A cylindrical envelope proves the full continuous dish sweep, including feed and rear ribs.
    dish=points['Dish'];mast=points['Mast'];sweep=np.hypot(*dish[:,:2].T).max()
    print('DISH radius',sweep,'bearing',dish[:,2].min(),flush=True)
    assert sweep<116 and dish[:,2].min()>599.4
    faces=mast[np.array([p.vertices[:] for p in obs['Mast'].data.polygons])]
    high=faces[faces[:,:,2].max(1)>599.35]
    assert (abs(high[:,:,1]).min(1)>sweep).all()
    assert points['Flag'][:,2].max()+581<dish[:,2].min()
    # Lamp bottom journal intentionally seats on the top of the fixed pin.
    body=tree('Wheelhouse');base=points['Lamp'];v=base[base[:,2]>-24]
    print('LAMP max radius',np.linalg.norm(base,axis=1).max(),flush=True)
    for s in S:
        for yaw in range(-90,91,10):
            for pitch in range(-30,46,5):
                rot=Matrix.Rotation(rd(yaw),3,'Z')@Matrix.Rotation(-rd(pitch),3,'Y')
                world=base@np.asarray(rot).T+[190,s*187,951]
                hit=body.overlap(tree('Lamp',world))
                if hit:
                    pairs=np.array([obs['Wheelhouse'].data.polygons[p].vertices[:] for p,q in hit])
                    contact=points['Wheelhouse'][pairs]
                    assert (contact[:,:,2].min(1)>909).all(),(yaw,pitch,contact[:2])
    print('LAMP sampled yaw +/-90 and pitch -30..45 OK',flush=True)
    if '--png' in args:
        subprocess.run(['python','-B',str(here/'scenery_audit.py'),'--png',*['BT_'+k for k in limits]],check=True,
            creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
if __name__=='__main__':
    for name in args:
        if name in limits:build(name)
    audit()
