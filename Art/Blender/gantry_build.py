import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from match_common import *
import tempfile,subprocess,traceback,shutil,struct
from gantry_parts import make_all
from mathutils.bvhtree import BVHTree
import numpy as np
stage=Path(tempfile.gettempdir())/'wc-gantry-enamel-v2'
stage.mkdir(exist_ok=True)
folder=art/'Concepts'/'Drone'
clear()
reg=make_all()
w.EXPORT=str(stage)
def readback(n,root):
    ob=load(n,root);me=ob.data
    assert len(me.uv_layers)==1 and len(me.materials)==1+(n in ("DR_Controller","DR_Crate")) and ob.location.length<1e-5,n
    uv=np.array([tuple(p.uv) for p in me.uv_layers[0].data]).reshape(-1,3,2)
    a,b=(uv[:,1]-uv[:,0]).T;c,d=(uv[:,2]-uv[:,0]).T
    assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1 and np.min(abs(a*d-b*c))>1e-13,(n,np.min(abs(a*d-b*c)))
    return ob
def build():
    failed=[]
    for key,p in reg.items():

        if not ('all' in args or key in args or 'count' in args or not (stage/(p.name+'.json')).is_file()):continue
        try:
            n=p.name;ob,layout=p.mesh();data=shape(ob)
            if hasattr(p,'screen_start'):
                ob.data.materials.append(bpy.data.materials.new('M_DR_Controller_Screen'))
                for f in ob.data.polygons:
                    if min(f.vertices)>=p.screen_start:
                        f.material_index=1
                        if f.normal.z>.9:
                            for li in f.loop_indices:
                                q=ob.data.vertices[ob.data.loops[li].vertex_index].co*100
                                ob.data.uv_layers.active.data[li].uv=(.5-q.y/11.841,.5+(q.x-1)/8.571)
                assert sum(f.material_index for f in ob.data.polygons)==12
            if key=='Crate':
                label=bpy.data.materials.new('M_DR_Crate_Label')
                label.diffuse_color=(.22,.20,.155,1);label.metallic=.32;label.roughness=.58
                ob.data.materials.append(label)
                for f in ob.data.polygons:
                    q=f.center*100
                    if abs(abs(q.x)-43.42)<.01 and abs(f.normal.x)>.99 and abs(q.y)<7.51 and abs(q.z+25)<3.51:
                        f.material_index=1
                        for li in f.loop_indices:
                            v=ob.data.vertices[ob.data.loops[li].vertex_index].co*100
                            u=.5-(1 if v.x>0 else -1)*v.y/15
                            t=.5+(v.z+25)/7
                            ob.data.uv_layers.active.data[li].uv=(round(u),round(t))
                assert sum(f.material_index for f in ob.data.polygons)==4
            if key=='Display':
                for f in ob.data.polygons:
                    if f.normal.x<-.9:
                        for li in f.loop_indices:
                            q=ob.data.vertices[ob.data.loops[li].vertex_index].co*100
                            ob.data.uv_layers.active.data[li].uv=(.5-q.y/28.001,.5+q.z/23.001)
            print('MESH',key,data['tris'],p.limit,data['bounds'],flush=True)
            assert data['tris']<=p.limit,(key,data['tris'])
            assert all(f.area>1e-13 for f in ob.data.polygons),key
            if 'count' not in args:
                w.export(ob);bpy.data.objects.remove(ob,do_unlink=True)
                ob=readback(n,stage);test=shape(ob)
                if 'compare' in args:
                    original=load(n,dest)
                    def triangles(o):
                        pts=[tuple(round(c*100,5) for c in o.matrix_world@v.co) for v in o.data.vertices]
                        return sorted(tuple(sorted(pts[i] for i in f.vertices)) for f in o.data.polygons)
                    assert triangles(ob)==triangles(original),n
                    assert (ob.matrix_world.translation-original.matrix_world.translation).length<1e-7
                    print('UNCHANGED TRIANGLES',n,flush=True)
                    bpy.data.objects.remove(original,do_unlink=True)
                assert test['tris']==data['tris'] and np.max(abs(np.array(test['bounds'])-np.array(data['bounds'])))<.001
                if 'mesh' not in args:
                    subprocess.run(['python','-B',str(here/'gantry_maps.py'),n,str(p.size),str(stage)],input=json.dumps(layout).encode(),check=True,
                        creationflags=subprocess.CREATE_NO_WINDOW|subprocess.IDLE_PRIORITY_CLASS,stdout=sys.stdout,stderr=sys.stderr)
                (stage/(n+'.json')).write_text(json.dumps(test))
            bpy.data.objects.remove(ob,do_unlink=True)
        except Exception:
            traceback.print_exc()
            failed.append(key)
    assert not failed,failed
if 'build' in args:build()
if 'measure' in args:
    for n in 'City_Pad BW2_Pad BW_Rails_1 BW2_Rails BW3_Rails'.split():
        ob=load(n,dest if (dest/n).exists() else old)
        print(n,shape(ob))

if 'check' in args:
    from gantry_fit import checks
    checks(reg,dest if 'final' in args else stage,'strict' in args)
if 'check' in args and 'strict' in args and 'final' not in args:
    from gantry_fit import pose
    data={}
    for key,p in reg.items():
        q=readback(p.name,stage);item=shape(q);bpy.data.objects.remove(q,do_unlink=True)
        item['material']=[name.split('.')[0] for name in item['material']]
        item.update(maps=p.size,socket=p.socket,travel=p.motion,description=p.desc)
        data[p.name]=item
    assemblies={}
    for k in ('Crate','Grab','Survey','FuelCell','Hook'):
        for u in (False,True):
            a=pose(k,u)
            assemblies[k+('Plus' if u else '')]=dict(tris=sum(data['DR_'+n]['tris'] for n,_,_,_ in a.values()),
                sockets={tag:dict(mesh='DR_'+n,cm=list(v),basis=list(map(list,r)),parent=parent) for tag,(n,v,r,parent) in a.items()})
    (stage/'gantry.json').write_text(json.dumps(dict(axes='Blender X forward, Y left, Z up. Local cm. Basis rows.',parts=data,assemblies=assemblies),indent=2))
if 'show' in args:
    from gantry_show import show
    show(reg,dest if 'final' in args else stage,folder if 'final' in args else stage,args)
