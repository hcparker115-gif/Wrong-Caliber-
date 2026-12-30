"""Stage the physical copies of links and wheels from one imported mesh per part."""
from g12_rig import *
def review(k,h):
    cache={};obs=[]
    def put(n,p=O,ang=0,elev=0):
        if n not in cache:cache[n]=h.load(n);o=cache[n]
        else:
            o=bpy.data.objects.new(n,cache[n].data);bpy.context.collection.objects.link(o)
        o.location=V(p)*.01;o.rotation_euler=(0,elev,ang)
        obs.append(o);return o
    def rig(owner,base):
        def add(n,p=O,a=0,b=0):return put('RR_'+n,V(p)+V(base),a,b)
        add('Hull')
        if owner!='Hull':
            add(owner);add(owner+'_Lens')
            for x,z,a in [(470,628,0),(-558,336,pi)]:
                add('Turret',(x,0,z),a)
                add('Turret_Gun',(x,0,z+82),a,-rd(7))
        for s in S:
            for x in WHEELS:add('Wheel',(x,s*320,126))
            for j in range(76):
                x,z,r=path(j*39)
                add('Link',(x,s*320,z),0,r)
    if k=='Wreck':
        put('RR_Wreck')
        h.shot(obs,'RR_Wreck',-33,23,(1470,870))
        h.shot(obs,'RR_Wreck_reverse',26,14,(1260,740))
    elif k=='scale':
        for n in ['Hull','Rails','Nose','SidePlough_L','SidePlough_R','Flank_R','Flank_L']:put('BW3_'+n)
        put('City_House',(1756,0,420));put('City_Depot',(1083,0,420))
        put('BW_PadArm',(-1200,0,0));put('BW2_Pad',(-2720,0,420))
        put('BW_Ramp_4',(-2400,0,92),0,-math.asin(92/580))
        for s in S:
            put('BW3_Crawler',(0,s*1330,0))
            put('BW_Plough_'+('L' if s>0 else 'R'),(-1200,0,0))
            for t in S:
                put('BW_Tub',(2359*t,1559*s,420),math.atan2(s,t))
                put('BW_BigWheel',(1642.6964775*t,s*1330,150.3))
            for i in range(28):put('BW_SmallWheel',((i-13.5)*106.4,s*1330,72.3))
            for i in range(11):put('BW_SmallWheel',((i-5)*266,s*1330,228.3))
            for i in range(146):
                a=1642.6964775;d=i*50.6
                if d<2*a:x,z,r=d-a,280.3,0
                elif d<2*a+pi*130:r=(d-2*a)/130;x,z=a+130*sin(r),150.3+130*cos(r)
                elif d<4*a+pi*130:x,z,r=3*a+pi*130-d,20.3,pi
                else:r=(d-4*a)/130;x,z=-a+130*sin(r),150.3+130*cos(r)
                put('BW_Link',(x,s*1330,z),0,r)
            for x in (-1600,-1100,-600,-100,400,900):put('BW3_Plot',(x,s*1000,420))
            for i in range(6):
                for n in ('Leg','Rod'):put('BW3_Crane_'+n,(-1850+500*i,s*728,420),pi if s>0 else 0)
            for i in range(28):put('BW2_Crane_Rail',(-1950+100*i,s*700,840))
        put('BW2_Crane_Bridge2',(-600,0,877));put('BW3_Crane_Sleeve',(-600,0,877))
        put('BW3_Crane_Boom_Tip',(-600,0,877));put('BW2_Crane_Head',(-600,-400,877))
        put('BW2_Crane_Hook',(-600,-400,902))
        rig('Guild',(-1120,-2380,0));rig('Pirate',(890,-2380,0))
        bpy.context.scene.render.use_simplify=True
        bpy.context.scene.cycles.texture_limit_render='1024'
        h.shot(obs,'RR_Breakwater',-21,29,(2000,1340),focus=(-1.7,-6,3.4),focus_radius=23.6,lens=80)
    elif k in ('distance','wide'):
        rig('Guild',(-1060,0,0));rig('Pirate',(1060,0,0))
        if k=='wide':
            h.shot(obs,'RR_150m_wide',0,1,(1800,540),focus=(0,0,4.4),focus_radius=39,lens=18*150/39*540/1800)
            return
        h.shot(obs,'RR_150m',0,1,(1800,470),focus=(0,0,4.4),focus_radius=6.45,lens=18*150/6.45*470/1800)
    else:
        rig(k,O)
        if k=='Hull':tracktest(h,cache)
        h.shot(obs,'RR_'+k,-32,17,(1510,915),focus=(0,0,3.16 if k=='Hull' else 3.8),focus_radius=6.94)
        if k!='Hull':
            h.shot(obs,'RR_'+k+'_reverse',146,23,(1440,896),focus=(0,0,4.08),focus_radius=6.34)
def tracktest(h,cache):
    import numpy as np
    from mathutils.bvhtree import BVHTree
    def geom(n):
        me=cache['RR_'+n].data
        return np.array([v.co[:] for v in me.vertices])*100,[p.vertices[:] for p in me.polygons]
    v,f=geom('Link');w,wf=geom('Wheel');body,bf=geom('Hull')
    def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f,all_triangles=True)
    hull=tree(body,bf)
    assert np.max(np.hypot(w[:,0],w[:,2]))<=100.001
    assert np.min(v[:,2])>-10
    assert abs(v[:,1]).max()<=74.01
    gap=1e3;ground=100
    for j in range(16):
        prev=None
        for i in range(77):
            x,z,t=path((i+j/16)*39)
            p=v@np.asarray(Matrix.Rotation(t,3,'Y')).T+[x,320,z]
            ground=min(ground,p[:,2].min())
            q=tree(p,f)
            if prev:assert not prev.overlap(q),(i,j)
            assert not hull.overlap(q),(i,j)
            prev=q
            for wx in WHEELS:gap=min(gap,math.hypot(x-wx,z-126)-100)
    print('DRIVE centre half-span',A,'axes',WHEELS,'min ground',ground,'pitch to wheel',gap,flush=True)
    assert ground>0 and gap>9.99
