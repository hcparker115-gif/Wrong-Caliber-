"""Clearance of the mounted, reimported FBX, in Blender metres."""
from bw_kit import *
from bw_kit_l import SPAN
import numpy as np
def audit(r,batch,path):
    hull=bpy.data.objects['BW3_Hull']
    pts=[];hits=[];missing=[];garage=[]
    for s in S:
        for d in steps(-.45,.45,12):
            pts.extend((x,14*s+d) for x in steps(-21.4,21.58,539))
            pts.extend(((-21.4 if s<0 else 21.58)+d,y) for y in steps(-14,14,351))
    for x,y in pts:
        # An exact edge shared by two FBX triangles may reject both hits. Require
        # support on BOTH sides within 3 mm if the exact boundary ray misses.
        if not hull.ray_cast((x,y,4.24),-Z,distance=.0501)[0]:
            if not all(hull.ray_cast((x+d,y+d,4.24),-Z,distance=.0501)[0] for d in [-.003,.003]):missing.append((x,y))
    for o,lo,hi in r.inst:
        if lo!=11:continue
        m=o.matrix_world;iv=m.inverted();corners=[m@V(v) for v in o.bound_box]
        a,b=[[fn(p[i] for p in corners) for i in range(3)] for fn in (min,max)]
        if b[2]>4.211 and a[2]<6.23:
            up=iv.to_3x3()@Z
            for x,y in pts:
                if a[0]<=x<=b[0] and a[1]<=y<=b[1]:
                    h,pt,*_=o.ray_cast(iv@V((x,y,4.211)),up,distance=2.019)
                    if h:hits.append((o.name,tuple(round(j,4) for j in m@pt)))
        if a[0]<-18 and b[0]>-30 and a[1]<3 and b[1]>-3 and b[2]>.93 and a[2]<3.77 and 'Ramp_' not in o.name:
            for y in steps(-2.99,2.99,60):
                for z in steps(.931,3.769,29):
                    h,pt,*_=o.ray_cast(iv@V((-29.99,y,z)),iv.to_3x3()@V((1,0,0)),distance=11.96)
                    if h:garage.append((o.name,tuple(round(j,3) for j in m@pt)))
    print('WALK 90 cm',len(pts),'hits',len(hits),hits[:2],set(h[0] for h in hits),'missing',len(missing),missing[:3],'garage',len(garage),garage[:2],flush=True)
    for x in steps(-22.92,-22.08,10):
        for y in steps(-.51,.51,10):assert not hull.ray_cast((x,y,4.25),-Z,distance=3.25)[0]
    ramp=bpy.data.objects['BW_Ramp_4']
    assert abs((ramp.matrix_world@V((-5.8,0,0))).z)<.001
    def triangles(o):
        p=np.array([o.matrix_world@q.co for q in o.data.vertices])
        return p[np.array([q.vertices[:] for q in o.data.polygons])]
    t=triangles(hull);low=t.min(axis=1);high=t.max(axis=1)
    def rect(x0,x1,y0,y1):
        return (low[:,0]<x1-.0001)&(high[:,0]>x0+.0001)&(low[:,1]<y1-.0001)&(high[:,1]>y0+.0001)
    for s in S:
        for box in [(-21,21,s*13-.5,s*13+.5),(20.5*s-.5,20.5*s+.5,-13.5,13.5),(-19,13,10*s-2.5,10*s+2.5)]:
            top=high[rect(*box),2].max()
            assert top<=4.20001,(box,top)
    rad=max(hypot(q.co.x,1.3+q.co.z) for q in r.get('BW_Link').vertices)
    assert rad<1.503
    for s in S:
        for x,y,l in [(-18.35,7.75,1.5),(0,7.75,1.5),(18.35,7.75,1.5),(0,13.3,SPAN)]:
            bottom=low[rect(x-l-rad,x+l+rad,y*s-.75,y*s+.75),2].min()
            assert bottom>1.503+rad,(x,y,bottom)
        o=bpy.data.objects['BW3_Flank_'+('R' if s<0 else 'L')]
        assert min(q[1]*s for q in o.bound_box)>14.05
    print('PASS ring, strip, garage hatch, ramp, 8 track envelopes. Min ground',1.503-rad,flush=True)
    dev=0
    for i in range(146*32):
        p,a=path(i*.506/32);q,b=path(i*.506/32+.506)
        dev=max(dev,(p+V((cos(a),0,-sin(a)))*.253-q+V((cos(b),0,-sin(b)))*.253).length)
    print('Worst hinge error',dev,flush=True);assert dev<.0415
    assert not hits and not missing and not garage
    if batch!='L':
        plots=[o for o,f,_ in r.inst if o.name.startswith('BW3_Plot')]
        assert len(plots)==12
        for o in plots:
            assert (o.dimensions-V((4.2,4.2,.06))).length<.0001
            assert all(-19<p.x<13 and 7.50<abs(p.y)<12.5 for p in (o.matrix_world@V(c) for c in o.bound_box))
        for name in ['FK_Kiosk','FK_Gunsmith']:
            o=bpy.data.objects[name]
            plot=next(q for q in plots if (q.location.xy-o.location.xy).length<.01)
            pts=[o.matrix_world@V(c)-plot.location for c in o.bound_box]
            assert max(abs(p.y) for p in pts)<1.76 and max(abs(p.x) for p in pts)<2.1
            assert min(p.z for p in pts)>.045
        sections=[o for o,f,_ in r.inst if o.name.startswith('BW3_Outrigger')]
        assert len(sections)==4 and all((o.dimensions.xy-V((24,6))).length<.0001 for o in sections)
        print('PASS four 24 x 6 deliveries, 12 plot bounds, both shops inside locks',flush=True)
    if batch=='N':
        from bw3_mount import check_crane
        check_crane(r)

