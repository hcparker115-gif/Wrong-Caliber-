"""Build one or more named assets, optionally stage shots of the reimported models."""
import sys, subprocess, os, importlib
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import fk_kit as fk, g12_station as guns
from fk_common import *
import numpy as np
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]
def build(n):
    fk.init();rng.seed(1210+sum(map(ord,n)))
    if n.startswith('RR_'):
        mod=importlib.import_module('g12_rig')
        getattr(mod,n[3:].lower())()
        limit={'RR_Hull':25000,'RR_Wreck':25000,'RR_Link':1000,'RR_Wheel':2200}.get(n,18000)
    elif n=='GS_Chute':
        guns.chute();limit=699
    elif n=='GS_Drum':
        guns.drum();limit=8000
    else:
        _,cal,p=n.split('_')
        getattr(guns,p.lower())(cal=='40')
        limit=dict(Yoke=12000,Gun=14000,Barrels=5000)[p]
    keys[n]=sorted(set(k for o,k in d.bits))
    if '--count' in args:
        bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        print('COUNT',n,sum(len(p.vertices)-2 for o,k in d.bits for p in o.evaluated_get(dg).data.polygons),keys[n],flush=True)
        return
    if '--cached' not in args:
        subprocess.run(['python','-B',str(here/'g12_maps.py'),n,*keys[n]],check=True,
            creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    a=assemble(n)
    io.stats(a,limit)
    w.export(a);io.check(a,limit)
    a.hide_render=True
    obj=load(n);pts=points(obj)
    print('BOUNDS',n,len(obj.data.polygons),pts.min(0).round(4),pts.max(0).round(4),flush=True)
    if n=='GS_Drum':
        assert np.allclose(pts.min(0),[-180,-180,0],atol=.001) and np.allclose(pts.max(0),[180,180,200],atol=.001)
        tree=bvh(obj)
        for j in range(4):
            rot=Matrix.Rotation(j*pi/2,3,'Z')
            for y in (-29.9,0,29.9):
                for z in (25.1,45,64.9):
                    assert tree.ray_cast(rot@V((185,y,z)),rot@V((-1,0,0)),27)[0] is None
            rot=Matrix.Rotation(pi/4+j*pi/2,3,'Z')
            assert tree.ray_cast(rot@V((181,-12,184)),rot@V((0,1,0)),24)[0] is None
    if '--solo' in args:shot([obj],n,-48,22)
def points(o):
    return np.array([(p.x,-p.y,p.z) for p in (o.matrix_world@v.co for v in o.data.vertices)])*100
def bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co*100 for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons],all_triangles=True)
def load(n,loc=O,rot=O):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.fbx(filepath=str(Path(w.EXPORT)/n/('SM_'+n+'.fbx')),use_image_search=False)
    o,=bpy.context.selected_objects
    me=o.data
    assert len(me.uv_layers)==len(me.materials)==1 and o.location.length<.00001
    if n.startswith(('GS_', 'RR_', 'R2_')):assert min(p.area for p in me.polygons)>1e-13 and len(me.loops)==3*len(me.polygons)
    assert max(abs(v-1) for v in o.scale)<1e-5
    uv=np.asarray([l.uv[:] for l in me.uv_layers.active.data])
    if n.startswith(('GS_','RR_', 'R2_')):assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
    io.apply_maps(o,n)
    if n.endswith('_Lens'):
        nt=me.materials[0].node_tree
        bs=next(v for v in nt.nodes if v.type=='BSDF_PRINCIPLED')
        nt.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=1.6
    o.location=V(loc)*.01;o.rotation_euler=tuple(map(rd,rot))
    bpy.context.view_layer.update()
    return o
def shot(obs,name,yaw,pitch,size=(1280,900),**kw):
    if '--draft' in args:size=tuple(round(x*.65) for x in size)
    bpy.context.scene.cycles.max_bounces=2
    w.render(obs,name+'.jpg',yaw=yaw,pitch=pitch,res=size,samples=3 if '--draft' in args else 5,fill=1.045,lens=kw.pop('lens',70),**kw)
if __name__=='__main__':
    for n in args:
        if n.startswith(('GS_','RR_')):build(n)
        if n.startswith('view'):importlib.import_module('g12_review').review(n[4:],sys.modules[__name__])
