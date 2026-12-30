"""Read exported triangles, UE cm. Cache common pairs under rigid rotations.
For clearance use outward swept triangle boxes. Reject uncertain pairs, never round a miss to a pass.
"""
import sys,itertools,json
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sv16_kit import *
from mathutils.bvhtree import BVHTree
from functools import cached_property
tol=.0002
def rot(ax,a):return np.array(Matrix.Rotation(rd(a),3,ax)).T
def slide(o):
    a=o.data.color_attributes.active_color
    mask=np.zeros(len(o.data.vertices),bool)
    if a:
        if a.domain=='POINT':mask[:]=[v.color[0]>.5 for v in a.data]
        else:
            for l in o.data.loops:mask[l.vertex_index]=a.data[l.index].color[0]>.5
    return mask
class Solid:
    def __init__(self,k,v,f,other=None):
        self.k=k;self.v=v;self.f=f
        self.other=v if other is None else other
        self.lo=np.minimum(v.min(0),self.other.min(0));self.hi=np.maximum(v.max(0),self.other.max(0))
    @cached_property
    def tree(self):return BVHTree.FromPolygons(self.v.tolist(),self.f.tolist(),all_triangles=True)
    @cached_property
    def boxes(self):return np.minimum(self.v,self.other)[self.f].min(1),np.maximum(self.v,self.other)[self.f].max(1)
    def move(self,p=O,yaw=0,pitch=0):
        m=rot('Y',-pitch)@rot('Z',yaw)
        return Solid(self.k,self.v@m+p,self.f,self.other@m+p)
def prism(k,p,q):
    v=np.array(list(itertools.product(*zip(p,q))),float)
    return Solid(k,v,np.array([[0,1,3],[0,3,2],[4,5,7],[4,7,6],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]))
def distance(a,b,gap=.5):
    # Broad phase, then prove an axis gap for every pair of swept triangles.
    if (np.maximum(a.lo-b.hi,b.lo-a.hi)>=gap-tol).any():return
    l,h=a.boxes;u,w=b.boxes
    m=((h>b.lo-gap+tol)&(l<b.hi+gap-tol)).all(1)
    n=((w>a.lo-gap+tol)&(u<a.hi+gap-tol)).all(1)
    if not m.any() or not n.any():return
    for ia,x,y in zip(np.flatnonzero(m),l[m],h[m]):
        z=(((u[n]<y+gap-tol)&(w[n]>x-gap+tol)).all(1))
        for ib in np.flatnonzero(n)[z]:
            aa=np.vstack((a.v[a.f[ia]],a.other[a.f[ia]]));bb=np.vstack((b.v[b.f[ib]],b.other[b.f[ib]]))
            e=np.vstack([np.diff(v[:3],axis=0) for v in [aa,bb]]+[aa[0]-aa[2],bb[0]-bb[2],np.eye(3)])
            axes=np.cross(e[:,None,:],e[None,:,:]).reshape(-1,3)
            axes=axes[np.linalg.norm(axes,axis=1)>1.e-7]
            axes/=np.linalg.norm(axes,axis=1)[:,None]
            f,g=aa@axes.T,bb@axes.T
            assert max((f.min(0)-g.max(0)).max(),(g.min(0)-f.max(0)).max())>=gap-tol,('gap',a.k,b.k,gap,aa,bb)
def separate(a,b,gap=.5):
    assert not a.tree.overlap(b.tree),('overlap',a.k,b.k)
    distance(a,b,gap)
def inside(k,v,p,q):
    assert (v.min(0)>=np.array(p)-tol).all() and (v.max(0)<=np.array(q)+tol).all(),(k,v.min(0),v.max(0),p,q)
