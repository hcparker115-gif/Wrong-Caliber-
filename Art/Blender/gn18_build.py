import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from match_common import *
from gn18_parts import make
import numpy as np,subprocess
root=art/'ExportGuns18';out=art/'Concepts'/'Guns18';out.mkdir(parents=True,exist_ok=True)
w.EXPORT=str(root)
clear()
parts=make()
totals={};geo={};info={}
for k,p in parts.items():
    group=k.split('_')[0];n=p.name
    selected='all' in args or group in args or k in args
    if 'count' in args or ('build' in args and selected):
        o,layout=p.mesh();d=shape(o)
        print(k,d['tris'],d['bounds'],flush=True)
        assert min(f.area for f in o.data.polygons)>1e-13,k
        if 'build' in args and selected:
            w.export(o)
            if 'nomaps' not in args:
                subprocess.run(['python','-B',str(here/'gn18_maps.py'),n,str(p.size),str(root)],input=json.dumps(layout).encode(),check=True,stdout=sys.stdout,stderr=sys.stderr,creationflags=subprocess.IDLE_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW)
        bpy.data.objects.remove(o,do_unlink=True)
        totals[group]=totals.get(group,0)+d['tris']*(2 if k.startswith('Parallax_Eyes') else 1)
    if 'count' in args:continue
    obj=load(n,root);me=obj.data
    assert len(me.materials)==1 and len(me.uv_layers)==1 and obj.location.length<1e-5,n
    uv=np.array([tuple(b.uv) for b in me.uv_layers[0].data]).reshape(-1,3,2)
    a,b=(uv[:,1]-uv[:,0]).T;c,e=(uv[:,2]-uv[:,0]).T
    assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1 and np.min(abs(a*e-b*c))>1e-13,(n,np.min(abs(a*e-b*c)))
    data=shape(obj)
    if selected and 'build' in args:assert data['tris']==d['tris'] and np.max(abs(np.array(data['bounds'])-np.array(d['bounds'])))<.002,n
    pts=np.array([tuple(obj.matrix_world@v.co*100) for v in me.vertices])*[1,-1,1]
    geo[k]=(pts,[tuple(f.vertices) for f in me.polygons])
    info[k]=dict(tris=data['tris'],maps=p.size,bounds=[np.round(fn(pts,0),3).tolist() for fn in (np.min,np.max)])
    bpy.data.objects.remove(obj,do_unlink=True)
print('TOTALS',totals,flush=True)
if info:
    (out/'gn1-parts.json').write_text(json.dumps(info,indent=1))
if 'audit' in args:
    import gn18_fit
    gn18_fit.audit(geo,out)
if 'render' in args:
    import gn18_show
    gn18_show.draw(geo,root,out,args)
