"""Run sv16_maps.py in system Python first. Build & read back the static kit in Blender."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sv16_models import *
import bt13_kit as bt
out=here.parent/'Concepts'/'Salvage'
limits={k:2500 if k in stock+fixtures else 1600 if kind(k) in ('Mount','Barrel') else 1100 for k in models}
bt.limits=limits
def init16():
    bpy.ops.wm.read_factory_settings(use_empty=True);d.bits=[]
    bpy.context.scene.unit_settings.system='METRIC'
def key(p):return tuple(round(v*100000) for v in p)
def build(k):
    init16()
    n='SV_'+k
    generate(k)
    keys[n]=palette(k)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    mobile={key(o.matrix_world@v.co*.01) for o,t in d.bits if o.get('slide') for v in o.evaluated_get(dg).data.vertices}
    a=assemble(n)
    if mobile:
        attr=a.data.color_attributes.new(name='SV_Slide',type='BYTE_COLOR',domain='POINT')
        a.data.color_attributes.active_color=attr
        for v in a.data.vertices:attr.data[v.index].color=(float(key(v.co) in mobile),0,0,1)
        assert {key(v.co) for v in a.data.vertices if attr.data[v.index].color[0]>.5}==mobile
    print('BUILT',k,len(a.data.polygons),flush=True)
    io.stats(a,limits[k])
    w.export(a)
    io.check(a,limits[k])
    o=h.load(n);verify(o,n)
    if mobile:assert o.data.color_attributes.active_color
if __name__=='__main__':
    bad=[]
    for k in models if 'all' in args else args:
        try:build(k)
        except Exception:
            import traceback
            bad.append(k);traceback.print_exc()
    assert not bad,bad
