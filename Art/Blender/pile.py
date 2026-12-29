"""Blender 5.3 -b -P pile.py -- clumps|tiles|loose [--final] [names ...]
Pile pivots on bed at centre. Moving rounds point along X, pivot at AABB centre.
The local Python interpreter runs the periodic raster bake (numpy, opencv).
"""
import os, sys, math, random, subprocess
from math import sin,cos,pi,sqrt
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
# Profile samples from ammo.py. Axial position (mm), radius, surface to next ring.
P={}
for k,L,D,r,s,h,n,t,b,tip in [('556',44.7,57.4,4.8,4.5,36.5,39.6,3.2,2.85,3),('762',51.2,71,6,5.76,39.6,43.5,4.35,3.91,1),('50',99,138,10.2,9.1,76.5,83.5,7.1,6.48,4)]:
    P[k]=[(.25,0,1),(0,.45*r,0),(0,r,0),(1.25,r,2),(1.8,.84*r,6),(3.6,r,0),(h,s,0),(n,t,0),(L,t,2),(L,b,1),(L+.47*(D-L),b*.87,tip),(D,.13*b,tip),(D,0,tip)]
P['9mm']=[(.25,0,1),(0,2.2,0),(0,4.95,0),(1.2,4.95,2),(1.8,4.15,6),(3.5,4.95,0),(19.15,4.8,2),(19.15,4.5,1),(23,4.36,1),(27,3.28,1),(29,1.76,1),(29.7,0,1)]
P['12ga']=[(.3,0,1),(0,3.2,0),(0,11.2,0),(1.4,11.2,6),(2.6,10.45,0),(16.2,10.45,5),(63.4,10.1,5),(66.5,9.2,5),(66.8,8.48,9),(64.2,3,9),(63.6,0,9)]
P['40mm']=[(.5,0,1),(0,8.4,7),(0,22,7),(2.2,22,6),(4,19.6,7),(5.6,20.7,7),(46,20.2,1),(50.6,20.4,1),(54,20.4,6),(54.6,19.6,8),(65,19.1,8),(76,16.64,8),(83.6,12.3,7),(88,12.2,7),(93,6,7),(93.6,0,7)]
P['Junk']=[(.35,0,6),(0,2.7,10),(0,6,10),(1.25,6,6),(2.1,5,10),(3.8,6,10),(14,5.9,10),(21,5.85,10),(27,5.8,10),(32,5.79,10),(39.6,5.76,10),(43.5,4.35,10),(51.2,4.35,6),(51,3.9,6),(45,3.8,6)]
mixes=[(['556','9mm','12ga','Junk'],[36,34,21,9]),(['762','556','9mm','12ga','Junk'],[60,13,12,8,7]),(['50','40mm','762','556','Junk'],[40,24,22,8,6])]
pigments=np.array([[195,151,74,86,239],[172,91,51,95,232],[113,78,38,130,195],[46,124,57,105,25],[32,81,177,103,25],[155,33,26,129,8],[88,68,42,132,192],[145,145,140,109,222],[205,84,20,123,35],[110,26,19,152,4],[117,110,97,159,163]],np.float32)
if __name__=='__main__' and '--raster' in sys.argv:
    import cv2
    from scenery_maps import *
    def carpet(level,N,span):
        rnd=random.Random(831+level)
        canvas=np.zeros((N,N,6),np.float32); canvas[:,:,:5]=(53,38,24,230,0)
        # Build a toroidal stack of individual turned surfaces, shading crevices from depth.
        ks,ws=mixes[level]; px=N/span*.0025
        count=int(span**2/[.00258,.00575,.0136][level]*3.85)
        for i in range(count):
            k=rnd.choices(ks,ws)[0]; p=P[k]; L=max(pt[0] for pt in p); R=max(z[1] for z in p)
            a=rnd.uniform(0,pi*2); ca,sa=cos(a),sin(a); x=rnd.randrange(N); y=rnd.randrange(N)
            dx=int((L*.5*abs(ca)+R*1.5)*px)+2; dy=int((L*.5*abs(sa)+R*1.5)*px)+2
            v,u=np.ogrid[-dy:dy,-dx:dx]; X=(u*ca+v*sa)/px+L*.5; Y=(v*ca-u*sa)/px
            if k=='Junk': Y-=np.maximum(X-14,0)*.69-8
            q=[t for t in p[1:] if t[1]>0 and t[0]<=L]
            if k=='Junk': q=q[:-1]
            else: q.append(p[-1])
            z,r,m=map(np.array,zip(*q))
            rad=np.interp(X,z,r); h=rad**2-Y**2; butt=X**2/.35**2+Y**2
            cap=(X<0)&(butt<R**2)
            mask=((X>=0)&(X<L)&(h>0))|cap
            j,l=np.nonzero(mask); xx=(x+l-dx)%N; yy=(y+j-dy)%N
            H=np.sqrt(np.maximum(0,h[mask])); T=X[mask]; ids=m[np.clip(np.searchsorted(z,T,side='right')-1,0,len(m)-1)]
            c=pigments[ids].copy()
            end=np.sqrt(butt[mask])/R
            c[(T<0)&(end<.41)]=pigments[1]
            c[(T<0)&(abs(end-.46)<.06)]=pigments[6]
            if k=='12ga':
                ribs=np.sin(Y[mask]*1.5)*(T>16.2)
                H+=.38*ribs; c[:,:3]*=1+.105*ribs[:,None]
            if k in ('556','50','762'):
                c[abs(T-p[8][0])<.55,:3]*=.54
            frac=i/count; tilt=rnd.uniform(-.16,.16)
            depth=(frac*4.5+rnd.uniform(-.4,.4))*R**.13*8+(T-L*.5)*tilt+H*.64
            valid=depth>canvas[yy,xx,5]; yy=yy[valid]; xx=xx[valid]
            fade=(.31+.64*frac)*rnd.uniform(.75,1.1)*(.59+.41*H/rad[mask])
            c[:,:3]*=fade[:,None]
            canvas[yy,xx,:5]=c[valid]; canvas[yy,xx,5]=depth[valid]
        h=canvas[:,:,5]*px
        ao=np.clip((blur(h,8)-h)/13,0,.76)
        stain=fractal(N,13); dust=fractal(N,91)
        canvas[:,:,:3]*=(1-ao*.72+stain*.092+dust*.052)[:,:,None]
        canvas[:,:,3]+=ao*65+dust*15
        canvas[:,:,4]*=np.clip(1-ao-.08*stain,0,1)
        return channels(canvas,normal(blur(h,1.1)*.83+dust*.14))
    def atlas(level):
        n=2048; C=np.zeros((n,n,6),np.float32)
        setseed(level+100); a=fractal(n,25); b=fractal(n,120); grit=fractal(n,580)
        y,x=np.indices((n,n),dtype=np.float32); C[:,:,:5]=pigments[np.minimum(10,y.astype(int)//184)]
        tarn=clip(.16+.16*a+.12*b+.04*grit); scratch=clip((noise(n,39,999)-1.95)*2)*clip(b+.2)
        v=1+.05*b+.045*grit+.10*np.floor((x-1536)/128)-.12
        C[:,:,:3]*=v[:,:,None]
        C[:,:,:3]=mix(C[:,:,:3],(59,39,24),tarn)
        C[:,:,:3]=mix(C[:,:,:3],(241,209,151),scratch*.55)
        C[:,:,:3]=mix(C[:,:,:3],(81,54,29),clip((b+.35*grit-1.7)*2)*.52)
        C[:,:,3]+=tarn*101+grit*9; C[:,:,4]*=1-tarn*.67
        h=grit*.098+b*.04-scratch*.64+np.where(y//184==5,np.sin(y*.86)*.75,0)
        layers=channels(C,normal(h))
        bed=carpet(level,1536,1.42)
        for key,im in layers.items():
            im[:1536,:1536]=bed[key]
            im[1536:,:1536]=bed[key][:512]
        return layers
    for lv in map(int,sys.argv[3:]):
        setseed(lv+105)
        if sys.argv[2]=='clumps': save('Pile_L'+str(lv),atlas(lv))
        else: save('PileGround_L'+str(lv),carpet(lv,2048,2),tile=True)
    sys.exit()
import bpy, wckit as w
from mathutils import Matrix, Vector
from scenery_io import *

def clump(level):
    w.reset(); name='Pile_L'+str(level); rnd=random.Random(725+level)
    verts=[]; faces=[]; uv=[]
    def add(v): verts.append(v); return len(verts)-1
    def face(ids,coords):
        faces.append(ids); uv.extend((x/2048,1-y/2048) for x,y in coords)
    def radius(a):
        return .502+.031*sin(a*5)+.022*cos(7*a)+.037*sin(3*a+.76)+.017*cos(13*a)
    def bed(x,y):
        return max(-.012,((.142,.08,.04)[level])*(1-(math.hypot(x,y)/radius(math.atan2(y,x)))**1.82)+.008*sin(33*x)*cos(25*y))
    for j in range(14):
        ring=[]
        for i in range(48 if j else 1):
            a=i*pi/24; r=radius(a)*j/13; x,y=r*cos(a),r*sin(a)
            ring.append(add((x,y,bed(x,y) if j!=13 else -.014)))
        if j:
            for i in range(48):
                ids=[last[i],ring[i],ring[(i+1)%48],last[(i+1)%48]] if j>1 else [0,ring[i],ring[(i+1)%48]]
                face(ids,[(768+verts[k][0]*1081,768-verts[k][1]*1081) for k in ids])
        last=ring
    # Gravity settle on a sampled surface. Try multiple bearings and pitch angles,
    # keeping the lowest stable placement, then update the top envelope.
    H=np.array([[bed(x*.005,y*.005) for x in range(-145,146)] for y in range(-145,146)])
    types,weights=mixes[level]; tris=1200; count=0
    while count<(329,193,70)[level]:
        k=rnd.choices(types,weights)[0]; p=P[k]; L=max(pt[0] for pt in p); sg=(8,10,10)[level] if k!='12ga' else 12
        cost=sg*((len(p)-1)*2-1-(p[-1][1]==0))
        if tris+cost>59800: break
        tris+=cost; count+=1
        z,r,m=map(np.array,zip(*p)); u=np.arange(0,L,.0018/.0025); rr=np.interp(u,z[1:-1],r[1:-1])*.0025
        if k=='Junk': rr=np.interp(u,z[1:13],r[1:13])*.0025
        U=np.repeat((u-L*.5)*.0025,7); V=(rr[:,None]*np.linspace(-.94,.94,7)).ravel()
        W=np.sqrt(np.maximum(0,np.repeat(rr,7)**2-V**2))
        if k=='Junk': V+=(np.maximum(0,np.repeat(u,7)-14)*.69-8)*.0025
        best=10
        for attempt in range(10):
            a=rnd.random()*pi*2; d=(radius(a)-.00023*L)*sqrt(rnd.random())
            x,y=d*cos(a),d*sin(a); b=rnd.random()*pi*2; ca,sa=cos(b),sin(b)
            ix=np.rint((x+U*ca-V*sa)*200+145).astype(int); iy=np.rint((y+U*sa+V*ca)*200+145).astype(int)
            target=H[iy,ix]+W
            angles=np.linspace(-.51,.51,13)
            heights=(target[None,:]-angles[:,None]*U).max(axis=1)
            n=heights.argmin(); height=heights[n]; slope=angles[n]
            score=height-bed(x,y)+rnd.random()*.014
            if score<best: best=score; pick=(x,y,height,b,slope,ix,iy)
        x,y,h,b,slope,ix,iy=pick
        np.maximum.at(H,(iy,ix),h+U*slope+W)
        mat=Matrix.Rotation(b,3,'Z') @ Matrix.Rotation(-math.atan(slope),3,'Y')
        shade=rnd.randrange(4); rot=rnd.random()*pi*2; offset=1536+shade*128
        for j,(t,rad,metal) in enumerate(p):
            ring=[]
            for i in range(sg if rad else 1):
                a=i*2*pi/sg+rot; q=rad*cos(a); s=rad*sin(a)
                if k=='Junk': q+=max(0,t-14)*.69-8
                pt=mat @ Vector(((t-L*.5)*.0025,q*.0025,s*.0025))
                ring.append(add((pt.x+x,pt.y+y,pt.z+h)))
            if j:
                band=p[j-1][2]*184+8
                for i in range(sg):
                    l=(i+1)%sg; y0=band+168*i/sg; y1=band+168*(i+1)/sg
                    x0=offset+7+100*p[j-1][0]/L; x1=max(x0+6,offset+7+100*t/L)
                    ids=([last[0]] if len(last)==1 else [last[i],last[l]])+([ring[0]] if len(ring)==1 else [ring[l],ring[i]])
                    coords=([(x0,(y0+y1)/2)] if len(last)==1 else [(x0,y0),(x0,y1)])+([(x1,(y0+y1)/2)] if len(ring)==1 else [(x1,y1),(x1,y0)])
                    face(ids,coords)
            last=ring
    print('Settled',count,'rounds',flush=True)
    a=mesh(name,verts,faces,uv); apply_maps(a,name)
    proof(a,60000,(-26,33),(.02,-.14,.17),(.126,.158,.209)[level])
if __name__=='__main__':
    mode=sys.argv[sys.argv.index('--')+1]
    if mode in ('clumps','tiles'):
        levels=[i for i in range(3) if str(i) in sys.argv[sys.argv.index('--')+2:]] or range(3)
        if '--cached' not in sys.argv: subprocess.run(['python.exe',__file__,'--raster',mode,*map(str,levels)],check=True)
        for i in levels:
            if mode=='clumps': clump(i)
            else: plane_proof('PileGround_L'+str(i),2)






def transfer(a,src):
    """Project each simplified face within just one connected original UV island."""
    from bpy_extras.mesh_utils import mesh_linked_uv_islands
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import barycentric_transform
    hi=src.data; hi.calc_loop_triangles()
    v=[p.co for p in hi.vertices]; uv=[Vector((*p.uv,0)) for p in hi.uv_layers.active.data]
    lut={f:i for i,island in enumerate(mesh_linked_uv_islands(hi)) for f in island}
    table={}; groups={}
    for tri in hi.loop_triangles:
        groups.setdefault(lut[tri.polygon_index],[]).append((tuple(tri.vertices),tuple(tri.loops)))
    full=BVHTree.FromPolygons(v,[p.vertices[:] for p in hi.polygons])
    low=a.data; layer=low.uv_layers.active
    for f in low.polygons:
        q0=f.center.copy()
        if src.name not in ('Ammo_Junk','Ammo_Rail') and abs(f.normal.z)<.8:
            q0.x*=1.036; q0.y*=1.036
        pos,n,idx,d=full.find_nearest(q0)
        key=lut[idx]; data=groups[key]
        if key not in table: table[key]=BVHTree.FromPolygons(v,[t[0] for t in data],all_triangles=True)
        for l in f.loop_indices:
            q=low.vertices[low.loops[l].vertex_index].co.lerp(f.center,.014)
            u,n,i,d=table[key].find_nearest(q)
            ids,loops=data[i]
            tex=barycentric_transform(u,*[v[j] for j in ids],*[uv[j] for j in loops])
            layer.data[l].uv=tex.xy
        # Projection into narrow bevel islands can collapse a UV triangle.
        # Use a small patch wholly inside a source triangle for those slivers.
        ll=list(f.loop_indices); pts=[layer.data[l].uv.copy() for l in ll]
        if any(abs((pts[j]-pts[0]).cross(pts[j+1]-pts[0]))<1e-10 for j in range(1,len(ll)-1)):
            _,_,ii,_=table[key].find_nearest(pos)
            s,t,u=[uv[j].xy for j in data[ii][1]]
            for l,p in zip(ll,([s,t,u] if len(ll)==3 else [s,(s+t)*.5,(t+u)*.5,(s+u)*.5])): layer.data[l].uv=p
def loose(k):
    w.reset(); name='Rounds_'+k; original='Ammo_'+k
    bpy.ops.import_scene.fbx(filepath=os.path.join(w.EXPORT,original,'SM_'+original+'.fbx'),use_image_search=False)
    src,=bpy.context.selected_objects
    if k=='Rail':
        parts=[w.lathe([(r*.001,z*.001) for r,z in [(0,0),(6.5,0),(6.5,20),(5,26),(5,120),(4,140),(0,176)]],seg=10)]
        for i in range(4):
            a=pi/4+i*pi/2
            parts.append(w.box((.0012,.017,.03),(.0095*cos(a),.0095*sin(a),.017),bevel=0,rot=(0,0,a-pi/2)))
        for s in (-1,1):
            parts.extend([w.box((.010,.024,.062),(s*.0105,0,.066),bevel=0),w.box((.003,.012,.05),(s*.0165,0,.066),bevel=0)])
        parts.extend(w.cyl(.0172,.0045,(0,0,z),seg=13,bevel=0) for z in (.038,.094))
        a=w.finish(name,parts,42)
    else:
        p=list(P[k]); n={'40mm':10,'Junk':10,'12ga':14}.get(k,12)
        if k in ('556','762','50'):
            L=p[8][0]; D=p[-1][0]; r=p[9][1]
            p.insert(-2,(L+.77*(D-L),.52*r,p[-2][2]))
        if k=='40mm': p.insert(10,(60,19.6,8))
        if k=='9mm': p.insert(6,(18,4.8,0))
        if k=='12ga':p.insert(5,(10.2,10.6,0))
        o=w.lathe([(r*.001,z*.001) for z,r,m in p],seg=n)
        if k=='Junk':
            for v in o.data.vertices:
                z=v.co.z*1000
                if z<=14:continue
                if z<40:
                    f=sin(pi*(z-14)/26); v.co.x*=1-.5*f; v.co.y*=1+.18*f
                t=min(16,z-14); th=math.radians(52); A=th*t/16; rad=.016/th; ext=max(0,z-30)*.001; x=v.co.x
                v.co.x=rad*(1-cos(A))+x*cos(A)+ext*sin(A); v.co.z=.014+rad*sin(A)-x*sin(A)+ext*cos(A)
        a=w.finish(name,[o],48)
    transfer(a,src)
    bpy.data.objects.remove(src,do_unlink=True)
    a.data.transform(Matrix.Rotation(pi/2,4,'Y')); a.data.update()
    points=[p.co for p in a.data.vertices]
    center=Vector([(min(t[i] for t in points)+max(t[i] for t in points))/2 for i in range(3)])
    a.data.transform(Matrix.Translation(-center)); bpy.context.view_layer.update()
    # Release the inherited slot name before creating the single linked game material.
    for old in list(bpy.data.materials):
        if old.name=='M_'+original:bpy.data.materials.remove(old,do_unlink=True)
    apply_maps(a,original)
    assert a.data.materials[0].name=='M_'+original
    L=a.dimensions.x
    proof(a,300,(27,19),(L*.255,0,-.18*a.dimensions.z if k=='Junk' else 0),min(.4*L,1.59*a.dimensions.y))
if __name__=='__main__' and mode=='loose':
    keys=['556','9mm','12ga','762','50','40mm','Rail','Junk']
    for k in [i for i in keys if i in sys.argv] or keys: loose(k)





