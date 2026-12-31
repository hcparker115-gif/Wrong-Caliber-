import sys,os,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from match_common import *
from belt_spec import *
import belt_parts as m
import numpy as np
from mathutils.bvhtree import BVHTree
from itertools import product
i=prefix=args[0];assert i in sets
clear()
original=m.turned
def cylinder(k,p,profile,ax='Z',n=20,loop=False):
    return original(k,p,profile,ax,min(n,max(5,round(n*[1,.72,.46][m.s.lod]))),loop)
m.h.turned=m.turned=m.b.turned=cylinder
def log(*a):print('WC',*a,flush=True)
def bounds(o):
    pts=[o.matrix_world@V(k)*100 for k in o.bound_box]
    return [[round(f((1 if j!=1 else -1)*p[j] for p in pts),3) for j in range(3)] for f in [min,max]]
def test(p,o):
    me=o.data
    uv=np.empty(2*len(me.loops),np.float32);me.uv_layers.active.data.foreach_get('uv',uv)
    assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
    vs=np.array([v.co[:] for v in me.vertices])*100
    if p.routes:
        bvh=BVHTree.FromPolygons(vs,[list(f.vertices) for f in me.polygons],all_triangles=True)
        for r in p.routes:
            c=np.array(r['center'])*[1,-1,1];d=np.array(r['size'])*.5-.01
            pts=list(product([-1,1],repeat=3))
            faces=[[j for j,v in enumerate(pts) if v[k]==a] for a in (-1,1) for k in range(3)]
            hit=bvh.overlap(BVHTree.FromPolygons(c+d*np.array(pts),[[a,b,e,q] for a,b,q,e in faces]))
            inside=(np.abs(vs-c)<d).all(axis=1)
            if hit or inside.any():log('FAIL route',p.name,r['name'],vs[inside][:2],len(hit),[tuple(round(v*100,1) for v in me.polygons[f].center) for f,_ in hit[:3]])
    # Intersection graph of primitive bounds, including piers that land at or below grade.
    clusters=[];j=0
    for f in p.faces:
        if min(f)>=j:clusters.append([j,max(f)+1])
        j=max(j,max(f)+1);clusters[-1][1]=j
    lo=np.array([vs[a:b].min(0) for a,b in clusters]);hi=np.array([vs[a:b].max(0) for a,b in clusters])
    left=set(range(len(lo)))
    while left:
        group=[left.pop()]
        for idx in group:
            q=left.intersection(np.where(((lo<=hi[idx]+.08)&(hi>=lo[idx]-.08)).all(axis=1))[0])
            group.extend(q);left.difference_update(q)
        if lo[group,2].min()>.1 and not p.name.endswith('Vanes'):log('DETACHED',p.name,len(group),np.round(lo[group].min(0),1),np.round(hi[group].max(0),1))
def out(p,o,lod):
    name=p.name;folder=stage/name;folder.mkdir(exist_ok=True,parents=True)
    path=folder/('SM_'+name+('_LOD'+str(lod) if lod else '')+'.fbx')
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,mesh_smooth_type='FACE',use_tspace=True,apply_scale_options='FBX_SCALE_ALL',bake_anim=False)
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.import_scene.fbx(filepath=str(path),use_image_search=False)
    q,=bpy.context.selected_objects
    assert q.location.length<.0001 and len(q.data.materials)==1 and q.data.materials[0].name.startswith('M_'+prefix+'_Trim')
    assert len(q.data.uv_layers)==1 and len(q.data.polygons)==len(o.data.polygons)
    assert np.max(np.abs(np.array(bounds(q))-np.array(bounds(o))))<.02
    uv=np.empty(2*len(q.data.loops),np.float32);q.data.uv_layers.active.data.foreach_get('uv',uv)
    assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
    bpy.data.objects.remove(q,do_unlink=True)
if 'show' in args:
    from belt_show import show
    show(i)
    if 'pair' in args:
        clear();args.append('inside');show(i)
else:
    manifest={}
    for lod in range(3):
        for key,p in m.make(i,lod).items():
            if lod and manifest[p.name]['tris'][0]<=5000:continue
            n=sum(len(f)-2 for f in p.faces)
            if lod==0:manifest[p.name]=dict(note=p.desc,limit=p.limit,tris=[],boxes=p.boxes,routes=p.routes)
            rc=manifest[p.name];rc['tris'].append(n)
            log(p.name,lod,n,'OVER' if n>p.limit or (lod and n>=rc['tris'][-2]) else '')
            if i=='CX' and n<300:log('UNDER',p.name,n)
            assert p.boxes,p.name
            if 'count' in args:continue
            o=p.mesh();keymat="M_"+i+"_Trim"
            if keymat in bpy.data.materials:o.data.materials[0]=bpy.data.materials[keymat]
            else:o.data.materials[0].name=keymat
            assert len(o.data.polygons)==n
            if not lod:rc['bounds']=bounds(o)
            if not lod or 'all' in args:test(p,o)
            if 'build' in args:out(p,o,lod)
            bpy.data.objects.remove(o,do_unlink=True)
    if 'build' in args:(stage/(prefix+'.json')).write_text(json.dumps(manifest,indent=2),encoding='utf8')
    log('END',len(manifest))
    if 'build' in args and 'pair' in args:
        from belt_show import show
        clear();show(i);clear();args.append('inside');show(i)


