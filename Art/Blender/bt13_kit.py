"""Bridge 13. Blender 5.3 background, -t 4. All model coordinates in cm, Blender Y = -UE Y."""
import sys,os,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import g12_kit as h
from fk_common import *
import numpy as np
args=h.args
limits=dict(Base=14000,Tower=16000,Wheelhouse=16000,Lens=2000,Ladder_Top=1200,Ladder_Mid=900,Ladder_Low=900,
            Mast=12000,Dish=4000,Lamp=3000,Lamp_Lens=300,Flag=1000)
lit={'lamp','blind','amber','bulb','port','stbd','cyan'}
def init():
    w.reset();d.bits=[]
    s=bpy.context.scene;s.render.threads_mode='FIXED';s.render.threads=4;s.render.image_settings.quality=96
def layout(ks):
    if 'view' in ks and 'brname' not in ks:ks=sorted(ks+['brname'])
    if 'brname' not in ks:return ks
    g=math.ceil(math.sqrt(len(ks)))
    if g*(g-1)<len(ks)-2:g+=1
    return sorted(set(ks)-{'brname','view'})+['iron']*(g*(g-1)-len(ks)+2)+['brname','view']+['cream']*(g-2)
def boards(a,ks):
    if 'brname' not in ks:return
    g=math.isqrt(len(ks));H=2048-2048*(g-1)//g
    for uv in a.data.uv_layers.active.data:
        u,v=uv.uv
        if v<1/g:
            j=int(u*g);assert j<2
            uv.uv=((12+(u*g-j-.04)/.92*2024)/2048,(H-(j+1)*(H//2)+6+(v*g-.04)/.92*(H//2-12))/2048)
def verify(o,n):
    me=o.data;v=h.points(o);f=np.array([p.vertices[:] for p in me.polygons])
    uv=np.asarray([x.uv[:] for x in me.uv_layers.active.data])
    assert len(me.uv_layers)==len(me.materials)==1 and min(p.area for p in me.polygons)>1e-13
    assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1 and np.isfinite(v).all()
    assert 0<len(f)<=limits[n[3:]] and len(me.loops)==3*len(f)
    _,idx=np.unique(v.round(3),axis=0,return_inverse=True)
    tri=np.sort(idx.reshape(-1)[f],axis=1)
    repeated=len(f)-len(np.unique(tri,axis=0))
    print('READBACK',n,len(f),v.min(0).round(4),v.max(0).round(4),'duplicates',repeated,flush=True)
    if repeated:
        _,first,count=np.unique(tri,axis=0,return_index=True,return_counts=True)
        print('DUPLICATE CENTRES',v[f[first[count>1]]].mean(1).round(2)[:26])
        raise AssertionError(n)
    if n in ('BT_Base','BT_Tower','BT_Wheelhouse','BT_Lens'):
        for mask,lim in [(v[:,2]<299.999,[200,160]),(v[:,2]>=299.999,[290,250])]:
            assert (abs(v[mask,:2])<=np.array(lim)+.001).all()
    return len(f)
def build(k):
    import bt13_house as house,bt13_gear as gear
    init();n='BT_'+k
    for p in (['Base','Tower','Wheelhouse'] if k=='Lens' else [k]):
        rng.seed(1311+sum(map(ord,p)))
        if p.startswith('Ladder'):gear.ladder(p.split('_')[1])
        elif hasattr(house,p):getattr(house,p)()
        else:getattr(gear,p)()
    d.bits=[(o,t) for o,t in d.bits if (t in lit)==k.endswith('Lens')]
    keys[n]=layout(sorted({t for o,t in d.bits}))
    if '--count' in args:
        bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        print('COUNT',n,sum(len(p.vertices)-2 for o,t in d.bits for p in o.evaluated_get(dg).data.polygons),keys[n],flush=True)
        return
    if '--cached' not in args:
        subprocess.run(['python','-B',str(here/'bt13_maps.py'),n,*keys[n]],check=True,
            creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    a=assemble(n);boards(a,keys[n])
    io.stats(a,limits[k]);w.export(a);io.check(a,limits[k]);verify(h.load(n),n)
if __name__=='__main__':
    for k in (list(limits) if 'all' in args else args):
        if k in limits:build(k)
