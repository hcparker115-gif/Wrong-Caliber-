"""Read real FBXs, never the builders' in-memory geometry. All tests in UE cm."""
import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sv16_audit import Solid, prism, separate, verify, h, w, out, bpy, np, init16
import grab16_kit as kit
from grab16_spec import limits, loads, jaws
kit.configure()
init16()
report={}
def read(k):
    n='SV_'+k if k in limits else k
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.fbx(filepath=str(Path(w.EXPORT)/n/('SM_'+n+'.fbx')),use_image_search=False)
    o,=bpy.context.selected_objects
    assert np.allclose(o.matrix_world,np.eye(4),atol=1e-5)
    me=o.data
    me.calc_loop_triangles()
    a=Solid(k,h.points(o),np.array([p.vertices[:] for p in me.loop_triangles]))
    print(n,'bounds',a.lo.round(4),a.hi.round(4))
    if k in limits:
        verify(o,n)
        uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
        u,v=(uv[:,1]-uv[:,0]).T
        x,y=(uv[:,2]-uv[:,0]).T
        assert np.min(abs(u*y-v*x))>1e-14
        assert all(p.material_index==0 for p in me.polygons)
        report[n]=dict(tris=len(a.f),slot=me.materials[0].name,lo=a.lo.round(5).tolist(),hi=a.hi.round(5).tolist())
    return a

def pose(a,angle,sign=1):
    t=np.deg2rad(angle)
    c,s=np.cos(t),np.sin(t)
    x,y,z=a.v.T
    return Solid(a.k,np.column_stack((x*sign,(16+y*c-z*s)*sign,-112+y*s+z*c)),a.f)

def sample(a,p,v=(0,0,-1)):
    return np.array(a.tree.ray_cast(p,v)[0])

def swept(a,lo,hi):
    # Linear chord plus a second-derivative error bound for every coordinate of the circular arc.
    p,q=pose(a,lo).v,pose(a,hi).v
    err=np.linalg.norm(a.v[:,1:],axis=1)*np.deg2rad(hi-lo)**2/8
    delta=err[:,None]*[0,1,1]
    return np.minimum(p,q)-delta,np.maximum(p,q)+delta

def verify_swing(a,D):
    # Tooth faces are the only triangles to cross Y=0. Their entire X lanes must be disjoint.
    f=a.f
    closed=pose(a,0)
    tips=closed.v[f,1].min(1)<-.001
    assert tips.any()
    while True:
        expanded=np.isin(f,f[tips]).any(1)
        if (expanded==tips).all():break
        tips=expanded
    xa=closed.v[f[tips],0]
    gap=np.maximum(xa.min(1)[:,None]+xa.min(1),-xa.max(1)[:,None]-xa.max(1)).min()
    assert gap>.5,gap
    print('Tooth-to-tooth X clearance',gap)
    # During initial withdrawal, clip conceptually at Y=0. For points in Y<=0, Z<=Z-.45Y.
    # Bound this linear functional over all of each tip and the opposite near-seam triangles.
    for m in range(20):
        low,high=swept(a,m/10,(m+1)/10)
        assert low[:,1].min()>-3.051
        near=(low[f,1].min(1)<=3.051)&~tips
        ztip=(high[:,2]-.45*low[:,1])[f[tips]].max()
        zopp=low[f[near],2].min(initial=np.inf)
        assert zopp>ztip+.25,(m,ztip,zopp)
        ids=np.unique(f[~tips])
        mask=ids[low[ids,1]<.001]
        # Only the knife ends at Y=0. Those vertices have dY/dtheta = -(Z+112)>0.
        if len(mask):
            assert (closed.v[mask,1]>=-.0001).all() and (high[mask,2]<-200).all()
    # Entire stroke, conservative per-triangle bounds. Outside the first two degrees each
    # half remains on its own side. Either the X, Y or Z interval must clear the fixed head.
    maximum=-1e6
    ymin=1e6
    depth=0
    for m in range(46):
        low,high=swept(a,m,m+1)
        maximum=max(maximum,high[:,2].max())
        depth=min(depth,low[:,2].min())
        if m>=2:ymin=min(ymin,low[:,1].min())
        l=low[f].min(1)
        r=high[f].max(1)
        # Split the fixed head above and below the hose loops.
        for low_h,high_h in fixed:
            axes=np.maximum(l-high_h,low_h-r)
            assert axes.max(1).min()>.05,(m,axes.max(1).min(),l[axes.max(1).argmin()],r[axes.max(1).argmin()],low_h,high_h)
    # Evaluate true minimum Z at arc endpoints and downward-facing stationary radii.
    ang=np.arctan2(-a.v[:,1],-a.v[:,2])
    eligible=(ang>=0)&(ang<=np.deg2rad(46))
    radii=np.hypot(a.v[:,1],a.v[:,2])
    idx=np.argmax(np.where(eligible,radii,0))
    exact=min(closed.lo[2],pose(a,46).lo[2],-112-radii[idx])
    assert abs(exact+112+np.hypot(16,D))<.001 and depth<=exact+.0001
    report['SV_'+a.k].update(lowestZ=float(exact),lowestAtDegrees=float(np.rad2deg(ang[idx])))
    print('True minimum Z',exact,'at degrees',np.rad2deg(ang[idx]))
    print('Highest moving Z bound',maximum,'min Y after 2 degrees',ymin,'lowest swept bound',depth)
    assert maximum<-100 and ymin>0
    for m in range(185):
        right,left=pose(a,m/4),pose(a,m/4,-1)
        assert not right.tree.overlap(head.tree) and not left.tree.overlap(head.tree),m
        if m:assert not right.tree.overlap(left.tree),m
    return float(depth)

