"""Measure reimported, reflected FBX triangles. Collapse repeated relative transforms, never moving axes."""
from gn2_pose import *
from mathutils.bvhtree import BVHTree
from itertools import combinations, product
import json
def exits(i,p):
    if i==0:yield 'Lamp',(74,0,0),(1,0,0)
    if i==1:
        for x,a in [(156,-.416),(197,.145)]:
            for y in range(-84,85,14):
                slope=a+.00115*abs(y) if x==156 else a
                axis=np.array([slope,0,-1])/hypot(1,slope)
                yield 'Bar',np.array([x,y,20])+22*axis,axis
    if i==2:
        for pos,axis,L in [((18,0,85),(1,0,.03),93),((-17,0,88),(-1,.27,.13),53),((0,16,26),(.17,1,.095),49)]:
            axis=np.array(axis)/np.linalg.norm(axis)
            yield 'Horns',pos+axis*(L+37),axis
    if i==3:yield 'Tube',(214,0,0),(1,0,0)
    if i==4:yield 'Spoon',(315,0,0),(sin(radians(19)),0,cos(radians(19)))
    if i==5:yield 'Tube',(103,0,0),(1,0,0)
def canLight(y,p):
    return p>=0 or 45+(177+273/tan(radians(-p)))*cos(radians(y))>=139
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
        def inspect(parts,p,rest=False):
            nonlocal poses,railMargin,below,rays
            poses+=1
            clouds={}
            for t,(k,v,r) in parts.items():
                p=verts[k]@r.T+v;clouds[t]=p
                bounds[0]=np.minimum(bounds[0],p.min(0));bounds[1]=np.maximum(bounds[1],p.max(0))
                if i<3:
                    # Per triangle AABB gap to the infinite Y slab. If ambiguous use BVH on a closed rail.
                    low=p.min(0);high=p.max(0)
                    gap=max(120-high[0],low[0]-136,low[2]-110,-high[2])
                    if gap<1:
                        tri=p[faces[k]]
                        sep=np.maximum.reduce([120-tri[:,:,0].max(1),tri[:,:,0].min(1)-136,tri[:,:,2].min(1)-110,-tri[:,:,2].max(1)])
                        gap=sep.min()
                    railMargin=min(railMargin,gap)
                    assert gap>0,(g,t,low,high,gap)
            for anchor,point,axis in exits(i,p):
                _,origin,basis=parts[anchor]
                world=origin+basis@point;axis=basis@axis;rays+=1
                if i>=3:assert world[2]>=230
                if i==1:assert world[0]>=215,(world,point)
                if i<2 and axis[2]<-1e-5:
                    deck=world-world[2]*axis/axis[2]
                    below=min(below,deck[0])
                    assert deck[0]>136,(i,deck)
                for tag,(k,tr,b) in parts.items():
                    hit=trees[k].ray_cast(tuple(b.T@(world-tr)),tuple(b.T@axis),1000)[0]
                    assert hit is None,(g,anchor,tag,point,hit)
            for u,v in combinations(parts,2):
                if (clouds[u].min(0)>clouds[v].max(0)+.001).any() or (clouds[u].max(0)<clouds[v].min(0)-.001).any():continue
                pair(u,v,parts)
            if rest:return np.round(span(np.concatenate(list(clouds.values()))),2).tolist()
        faces={k:np.asarray(geo[k][1],dtype=int) for k in verts}
        rest=inspect(pose(i,p=restp[i]),restp[i],True)
        assert rest[1][2]<=440
        for y,p in product(range(-a,a+1,2 if i in (0,3,4) else 1),range(l,h+1)):
            if i==0 and not canLight(y,p):continue
            inspect(pose(i,y,p),p)
        if i in (1,2):
            for r in range(360):
                inspect(pose(i,r=r,e=-r),0)
        print(g,'rest',rest,'sweep',np.round(bounds,2).tolist(),'rail',railMargin,'poses',poses,'pairs',tested,flush=True)
        for n,c in contacts.items():print(n,c[0],np.round(c[1:],2).tolist(),flush=True)
        reports[g]=dict(rays=rays,deckMinX=round(below,3) if i<2 else None,rest=rest,sweep=np.round(bounds,2).tolist(),rails=round(railMargin,3) if i<3 else None,poses=poses,relativePairs=tested,contacts=contacts)
    (out/'gn2-fit.json').write_text(json.dumps(reports,indent=1))
    assert not any(r['contacts'] for r in reports.values()),'Part contacts, see log'