parts={};masks={};table={}
def read():
    init16()
    for k in models+['BW_Station','BW3_Rails','UP_Gallery','UP_Gallery_Rail','UP_Gallery_End','UP_Trough','UP_Lift',
                     'UP_Ladder_Top','UP_Ladder_Mid','UP_Ladder_Low','WK_Assembly','WK_Assembly_Arm','WK_Assembly_Fore','BW_Belt100','BW_Belt100_Surface','Ammo_762']:
        n='SV_'+k if k in models else k
        bpy.ops.object.select_all(action="DESELECT")
        bpy.ops.import_scene.fbx(filepath=str(Path(w.EXPORT)/n/("SM_"+n+".fbx")),use_image_search=False)
        o,=bpy.context.selected_objects
        assert np.allclose(o.matrix_world,np.eye(4),atol=1e-5)
        v=h.points(o);o.data.calc_loop_triangles();f=np.asarray([p.vertices[:] for p in o.data.loop_triangles])
        parts[k]=Solid(k,v,f)
        if k in models:
            verify(o,n);masks[k]=slide(o)
            table[k]=dict(tris=len(f),lo=v.min(0).round(3).tolist(),hi=v.max(0).round(3).tolist(),size=np.ptp(v,axis=0).round(3).tolist())
        else:print('REF',k,v.min(0).round(3),v.max(0).round(3),flush=True)
        bpy.data.objects.remove(o,do_unlink=True)
    if '--png' in args:
        subprocess.run(['python','-B','-c','import cv2,sys,scenery_audit as s;cv2.setNumThreads(2);[s.maps(k) for k in sys.argv[1:]]',
            *['SV_'+k for k in models]],cwd=here,check=True,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.IDLE_PRIORITY_CLASS)
def local(k,l=0):
    t=kind(k);a=parts[k];p=position(k);v=a.v+p;u=v.copy()
    if t=='Barrel' and len(lengths[cell(k)])>1:
        assert masks[k].any()
        v[masks[k],0]+=l-standard[cell(k)];u=v.copy()
    if t in ('Action','Feed'):
        assert masks[k].any()
        u[masks[k],0 if t=='Action' else 2]+=(-2.5 if t=='Action' else 1.7)
    allv=np.vstack([v,u]);x,y,z=allv.T
    if t=='Frame':
        base=abs(y)<7-tol
        inside(k,allv[base],[-11,-7.5,-9],[11,7.5,-6])
        ears=(abs(y)>7.5+tol)&(abs(y)<=8.5+tol)
        inside(k,allv[ears],[-5.5,-8.5,-9],[5.5,8.5,4])
        pins=abs(y)>8.5+tol;assert np.hypot(x[pins],z[pins]).max()<=3.35+tol
    if t=='Mount':
        inside(k,allv,[-23,-23,-30],[23,23,5])
        for s,q in itertools.product(S,S):assert (np.hypot(x-16*s,y-16*q)<.01).any()
    if t=='Action':
        inside(k,allv[z<=6+tol],[-22,-7,-6],[16,7,6])
        inside(k,allv[z>6+tol],[-22,-6,6],[-6,6,15])
    if t=='Trip':inside(k,allv,[-33,-7,-6],[-22,7,6])
    if t=='Sight':
        inside(k,allv,[-5.5,-5,6],[18,5,17]);assert (z[x>=15-tol]>=9-tol).all()
    if t in ('Feed','Cool'):
        inside(k,allv*[1,1 if t=='Feed' else -1,1],[-27,7,-10],[-7,21,12])
        assert (abs(y[x<-22-tol])>=8-tol).all()
    if t=='Barrel':
        assert 24<=l<=56 and x.min()>=16-tol and abs(x.max()-16-l)<tol
        assert np.hypot(y,z).max()<=8+tol and np.hypot(y[x<16+tol],z[x<16+tol]).max()<=6+tol
    return Solid(k,v,a.f,u)
def tip(k,c,l):
    a=parts[k];v=[];f=[]
    for i,(y,z) in enumerate(ports[c]):
        v.append(a.v*(.5 if c[0]=='C' else 1)+[16+l,y,z]);f.append(a.f+len(a.v)*i)
    b=Solid(k,np.vstack(v),np.vstack(f))
    assert np.hypot(*b.v[:,1:].T).max()<= (8 if c[0]=='C' else 5)+tol and b.hi[0]<=82+tol
    assert abs(b.hi[0]-16-l-tips[k]*(.5 if c[0]=='C' else 1))<tol
    # Circumscribed radii prove clearance between repeated tips at every rotor angle.
    for a,d in itertools.combinations(ports[c],2):assert math.dist(a,d)-np.hypot(*parts[k].v[:,1:].T).max()>=.5
    return b
