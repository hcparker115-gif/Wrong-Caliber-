"""Outriggers mounting, demo freight, inspection frames. Metres, starboard = -Y."""
from bw_kit import *

def mount(put,batch):
    from bw_kit_review import section
    section('11   /   Building plots and lifted shops')
    for s in S:
        for x in (-16,-11,-6,-1,4,9):
            put('BW3_Plot',(x,s*10,4.2))
    for x,k in [(-11,'Kiosk'),(-6,'Gunsmith')]:
        for tail in ('','_Lens'):put('FK_'+k+tail,(x,-10,4.246),-pi/2)
    section('09   /   The delivery  •  identical halves')
    for x in (-12.35,12.35):
        for s in S:
            p=V((x,3.75*s,0))
            put('BW3_Outrigger',p,pi if s<0 else 0,f=9)
            q=p+V((0,0,5.9))
            put('BW2_BigSkiff',q,f=9);put('BW2_BigSkiff_Lens',q+V((4.007,0,.938)),f=9)
            for u in S:
                for t in S:
                    sling(p+V((8.88*u,2.23*t,1.236)),q+V((0,0,.22)))
                    put('BW2_BigSkiff_Fan',q+V((3.26*u,2.28*t,1.71)),f=9)
    for s,tail in [(-1,''),(1,'_L')]:
        for x in (-18,-6,6,18):put('BW2_Scaffold'+tail,(x,s*8.23,0),f=9)
    if batch=='N':crane(put)

def sling(p,q):
    c=bpy.data.curves.new('Wire rope','CURVE');c.dimensions='3D';c.bevel_depth=.024;c.bevel_resolution=1
    l=c.splines.new('POLY');l.points.add(1)
    for v,a in zip(l.points,(p,q)):v.co=(*a,1)
    o=bpy.data.objects.new('Review only  /  sling',c)
    import bw_kit_review as r
    r.coll.objects.link(o)
    mat=bpy.data.materials.get('Sling') or bpy.data.materials.new('Sling');mat.diffuse_color=(.082,.076,.06,1)
    c.materials.append(mat)
    for f in (9,10,11):
        for prop in ('hide_render','hide_viewport'):
            setattr(o,prop,f!=9);o.keyframe_insert(data_path=prop,frame=f)


def save(sc,cams):
    sc.frame_set(11);sc.camera=cams['bow']
    for f,label,cam in [(9,'Four halves arrive','yard'),(10,'Before','bow'),(11,'Outriggers','bow')]:
        sc.timeline_markers.new(label,frame=f).camera=cams[cam]
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.overlay.show_overlays=False
            space.region_3d.view_perspective='CAMERA';space.shading.color_type='TEXTURE'
            space.shading.light='STUDIO';space.clip_end=1000;space.region_3d.view_distance=45
            space.region_3d.view_location=V((0,0,4));space.clip_start=.03
    for im in bpy.data.images:
        if im.source=='FILE' and im.filepath and im.users:
            path=bpy.path.abspath(im.filepath,library=im.library)
            assert os.path.isfile(path),path
            im.filepath=bpy.path.relpath(path,start=str(out))
    sc.render.use_persistent_data=False;sc.render.filepath='//../../Renders/BW3_Review_'
    sc.render.resolution_x=1600;sc.render.resolution_y=900
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'hull03-kit.blend'),relative_remap=False,compress=True)
    sc.timeline_markers.clear();sc.render.use_persistent_data=True
    # Use the same relative texture base if the saved review is rendered immediately.
    for im in bpy.data.images:
        if im.source=='FILE' and im.users and im.filepath:
            assert os.path.isfile(bpy.path.abspath(im.filepath)),im.filepath

def crane(put):
    from bw_kit_review import section
    section('11   /   Gantry  •  telescoping jack columns')
    h=4
    for s in S:
        for i in range(6):
            x=-18.5+i*5
            for k,z in [('Leg',4.2),('Rod',4.2+h)]:put('BW3_Crane_'+k,(x,s*7.28,z),pi if s>0 else 0)
        for i in range(28):put('BW2_Crane_Rail',(-19.5+i,7*s,8.4+h))
        for x in (-19.97,7.97):put('BW3_Crane_Stop',(x,s*7,8.77+h))
    section('11   /   Salvage crane  •  full reach')
    x=-6;z=8.77+h
    for key,y,dz in [('BW2_Crane_Bridge2',0,0),('BW3_Crane_Sleeve',-11,0),('BW3_Crane_Boom_Tip',-17,0),
                     ('BW2_Crane_Head',-24,0),('BW2_Crane_Hook',-24,.25)]:
        put(key,(x,y,z+dz))


def check_crane(r):
    # Sweep the reimported triangles in their common running-surface frame.
    from mathutils.bvhtree import BVHTree
    import numpy as np
    def shape(k):
        me=r.get(k)
        return np.array([p.co[:] for p in me.vertices]),[f.vertices[:] for f in me.polygons]
    def tree(shape,y):
        v,f=shape
        return BVHTree.FromPolygons((v+(0,y,0)).tolist(),f,all_triangles=True)
    bridge='BW2_Crane_Bridge2';sleeve='BW3_Crane_Sleeve';tip='BW3_Crane_Boom_Tip';head='BW2_Crane_Head'
    failures=[]
    for a,b,d in [(bridge,sleeve,11),(sleeve,tip,6),(tip,head,7),(bridge,tip,17),(sleeve,head,13)]:
        A=shape(a);B=shape(b);base=tree(A,0)
        for y in steps(-d,d,2*d*2):
            pairs=base.overlap(tree(B,y))
            if pairs:
                i,j=pairs[0]
                failures.append((a,b,y,len(pairs),A[0][list(A[1][i])].mean(axis=0),B[0][list(B[1][j])].mean(axis=0)))
                break
        print('SWEPT',a,b,d,'failures',failures[-1:],flush=True)
    rails=[o for o,f,_ in r.inst if f==11 and o.name.startswith('BW2_Crane_Rail')]
    assert len(rails)==56 and all(abs(o.dimensions.x-1)<.0001 for o in rails)
    for o,f,_ in r.inst:
        if f!=11:continue
        if o.name.startswith('BW3_Crane_Leg'):
            assert max(abs((o.matrix_world@V(q)).y) for q in o.bound_box)<7.5
        if o.name.startswith(('BW2_Crane_','BW3_Crane_')):continue
        pts=[o.matrix_world@V(v) for v in o.bound_box]
        if max(v.x for v in pts)<-20.1 or min(v.x for v in pts)>8.1:continue
        assert max(v.z for v in pts)<10.73,(o.name,max(v.z for v in pts))
    for k in (tip,head,'BW2_Crane_Hook'):
        o=next(o for o,f,_ in r.inst if f==11 and o.name.split('.')[0]==k)
        assert min((o.matrix_world@V(q)).z for q in o.bound_box)>10.73
    print('PASS raised hook, bridge travel, 56 rails, feet inside strip, deck/tub clearance',flush=True)
    assert not failures,failures
