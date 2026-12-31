"""Measure reimported, reflected FBX triangles. Collapse repeated relative transforms, never moving axes."""
from gn3_pose import *
from mathutils.bvhtree import BVHTree
from itertools import combinations, product
import json
def exits(i):
    if i==0:yield 'Head',(122,0,0),(1,0,0)
    if i==1:yield 'Bale',(56,0,0),(1,0,0)
    if i==2:
        for y in [-104,0,104]:yield 'Horn',(144,y,-76),(.848048,0,-.529919)
    if i==3:yield 'Hand',(20,0,0),(1,0,0)
    if i==4:yield 'Bell',(0,50,-126),(0,0,-1)
    if i==5:yield 'Camera',(127,0,0),(1,0,0)
def audit(geo,out):
    reports={}
    for i,g in enumerate(groups):
        a,l,h=limits[i];selfTests={};contacts={};trees={};tested=0;poses=0;rays=0
        verts={k:v[0] for k,v in geo.items() if k.startswith(g+'_')}
        def tree(k,pts):return BVHTree.FromPolygons(pts.tolist(),geo[k][1],all_triangles=True)
        for k,v in verts.items():trees[k]=tree(k,v)
        below=1e4
        bounds=np.array([[1e5]*3,[-1e5]*3]);minZ=1e4;blocked=set()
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
            if t1+' / '+t2 not in contacts:
                print("Contact on",t1, np.round(verts[k][np.array([geo[k][1][m] for m,_ in hits[:4]])].mean(1),1).tolist(),flush=True)
            # Report contact positions in second part space for inspection.
            idx=np.array([geo[b][1][m] for _,m in hits])
            pt=verts[b][idx].mean(1)
            n=t1+' / '+t2
            c=contacts.setdefault(n,[0,[1e4]*3,[-1e4]*3]);c[0]+=1
            c[1]=np.minimum(c[1],pt.min(0)).tolist();c[2]=np.maximum(c[2],pt.max(0)).tolist()
        def inspect(parts,p,rest=False):
            nonlocal poses,minZ,below,rays
            poses+=1
            clouds={}
            for t,(k,v,r) in parts.items():
                p=verts[k]@r.T+v;clouds[t]=p
                bounds[0]=np.minimum(bounds[0],p.min(0));bounds[1]=np.maximum(bounds[1],p.max(0))
            for anchor,point,axis in exits(i):
                _,origin,basis=parts[anchor]
                world=origin+basis@point;axis=basis@axis;rays+=1
                if i!=1 or (parts["Skip"][2].T@(origin-parts["Skip"][1]))[0]<-62.9:minZ=min(minZ,origin[2] if i==1 else world[2])
                for tag,(k,tr,b) in parts.items():
                    if i==1:limit=25
                    elif i==4:limit=60
                    else:limit=1000
                    hit=trees[k].ray_cast(tuple(b.T@(world-tr)),tuple(b.T@axis),limit)[0]
                    if hit is not None:blocked.add(tag)
            for u,v in combinations(parts,2):
                if (clouds[u].min(0)>clouds[v].max(0)+.001).any() or (clouds[u].max(0)<clouds[v].min(0)-.001).any():continue
                pair(u,v,parts)
            if rest:return np.round(span(np.concatenate(list(clouds.values()))),2).tolist()
        rest=inspect(pose(i),0,True)
        root=next(iter(pose(i).values()))[0]
        assert abs(verts[root][:,:2]).max()<=190.01 and rest[1][2]<=440,(root,rest)
        for y,p in product(sorted(set([0,-a,a,*range(-a,a+1,2)])),range(l,h+1)):
            inspect(pose(i,y,p),p)
        if i in (0,2,3,5):
            for r in range(46 if i==5 else 360):
                inspect(pose(i,r=r),0)
        if i==1:
            for d in range(111):inspect(pose(i,d=d),0)
            for p in range(-58,1):inspect(pose(i,p=p,d=110),p)
        carry=bounds.copy()
        if i==1:
            for x in range(1,201):
                release=pose(i,p=-58,e=x)
                inspect(release,-58)
                k,tr,b=release['Bale']
                cube=verts[k]@b.T+tr
                assert cube[:,2].min()>190
                if x==200:
                    assert cube[:,0].min()>300
                    print('Bale at release +200',np.round(span(cube),2),flush=True)
            bounds=carry
        print(g,'rest',rest,'sweep',np.round(bounds,2).tolist(),'working min Z',round(minZ,2),'rays blocked',blocked,'poses',poses,'pairs',tested,flush=True)
        for n,c in contacts.items():print(n,c[0],np.round(c[1:],2).tolist(),flush=True)
        reports[g]=dict(rays=rays,blocked=sorted(blocked),workZ=round(minZ,3),rest=rest,sweep=np.round(bounds,2).tolist(),poses=poses,relativePairs=tested,contacts=contacts)
    (out/'gn3-fit.json').write_text(json.dumps(reports,indent=1))
    assert not any(r['contacts'] or r['blocked'] or r['workZ']<230 for r in reports.values()),'See log'
