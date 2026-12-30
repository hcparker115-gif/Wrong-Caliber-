"""Independent clearance checks on the mounted FBX data, in metres."""
from bw_kit import *
def audit(r,phase):
    sc=r.sc;sc.frame_set(phase);bpy.context.view_layer.update()
    hull=bpy.data.objects['BW2_Hull']
    pts=[]
    for d in steps(-.45,.45,9):
        for s in S:
            pts.extend((x,8.13*s+d) for x in steps(-15.3975,15.58,390))
            pts.extend(((-15.3975 if s<0 else 15.58)+d,y) for y in steps(-8.13,8.13,215))
    hits=[];garage=[];missing=[]
    for x,y in pts:
        if not any(hull.ray_cast((x+dx,y,4.24),-Z,distance=.066)[0] for dx in (0,-.032,.032)):missing.append((x,y))
    for o,lo,hi in r.inst:
        if not lo<=phase<=hi:continue
        m=o.matrix_world;iv=m.inverted();corners=[m@V(v) for v in o.bound_box]
        a,b=[[fn(p[i] for p in corners) for i in range(3)] for fn in (min,max)]
        if b[2]>4.22 and a[2]<6.23:
            up=iv.to_3x3()@Z
            for x,y in pts:
                if a[0]<=x<=b[0] and a[1]<=y<=b[1]:
                    h,pt,*_=o.ray_cast(iv@V((x,y,4.215)),up,distance=2.015)
                    if h:hits.append((o.name,tuple(round(j,3) for j in m@pt)))
        if a[0]<-12 and b[0]>-24 and a[1]<3 and b[1]>-3 and b[2]>.93 and a[2]<3.77 and 'Ramp_' not in o.name:
            for y in steps(-2.99,2.99,60):
                for z in steps(.931,3.769,29):
                    h,pt,*_=o.ray_cast(iv@V((-23.99,y,z)),iv.to_3x3()@V((1,0,0)),distance=11.96)
                    if h:garage.append((o.name,tuple(round(j,3) for j in m@pt)))
    print('WALK 90 cm',len(pts),'hits',len(hits),hits[:2],set(h[0] for h in hits),'missing',len(missing),missing[:2],'garage',len(garage),garage[:2],flush=True)
    assert not hits and not garage and not missing
    for x in steps(-16.92,-16.08,10):
        for y in steps(-.51,.51,10):assert not hull.ray_cast((x,y,4.25),-Z,distance=3.25)[0]
    ramp=bpy.data.objects['BW_Ramp_4'];stairs=bpy.data.objects['BW_Stair_4']
    gap=min((ramp.matrix_world@V(p)).y for p in ramp.bound_box)-max((stairs.matrix_world@V(p)).y for p in stairs.bound_box)
    assert gap>.65 and abs((ramp.matrix_world@V((-5.8,0,0))).z)<.001
    verts=[v.co for v in hull.data.vertices]
    tri=[[verts[j] for j in f.vertices] for f in hull.data.polygons]
    assert not any(max(q.z for q in t)>4.20001 and min(abs(q.x) for q in t)<15 and min(abs(q.y) for q in t)<7.5 and (max(abs(q.x) for q in t)>14 or max(abs(q.y) for q in t)>6.5) for t in tri)
    # Max radial distance on bends bounds the entire moving link, including tangent transitions.
    rad=max(hypot(q.co.x,1.3+q.co.z) for q in r.get('BW_Link').vertices)
    for x in (-12.35,0,12.35):
        for s in S:
            bottom=min(min(q.z for q in t) for t in tri if min(q.x for q in t)<x+1.5+rad and max(q.x for q in t)>x-1.5-rad and max(q.y*s for q in t)>=7 and min(q.y*s for q in t)<=8.5)
            assert bottom>1.5+rad,(bottom,rad)
    print('PASS ring envelope, hatch 121 rays, ramp gap',gap,'track max Z',1.5+rad,'last hull underside',bottom,flush=True)
    if phase>=7:
        from bw_kit_f import rows
        path=rows();count=0
        for o,lo,hi in r.inst:
            if not lo<=phase<=hi or o.name.startswith('BW2_Intake_M_Surface'):continue
            if not o.name.startswith(('BW2_Hull','BW2_Nose','BW2_Intake_M','BW_Intake_','City_House','City_Depot','City_Shoe')):continue
            iv=o.matrix_world.inverted()
            for ((p,_,_),(q,_,_)) in zip(path,path[1:]):
                for j in range(16):
                    for s in (-1,0,1):
                        a=p.lerp(q,j/16)+V((0,s*.145,.006));count+=1
                        h,pt,*_=o.ray_cast(iv@a,iv.to_3x3()@Z,distance=.278)
                        assert not h,(o.name,a,o.matrix_world@pt)
        print('MIDDLE clear through 28 cm above belt',count,'rays',flush=True)
    if phase>=8:
        from bw_kit_g import chain
        for lane in 'AB':
            edges=[]
            for o,lo,hi in r.inst:
                if not o.name.startswith('BW2_Edge2_') or '_Surface_'+lane not in o.name:continue
                d=o.data;uv=d.uv_layers.active.data
                def end(u):
                    return {tuple(round(x,4) for x in o.matrix_world@d.vertices[l.vertex_index].co) for l in d.loops if abs(uv[l.index].uv.x-u)<.00001}
                edges.append((end(0),end(max(u.uv.x for u in uv))))
            assert len(edges)==86
            for a,b in zip(edges,edges[1:]+edges[:1]):assert len(a[1])==2 and a[1]==b[0],(a,b)
        verts=[v.co for v in r.get('BW2_Lift_Bucket').vertices]
        zmin=1;zmax=0
        for j in range(384):
            p,b=chain(j*(2.24+tau*.24)/384);m=Matrix.Translation(p)@Matrix.Rotation(b,4,'Y')
            vs=[m@v for v in verts]
            assert max(abs(v.x) for v in vs)<=.5
            zmin=min(zmin,min(v.z for v in vs));zmax=max(zmax,max(v.z for v in vs))
        assert zmin>=0 and zmax<=2
        print('PASS 172 joins, bucket Z range',zmin,zmax,flush=True)
    if phase>=9:
        pad=bpy.data.objects['BW2_Pad'];iv=pad.matrix_world.inverted()
        for i in range(24):
            x=-18-(i+.5)*5.96/24;z=4.2-i*4.2/24
            for y in (-3.65,-4.46,-5.27):assert not pad.ray_cast(iv@V((x,y,z+.012)),Z,distance=2.04)[0],(x,y,z)
        for o,lo,hi in r.inst:
            if o.name.split('.')[0]!='BW2_Silo':continue
            p=o.matrix_world@V((2,0,.594))
            assert abs((p.x-.5)%1)<.0001 or abs((p.x-.5)%1-1)<.0001
            assert abs(p.y-round(p.y))<.0001
            assert any(k.name.startswith('BW_Belt100_Surface') and (k.location.xy-p.xy).length<.001 for k,_,_ in r.inst)
        print('PASS stair headroom 72 rays and two centred silo mouths',flush=True)
    if phase>=10:
        for s in S:
            rails=sorted((o for o,lo,hi in r.inst if o.name.startswith('BW2_Crane_Rail') and o.location.y*s>0),key=lambda o:o.location.x)
            assert len(rails)==16
            for j,o in enumerate(rails):
                assert (o.location-V((-13.5+j,7*s,8.4))).length<.00001
                assert abs(o.dimensions.x-1)<.00001 and abs(o.dimensions.z-.37)<.00001
            stand=bpy.data.objects['BW2_Crane_Stands']
            for x in steps(-13.8,1.8,312):
                assert not stand.ray_cast((x,s*7,4.21),Z,distance=4.189)[0]
        # Conservative swept AABBs against every installed item beyond the crane.
        for k,y,z in [('Bridge',0,8.77),('Trolley',5.41,8.77),('Hook',5.41,9.02)]:
            obj=bpy.data.objects['BW2_Crane_'+k]
            d=max(abs(q[0]) for q in obj.bound_box)
            w=max(abs(q[1]) for q in obj.bound_box)+y
            h=min(q[2] for q in obj.bound_box)+z
            for o,lo,hi in r.inst:
                if not lo<=phase<=hi or o.name.startswith('BW2_Crane'):continue
                c=[o.matrix_world@V(q) for q in o.bound_box]
                if max(q.x for q in c)<-13-d or min(q.x for q in c)>1+d:continue
                if min(q.y for q in c)>w or max(q.y for q in c)<-w:continue
                assert max(q.z for q in c)<h,(o.name,k,h)
            if k=='Bridge':assert d<.823 and h>8.769
            if k=='Trolley':assert w<6.8
        print('PASS 32 rail tiles, 420 clear, bridge sweep X -1300..100, unloaded trolley +/-541',flush=True)
