"""Measure reimported, reflected FBX triangles. Collapse repeated relative transforms, never moving axes."""
from gn18_pose import *
from mathutils.bvhtree import BVHTree
from itertools import combinations, product
import json
def exits(i):
    if i==0:return [('Head',(172,y,z)) for y in [-12,12] for z in [-12,12]]
    if i==1:return [('Head',(82,y,0)) for y in (-15,15)]
    if i==2:return [(k,(169,y,-13)) for k in ['Head_L','Head_R'] for y in [-15,0,15]]
    return [('Barrel',([118,62,102][i-3],0,0))]
def audit(geo,out):
    reports={}
    for i,g in enumerate(groups):
        a,l,h=limits[i];selfTests={};contacts={};trees={};tested=0;poses=0;rays=0
        verts={k:v[0] for k,v in geo.items() if k.startswith(g+'_')}
        def tree(k,pts):return BVHTree.FromPolygons(pts.tolist(),geo[k][1],all_triangles=True)
        for k,v in verts.items():trees[k]=tree(k,v)
        below=1e4
        bounds=np.array([[1e5]*3,[-1e5]*3]);railMargin=10000
        def span(p):return np.array([p.min(0),p.max(0)])
        def pair(t1,t2,group):
            nonlocal tested
            k,v,r=group[t1];b,w,q=group[t2]
            off=(w-v)@r;rot=r.T@q
            key=(t1,t2,*np.round(off,4),*np.round(rot.ravel(),6))
            if key in selfTests:return
            selfTests[key]=1;tested+=1
            other=verts[b]@rot.T+off
            if (verts[k].min(0)>other.max(0)+.001).any() or (verts[k].max(0)<other.min(0)-.001).any():return
            hits=trees[k].overlap(tree(b,other))
            if not hits:return
            # Report contact positions in second part space for inspection.
            idx=np.array([geo[b][1][m] for _,m in hits])
            pt=verts[b][idx].mean(1)
            n=t1+' / '+t2
            c=contacts.setdefault(n,[0,[1e4]*3,[-1e4]*3]);c[0]+=1
            c[1]=np.minimum(c[1],pt.min(0)).tolist();c[2]=np.maximum(c[2],pt.max(0)).tolist()
        def inspect(parts,rest=False):
            nonlocal poses,railMargin,below,rays
            poses+=1
            clouds={}
            for t,(k,v,r) in parts.items():
                p=verts[k]@r.T+v;clouds[t]=p
                bounds[0]=np.minimum(bounds[0],p.min(0));bounds[1]=np.maximum(bounds[1],p.max(0))
                if i in (0,1,2) and t in ('Pod','Head','Head_L','Head_R'):
                    below=min(below,p[:,0].min())
                if i!=4:
                    # Per triangle AABB gap to the infinite Y slab. If ambiguous use BVH on a closed rail.
                    low=p.min(0);high=p.max(0)
                    gap=max(120-high[0],low[0]-136,low[2]-110,-high[2])
                    if gap<1:
                        tri=p[faces[k]]
                        sep=np.maximum.reduce([120-tri[:,:,0].max(1),tri[:,:,0].min(1)-136,tri[:,:,2].min(1)-110,-tri[:,:,2].max(1)])
                        gap=sep.min()
                    railMargin=min(railMargin,gap)
                    assert gap>0,(g,t,low,high,gap)
            for anchor,point in exits(i):
                _,origin,basis=parts[anchor]
                world=origin+basis@point;axis=basis[:,0];rays+=1
                if i==4:assert world[2]>=230
                if i<3:assert world[0]>176
                if i!=4 and world[0]<=136:
                    assert min(world[2]+(s-world[0])*axis[2]/axis[0] for s in (max(120,world[0]),136))>110
                for tag,(k,tr,b) in parts.items():
                    hit=trees[k].ray_cast(tuple(b.T@(world-tr)),tuple(b.T@axis),1000)[0]
                    assert hit is None,(g,anchor,tag,point,hit)
            for u,v in combinations(parts,2):
                if (clouds[u].min(0)>clouds[v].max(0)+.001).any() or (clouds[u].max(0)<clouds[v].min(0)-.001).any():continue
                pair(u,v,parts)
            if rest:return np.round(span(np.concatenate(list(clouds.values()))),2).tolist()
        faces={k:np.asarray(geo[k][1],dtype=int) for k in verts}
        rest=inspect(pose(i,p=h if i<3 else 0),True)
        # Extremes, neutral and the full operating sectors. Heights swept independently of groups sharing a carrier.
        for y,p in product(sorted(set([-a,0,a,*range(-a,a+1,2)])),sorted(set([l,h,0 if h>0 else h,*range(l,h+1,2)]))):
            inspect(pose(i,y,p,y2=-y))
        for d in ([*range(-120,121,1)] if i==0 else [*range(0,431,1)] if i==1 else [*range(171)] if i==5 else []):
            for y,p in [(-a,l),(0,h),(a,l)]:
                inspect(pose(i,y,p,d))
        if i>=3:
            for r in range([12,9,15][i-3]+1):
                for y,p in [(-a,l),(0,0),(a,h)]:inspect(pose(i,y,p,r=r))
        if i==3:
            for e in np.arange(0,3.1,.25):
                for p in range(l,h+1):inspect(pose(i,p=p,e=e))
        if i==0:
            # Start-to-end cable, guide envelope sampled through all 241 carriage positions.
            # P0/P3 are the ends of 20 cm vertical ferrules. Normal sections at the tips are horizontal.
            for d in range(-120,121):
                a0=np.linspace(0,1,101)[:,None]
                curve=(1-a0)**3*[-68,170,114.25]+3*(1-a0)**2*a0*[-68,170,172]+3*(1-a0)*a0**2*[-68,d,180]+a0**3*[-68,d,144.25]
                # cross section perpendicular to path in YZ
                u=a0[:,0];dy=(d-170)*6*u*(1-u);dz=3*((1-u)**2*57.75+2*(1-u)*u*8-u*u*35.75)
                b=8.65*abs(dy)/np.hypot(dy,dz)
                assert min(curve[:,2]-b)>94 and min(curve[abs(curve[:,1]-d)<20,2]-b[abs(curve[:,1]-d)<20])>124
        if i==2:
            maxside=max(abs((verts[g+'_Head_L']@ (yaw(y)@pitch(p)).T)[:,1]).max() for y in range(-32,33) for p in range(-72,-9))
            assert maxside<130
        print(g,'rest',rest,'sweep',np.round(bounds,2).tolist(),'rail',railMargin,'poses',poses,'pairs',tested,flush=True)
        for n,c in contacts.items():print(n,c[0],np.round(c[1:],2).tolist(),flush=True)
        if i<3:print('Furthest inboard on drop group',below,flush=True)
        reports[g]=dict(rays=rays,dropMinX=round(below,3) if i<3 else None,rest=rest,sweep=np.round(bounds,2).tolist(),rails=round(railMargin,3) if i!=4 else None,poses=poses,relativePairs=tested,contacts=contacts)
    (out/'gn1-fit.json').write_text(json.dumps(reports,indent=1))
    assert all(reports[g]['dropMinX']>=176 for g in groups[:3])
    assert not any(r['contacts'] for r in reports.values()),'Part contacts, see log'
