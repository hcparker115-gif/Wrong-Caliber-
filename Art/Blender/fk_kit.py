"""blender -b --factory-startup -t 5 -P Art/Blender/fk_kit.py -- [Kiosk Gunsmith Signal Hole] [--final] [--cached] [--sheet]
Use --count to inspect source mesh budgets, --front for a single work print.
"""
import sys, os, subprocess
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from fk_buildings import *
import fk_buildings as fk
from mathutils.bvhtree import BVHTree
import numpy as np

specs={'Kiosk':(130,180,283,-67,10,(1,.03,1.33),.8),
       'Gunsmith':(150,200,283,-66,10,(1.1,-.53,1.4),.86),
       'Signal':(150,150,283,-61,12,(.89,0,1.57),.92),
       'Hole':(210,210,6,-69,53,(.8,-.78,.03),.85)}
def init():
    w.reset();d.bits=[]
    bpy.context.scene.render.threads_mode='FIXED'
    bpy.context.scene.render.threads=5
    bpy.context.scene.render.image_settings.quality=96

def bake(name):
    keys[name]=sorted({k for o,k in d.bits})
    if '--cached' not in sys.argv or not (Path(w.EXPORT)/name/('T_'+name+'_BaseColor.png')).exists():
        subprocess.run(['python','-B',str(here/'fk_maps.py'),name,*keys[name]],check=True,
              creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    return assemble(name)

def verify(o,limit,dims):
    # Check the FBX in the game frame, including the chain sockets and their overhead clearance.
    name=o.name
    w.export(o);io.check(o,limit)
    bpy.ops.import_scene.fbx(filepath=str(Path(w.EXPORT)/name/('SM_'+name+'.fbx')),use_image_search=False)
    a,=bpy.context.selected_objects
    me=a.data
    pts=[a.matrix_world@v.co*100 for v in me.vertices]
    bounds=np.asarray([(v.x,-v.y,v.z) for v in pts])
    lo,hi=bounds.min(axis=0),bounds.max(axis=0)
    print('UE_CM',name,len(me.polygons),lo.round(4),hi.round(4),flush=True)
    assert np.isfinite(bounds).all() and all(abs(q-1)<1e-5 for q in a.scale)
    assert len(me.uv_layers)==len(me.materials)==1 and len(me.loops)==3*len(me.polygons)
    assert min(f.area for f in me.polygons)>1e-13
    uv=np.empty(len(me.loops)*2,dtype='f');me.uv_layers.active.data.foreach_get('uv',uv)
    assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
    dx,dy,dz=dims
    assert (lo>=[-dx-.001,-dy-.001,-.001]).all() and (hi<=[dx+.001,dy+.001,dz+.001]).all()
    if not name.endswith('_Lens'):
        assert np.allclose(lo,[-dx,-dy,0],atol=.001) and np.allclose(hi,[dx,dy,dz],atol=.001)
        if name!='FK_Hole':
            tree=BVHTree.FromPolygons(pts,[p.vertices[:] for p in me.polygons],all_triangles=True)
            for x in (-90,90):
                for y in (-110,110):
                    assert tree.ray_cast((x-10,y,273),(1,0,0),20)[0] is None
                    assert tree.ray_cast((x,y,283.1),(0,0,1),20)[0] is None
                    hit=tree.ray_cast((x,y,273),(0,0,1),10)[0]
                    assert hit is not None and abs(hit.z-278.5)<.02
    bpy.data.objects.remove(a,do_unlink=True)

def render(objs,name,yaw,pitch,focus,radius):
    final='--final' in sys.argv
    for suffix,angle,elevation in [('',yaw,pitch),('_reverse',yaw+180,pitch+10),('_close',yaw-15,pitch+1)]:
        if '--front' in sys.argv and suffix:continue
        close=suffix=='_close'
        w.render(objs,name+suffix+'.jpg',yaw=angle,pitch=elevation,
            res=(1280,960) if final else (704,528),samples=10 if final else 3,
            focus=focus if close else None,focus_radius=radius if close else None,fill=1.035,lens=67)

def build(k):
    init();rng.seed(187+sum(map(ord,k)))
    getattr(fk,k.lower())()
    name='FK_'+k;dx,dy,dz,*view=specs[k]
    parts=d.bits;objects=[];total=0;limit=2000 if k=='Hole' else 14000
    for lit in ([False] if k=='Hole' else [False,True]):
        d.bits=[(o,s) for o,s in parts if (s in ('bulb','amber','blind'))==lit]
        asset=name+('_Lens' if lit else '')
        if '--count' in sys.argv:
            bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
            n=sum(len(p.vertices)-2 for o,s in d.bits for p in o.evaluated_get(dg).data.polygons)
            print('COUNT',asset,n,flush=True);continue
        obj=bake(asset);objects.append(obj)
        total+=io.stats(obj,limit)
        if '--final' in sys.argv:verify(obj,limit,(dx,dy,dz))
    if '--count' in sys.argv:return
    assert total<=limit,(name,total)
    if '--check' not in sys.argv:render(objects,name,*view)

def sheet():
    init();objs=[]
    for k,y in [('Kiosk',-4.16),('Gunsmith',0),('Signal',4.02),('Hole',0)]:
        for suffix in ([''] if k=='Hole' else ['','_Lens']):
            name='FK_'+k+suffix
            bpy.ops.import_scene.fbx(filepath=str(Path(w.EXPORT)/name/('SM_'+name+'.fbx')),use_image_search=False)
            o,=bpy.context.selected_objects
            io.apply_maps(o,name)
            if suffix:
                nt=o.data.materials[0].node_tree
                bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
                nt.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])
                bs.inputs['Emission Strength'].default_value=1.4
            o.location=(4.0 if k=='Hole' else 0,y,0)
            objs.append(o)
    w.render(objs,'FK_sheet.jpg',yaw=-81,pitch=20,res=(2100,990),samples=12,fill=1.025,lens=84)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    pick=[a for a in args if a in specs]
    if '--sheet-only' not in args:
        for k in pick or specs:build(k)
    if '--sheet' in args or '--sheet-only' in args:sheet()
