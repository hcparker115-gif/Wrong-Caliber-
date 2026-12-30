"""Independent checks on the FBXs and their gate-space articulation in UE cm."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from gate13 import *
from mathutils.bvhtree import BVHTree

def tree(v,f):
    return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def audit():
    init();total=0
    for s,n in [(0,PIERS),*LEAVES.items()]:
        a=h.load(n);v=h.points(a);m=a.data
        f=np.array([p.vertices[:] for p in m.polygons]);total+=len(f)
        assert np.allclose(a.matrix_world,np.eye(4),atol=1.e-5)
        assert np.isfinite(v).all() and len(m.uv_layers)==len(m.materials)==1
        _,idx=np.unique(v.round(3),axis=0,return_inverse=True)
        tri=np.sort(idx.reshape(-1)[f],axis=1)
        repeated=len(f)-len(np.unique(tri,axis=0))
        print('READBACK',n,len(f),v.min(0).round(3),v.max(0).round(3),'duplicates',repeated,flush=True)
        if repeated:
            unique,inv,count=np.unique(tri,axis=0,return_inverse=True,return_counts=True)
            print('DUPLICATE',v[f[count[inv.reshape(-1)]>1]],flush=True)
        assert not repeated
        t=v[f]
        if s==0:
            assert ((np.max(t[:,:,1],axis=1)<=-2799.99)|(np.min(t[:,:,1],axis=1)>=2799.99)).all()
            fixed=tree(v,f);fixed_tri=t
            assert np.allclose(v.min(0),[-400,-3280,0],atol=.002)
            assert np.allclose(v.max(0),[400,3280,1387],atol=.002)
            # Bound the stationary casting in the YZ plane about its own pin.
            # Low masonry stops below even the outer hub. The rubber stop and
            # outboard motor must clear the hub radius. The higher cheeks are
            # beyond the shaft ends along X, so neither needs an angle sample.
            top=t[t[:,:,2].max(1)>1047.01]
            lateral=np.min(abs(top[:,:,0]+56),axis=1)
            dy=abs(top[:,:,1])-PIVOT
            assert (np.hypot(dy,top[:,:,2]-ZPIN)<400).all()
            assert ((lateral>190.6)|(dy.min(1)>45.1)).all()
            assert ((lateral>183)|(top[:,:,2].max(1)<1080.01)).all()
            upper=t[t[:,:,2].max(1)>1100.01]
            assert (np.abs(abs(upper[:,:,1])-3040)<=200.01).all()
            assert (np.abs(np.abs(upper[:,:,0]+56)-230)<=75.01).all()
            assert (np.ptp(upper[:,:,0],axis=1)<150).all()
            continue
        uv=np.asarray([l.uv[:] for l in m.uv_layers.active.data]).reshape(-1,3,2)
        wide=((uv[:,:,1]<.2)&(uv[:,:,0]>.2)).all(1)
        for side in S:
            mask=wide & (side*(t[:,:,0].mean(1)+56)>206.30) & (np.ptp(t[:,:,0],axis=1)<.002)
            u=uv[mask].reshape(-1,2)*2048
            print('HALF SIGN',n,side,u.min(0),u.max(0),flush=True)
            assert np.allclose(np.ptp(u,axis=0),[803,376.832],atol=.01)
            assert abs(u[:,0].min()-(1229 if side*s>0 else 426))<.01
        assert np.allclose((v[:,1]*s).min(),-45,atol=.002)
        assert np.allclose((v[:,1]*s).max(),2960,atol=.002)
        # Continuous 0..90 degree envelope. The rotating shaft and bosses
        # stay in a 45 cm disc. Elsewhere z' = z*cos(a) + inward*sin(a)
        # stays above -20 until the heel meets the stops at exactly 90.
        inward=t[:,:,1]*s
        radius=np.hypot(inward,t[:,:,2])
        reach=np.max(abs(t[:,:,0]+56),axis=1)
        hub=(radius.max(1)<=45.01)&(reach<=190.51)
        assert ((inward.min(1)[~hub]>=-20.01)&(t[:,:,2].min(1)[~hub]>=-.01)).all()
        assert ((reach<=183)|hub|(inward.min(1)>400)).all()
        assert (reach<=244.01).all() and t[:,:,2].max()<500.01
        def turn(deg):
            # FRotator Roll about X sends +Y toward -Z at positive angles.
            angle=-s*rd(deg);c=cos(angle);q=sin(angle)
            r=v.copy()
            r[:,1]=-s*PIVOT+c*v[:,1]+q*v[:,2]
            r[:,2]=ZPIN-q*v[:,1]+c*v[:,2]
            return r
        for deg in [*range(90),89.9,89.99,90,90.1]:
            r=turn(deg);tt=r[f];side=-s*tt[:,:,1]
            assert side.min()>-.002,(deg,side.min())
            # A full chord triangle can straddle the edge of the portal. Clip its
            # low edge against the vertical plane instead of testing the whole AABB.
            near=side<2799.99
            assert (tt[:,:,2][near]>=1099.99).all(),deg
            for j in range(3):
                a0=side[:,j];a1=side[:,j-1]
                cross=(a0<2800)!=(a1<2800)
                u=(2800-a0[cross])/(a1[cross]-a0[cross])
                assert ((1-u)*tt[cross,j,2]+u*tt[cross,j-1,2]>=1099.99).all(),deg
            if deg in (0,39,78,90):
                print('ANGLE',deg,'nearest Y',side.min(),'peak',r[:,2].max(),flush=True)
            if deg==78:assert side.min()>1700
            overlaps=fixed.overlap(tree(r,f))
            if deg<90 and overlaps:
                for i,j in overlaps[:3]:print('CLASH',deg,fixed_tri[i],tt[j],flush=True)
                raise AssertionError(len(overlaps))
            if deg==90.1:assert overlaps,'Stop missed'
        print('Clear until 90 deg. Stop engagement at 90.1 deg',len(overlaps),flush=True)
    assert total<=30000
    print('GATE PASS',total,flush=True)
if __name__=='__main__':audit()