def sweep():
    counts=[];seen=set();stationary=set();pitches=range(-20,21)
    fixed={k:local(k) for k in models if kind(k) in sockets and kind(k)!='Barrel'}
    mate={frozenset(s.split()) for s in ['Frame Action','Trip Action','Sight Action','Feed Action','Cool Action','Barrel Action','End Barrel']}
    # The entire spinning C2 bank and all repeated inserts remain inside this square
    # prism at every roll angle. Prove the stronger bound against neighbours and yoke.
    rotor=prism('360 degree bank',(16,-8,-8),(59,8,8))
    for k,b in fixed.items():
        if kind(k)=='Action':continue
        if kind(k)=='Mount':
            for pitch in pitches:separate(b,rotor.move(pitch=pitch),.5+60*rd(.5))
        else:separate(rotor,b)
    print('PASS 360 degree carrier',flush=True)
    for c in titles:
        for l in lengths[c]:
            a=fixed.copy();bk='762_'+c+'_Barrel';a[bk]=local(bk,l)
            for k in options['End']:a[k]=tip(k,c,l)
            keys16=['Frame','762_'+c+'_Action',bk]+sum(list(options.values()),[])
            def key16(k):return (k,c,l) if kind(k) in ('Barrel','End') else (k,)
            for k,m in itertools.combinations(keys16,2):
                t,r=kind(k),kind(m)
                if t==r:continue
                key=(key16(k),key16(m))
                if key in seen:continue
                seen.add(key)
                if 'Mount' in (t,r):
                    base,other=(a[k],a[m]) if t=='Mount' else (a[m],a[k])
                    for pitch in pitches:
                        b=other.move(pitch=pitch)
                        if other.k=='Frame':
                            # Only the projecting pin is inside the bearing. The cheeks end at
                            # ?8.5 cm, while each fork starts outboard of them for the full arc.
                            top=base.v[base.v[:,2]>-13]
                            assert (abs(top[:,1])>8.5).all()
                            assert np.hypot(*other.v[:,::2].T).max()<15
                            assert b.lo[2]>-13
                            for i,j in base.tree.overlap(b.tree):
                                q=b.v[b.f[j]]
                                assert np.hypot(q[:,0],q[:,2]).max()<3.351 and abs(q[:,1]).min()>6.99
                        else:
                            pad=np.hypot(*np.vstack([other.v,other.other])[:,::2].T).max()*rd(.5)
                            separate(base,b,.5+pad)
                    stationary.add(key)
                elif frozenset((t,r)) not in mate:separate(a[k],a[m])
                else:
                    # True mating planes may touch, but no surface penetrates the adjoining volume.
                    A,B=a[k],a[m]
                    if 'Frame' in (t,r):
                        act=A if t=='Action' else B
                        assert act.lo[2]>=-6-tol and abs(act.v[:,1]).max()<=7+tol
                    else:
                        distance(A,B,0)
            for fit in itertools.product(range(3),repeat=6):
                names=items(c,fit)
                assert all((key16(k),key16(m)) in seen for k,m in itertools.combinations(names,2))
                counts.append(sum(len(a[k].f) for k in names))
            print('PASS',c,l,len(counts),flush=True)
    assert len(counts)==10206
    print('COMBINATIONS',len(counts),len(counts)*41,'pair classes',len(seen),'mount sweeps',len(stationary),'tris',min(counts),max(counts),flush=True)
    return min(counts),max(counts)
if __name__=='__main__':
    for m in args:
        if m in models:build(m)
    read()
    from sv16_site import sites
    if '--site' not in args:sweep()
    if '--fit' not in args:sites(parts,prism,rot,separate)
    (out/'SV_measurements.json').write_text(json.dumps(table,indent=2))