def seat(a,z):
    b=a.move((0,0,z+.005))
    assert not b.tree.overlap(rest.tree),(a.k,b.tree.overlap(rest.tree)[:4])
    pt=a.v[(abs(a.v[:,2]-a.lo[2])<.001)&(abs(a.v[:,0])<65)][0]+(0,0,z)
    hit=sample(rest,(*pt[:2],60))
    assert abs(hit[2]-pt[2])<.001,(a.k,hit,pt)
    print('SEAT',a.k,pt,'at pivot',z)

parts={k:read(k) for k in limits}
head,rest,hopper=[parts['Grab_'+i] for i in ('Head','Rest','Hopper')]
hook=read('BW2_Crane_Hook')
hoist=read('BW2_Crane_Head')
bridge=read('BW2_Crane_Bridge2')
assert np.allclose(rest.lo,(-78,-59,0),atol=.001) and np.allclose(rest.hi,(78,59,40.5),atol=.001)
assert np.allclose(hopper.lo,(-110,-110,0),atol=.001) and np.allclose(hopper.hi,(110,110,125),atol=.001)
assert abs(sample(hopper,(0,0,150))[2]-42)<.001
assert max(abs(head.v[:,0]))<=38 and max(abs(head.v[:,1]))<=60
for s in (-1,1):
    assert np.linalg.norm(head.v-[23.1*s,0,0],axis=1).min()<.001
    assert np.linalg.norm(head.v-[29,16*s,-112],axis=1).min()<.001
assert not head.move((0,0,25)).tree.overlap(bridge.tree)
# The rope entries intentionally seat inside the upper hoist's fairleads when payout is zero.
clash=head.move((0,0,25)).tree.overlap(hoist.tree)
if clash:
    for i,j in clash:
        points=head.v[head.f[i]]
        assert points[:,2].max()>-.01 and np.hypot(abs(points[:,0])-23.1,points[:,1]).max()<2.29
print('Fairlead contact pairs',len(clash))
seat(hook,36-hook.lo[2])
fixed=[]
for mask in (head.v[head.f,2].min(1)>-91,head.v[head.f,2].min(1)<=-91):
    v=head.v[head.f[mask]].reshape(-1,3)
    vmax=np.abs(v[:,:2]).max(0)
    fixed.append((np.r_[-vmax,v[:,2].min()],np.r_[vmax,v[:,2].max()]))
print('Head zones',fixed)
for k,(width,belly,D,H,n) in jaws.items():
    a=parts[k]
    assert abs(a.v[:,0]).max()<=width and abs(a.hi[1]+16-belly)<.2
    assert abs(a.lo[2]+D)<.001
    for s in (-1,1):
        assert np.linalg.norm(a.v-[s*29.30,0,0],axis=1).min()<.001
    knife=(abs(a.v[:,1]+16)<.001)&(abs(a.v[:,2]+D-4)<.001)
    assert knife.sum()==2 and np.ptp(a.v[knife,0])>=2*width-15
    closed=pose(a,0)
    for s in (-1,1):
        jaw=pose(a,0,s)
        seat(jaw,148+D)
        load=prism('fill',*loads[k])
        assert not ((jaw.v>load.lo)&(jaw.v<load.hi)).all(1).any()
        separate(jaw,load,.25)
        separate(head,load,.25)
    low=verify_swing(a,D)
    opened=pose(a,46)
    bottom=opened.v[opened.v[:,2].argmin()]
    point=opened.v[knife][0]
    datum=(abs(a.v[:,1]+16)<.001)&(abs(a.v[:,2]+D)<.001)
    assert datum.any()
    report['SV_'+k]['closedFloorDatumAt46YZ']=opened.v[datum][0,1:].tolist()
    print('OPEN',k,opened.lo,opened.hi,'lowest tooth',bottom,'knife',point)
    report['SV_'+k].update(openMin=opened.lo.tolist(),openMax=opened.hi.tolist(),knifeYZ=point[1:].tolist(),
                           lowestToothYZ=bottom[1:].tolist(),load=loads[k],minSweepBound=low)
(out/'SV_Grab_measurements.json').write_text(json.dumps(report,indent=2))
print('PASS GRAB 16')
