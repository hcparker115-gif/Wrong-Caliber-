"""Binary staging. All pieces, including the shop, are read back from Art/Export."""
from fk_common import *
def review(k,h):
    h.fk.init()
    if k=='Chute':
        drum=h.load('GS_Drum')
        trough=h.load('GS_Chute',(180,0,0))
        if '--solo' in h.args:
            drum.hide_render=True
            h.shot([trough],'GS_Chute',-48,22)
            drum.hide_render=False
        overlaps=h.bvh(drum).overlap(h.bvh(trough))
        if overlaps:
            print('CONTACT',[(h.points(drum)[list(drum.data.polygons[i].vertices)],h.points(trough)[list(trough.data.polygons[j].vertices)]) for i,j in overlaps[:3]],flush=True)
        assert not overlaps
        tree=h.bvh(trough)
        for x in (-19.99,0,26,50,71.99):
            hit=tree.ray_cast((180+x,0,80),(0,0,-1))[0]
            assert hit and abs(hit.z-40-(x+20)*10/92)<.005
        h.shot([drum,trough],'GS_Chute_fit',-36,25,(1060,790),focus=(2.03,0,.45),focus_radius=.69)
    elif k in ('50','40','50plot','40plot','50test','40test'):
        station(k,h)
    else:
        import g12_convoy
        g12_convoy.review(k,h)
def station(k,h):
    a='GS_'+k[:2]
    drum=h.load('GS_Drum')
    y=h.load(a+'_Yoke',(0,0,200))
    g=h.load(a+'_Gun',(18,0,344))
    t=h.load(a+'_Barrels',(18,0,344))
    parts=[drum,y,g,t]
    if k.endswith('test'):
        sweep(h,parts,k[:2])
        return
    if k.endswith('plot'):
        shop='FK_Gunsmith' if k[:2]=='50' else 'FK_Kiosk'
        for o in parts:o.location.z+=.046
        parts.extend([h.load('BW3_Plot'),h.load('BW3_Plot',(0,500,0)),h.load(shop,(0,500,4.6)),h.load(shop+'_Lens',(0,500,4.6))])
        g.rotation_euler.y=t.rotation_euler.y=rd(-6 if k[:2]=='50' else -9)
        h.shot(parts,a+'_plot',-61,18,(1650,980),focus=(.48,2.16,2.21),focus_radius=3.87)
    else:
        h.shot(parts,a,-39,17,(1300,1060),focus=(.46,0,2.27),focus_radius=2.83)
        g.rotation_euler.y=t.rotation_euler.y=rd(-38)
        h.shot(parts,a+'_reverse',34,27,(1300,970),focus=(-.07,0,3.48),focus_radius=1.85)


def sweep(h,parts,cal):
    import numpy as np
    from mathutils.bvhtree import BVHTree
    drum,y,g,t=parts
    # Compute in yoke frame, cm. All comparisons use reimported vertices.
    Y,G,T=[h.points(o) for o in (y,g,t)]
    Y[:,2]-=200
    G-=(18,0,344); T-=(18,0,344)
    travel=28 if cal=='40' else 12
    def tree(o,vs):
        return BVHTree.FromPolygons(vs.tolist(),[p.vertices[:] for p in o.data.polygons],all_triangles=True)
    Gtree=tree(g,G)
    for r in range(2*travel+1):
        assert not Gtree.overlap(tree(t,T-[r*.5,0,0])),(cal,'slide',r*.5)
    top=max(Y[:,2].max(),144+G[:,2].max(),144+T[:,2].max())
    assert top<240.001
    # Separate all fixed triangles into low table, side cheeks and aft seat.
    faces=np.array([f.vertices[:] for f in y.data.polygons])
    fv=Y[faces]
    low=fv[:,:,2].max(1)<38.01
    side=(fv[:,:,1].min(1)>66.99)|(fv[:,:,1].max(1)<-66.99)
    aft=fv[:,:,0].max(1)<-94
    assert (low|side|aft).all(),fv[~(low|side|aft)][:3]
    v=np.vstack((G,T,T-[travel,0,0]))
    lateral=min(abs(fv[side,:,1]).min()-abs(v[:,1]).max(),999)
    # Bound linear projections over the full angular interval by endpoints and stationary values.
    def extreme(x,z,shift):
        phases=np.arctan2(z,x)+math.pi
        values=[x*cos(rd(a))+z*sin(rd(a)) for a in (-8,65)]
        at=(phases-rd(-8))%tau
        return shift+np.minimum(np.minimum(*values),np.where(at<=rd(73),-np.hypot(x,z),np.inf)).min()
    aftgap=extreme(v[:,0],-v[:,2],18)-fv[aft,:,0].max() if aft.any() else None
    clearance=extreme(v[:,2],v[:,0],144)-fv[low,:,2].max()
    print('SWEEP',cal,'low gap',clearance,'side gap',lateral,'aft gap',aftgap,'level height',200+top,flush=True)
    assert lateral>.48 and clearance>0 and (aftgap==None or aftgap>0)

