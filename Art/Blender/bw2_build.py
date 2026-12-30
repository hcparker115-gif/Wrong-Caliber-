"""Hull 02. Extend the Breakwater swatch exporter for independently moving A/B ribbons."""
import sys,os,importlib
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bw_kit import *
def pack_asset(name,make,limit,size):
    w.reset();random.seed(79);result=make()
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    parts=[a for a in bpy.context.scene.objects if 'swatch' in a]
    keys=sorted({a['swatch'] for a in parts});tiles=ceil(sqrt(len(keys)))
    rebuild='--cached' not in sys.argv or not (art/'Export'/name/('T_'+name+'_Normal.png')).exists()
    if rebuild:
        proc=subprocess.Popen(['python','-B',str(here/'bw2_maps.py'),name,str(size),*keys],creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    if '_Surface' in name:v,f,uv=result
    else:
        v=[];f=[];uv=[];step=(size//tiles)/size;rng=random.Random(47)
        for o in parts:
            ev=o.evaluated_get(dg);me=ev.to_mesh();idx=len(v);a=o.matrix_world
            local=[q.co.copy() for q in me.vertices];v.extend(a@q for q in local)
            row,col=divmod(keys.index(o['swatch']),tiles)
            for face in me.polygons:
                ids=face.vertices[:];f.append([j+idx for j in ids])
                n=face.normal;axis=max(range(3),key=lambda j:abs(n[j]));i,j=((1,2),(0,2),(0,1))[axis]
                u=[local[t][i] for t in ids];z=[local[t][j] for t in ids]
                u0,z0=min(u),min(z);du,dz=max(max(u)-u0,1e-8),max(max(z)-z0,1e-8)
                scale=max(du,dz,.26 if size<4096 else .85)
                su,sv=.924*(du/scale)**.72,.924*(dz/scale)**.72
                ou=col+.038+rng.random()*(.924-su);ov=row+.038+rng.random()*(.924-sv)
                if rng.random()<.5:ou+=su;su=-su
                uv.extend([((ou+(x-u0)*su/du)*step,1-(ov+(1-(y-z0)/dz)*sv)*step) for x,y in zip(u,z)])
            ev.to_mesh_clear()
        for o in parts:bpy.data.objects.remove(o,do_unlink=True)
    a=io.mesh(name,v,f,uv,38);bm=bmesh.new();bm.from_mesh(a.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(a.data);bm.free();a.data.update()
    bpy.context.view_layer.update()
    if rebuild:assert proc.wait()==0
    print(name,len(a.data.polygons),'triangles, degenerates',[[tuple(a.data.vertices[q].co) for q in f.vertices] for f in a.data.polygons if not f.area][:2],flush=True)
    assert all(p.area>0 for p in a.data.polygons),name+' has a collapsed face'
    io.stats(a,limit);io.apply_maps(a,name);w.export(a);io.check(a,limit)

if __name__=='__main__':
    batch,*pick=sys.argv[sys.argv.index('--')+1:]
    table=importlib.import_module('bw_kit_'+batch.lower()).table
    for k,val in table.items():
        if not [i for i in pick if not i.startswith('--')] or k in pick:
            pack_asset(('BW3_' if batch.upper() in ('L','M','N') else 'BW2_')+k,*val)
