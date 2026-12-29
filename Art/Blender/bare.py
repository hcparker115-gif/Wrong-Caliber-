# The three starter guns as they lie on the issue bench: no hands, one mesh each. Reuses hand2.py unchanged.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, hand2 as h
h.glove = lambda o, *a, **k: bpy.data.objects.remove(o, do_unlink=True)
out = {'H9_1': 'Bare_9mm', 'H556_1': 'Bare_556', 'H12_1': 'Bare_12ga'}
def deliver(objs, name, limit, hero=()):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = out[name]
    while len(o.data.uv_layers) > 1: o.data.uv_layers.remove(o.data.uv_layers[-1])
    h.k.bake(o, 2048, 4); h.k.export(o); print('BARE', o.name, len(o.data.polygons), len(o.data.materials), flush=True); objs[:] = [o]
h.deliver = deliver
h.proof = lambda *a, **k: None
for n in sys.argv[sys.argv.index('--') + 1:]:
    if n in out: h.build(n)
