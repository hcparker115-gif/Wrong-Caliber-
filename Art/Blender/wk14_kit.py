"""WK14. Scripted centimetre-space models, Blender Y is negative ship Y."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bt13_kit as bt
from bt13_kit import *
import os
limits=dict(Press=22000,Press_Ram=2000,Press_Wheel=1500,Pocket=2500,Press_Lens=1000,
            Assembly=16000,Assembly_Arm=1500,Assembly_Fore=1500,Assembly_Lens=600,
            Barrel_Short=1000,Barrel_Long=1000,Receiver=1000,Drum=1000)
bt.limits=limits
lit={'bulb','amber','fire','milk','signal'}
stations=(-188,25,238)
def run(k):
    import wk14_models as models
    init()
    n='WK_'+k
    part=k.removesuffix('_Lens')
    rng.seed(1400+sum(map(ord,part)))
    getattr(models,part)()
    d.bits=[(o,t) for o,t in d.bits if (t in lit)==k.endswith('_Lens')]
    keys[n]=layout(sorted({t for o,t in d.bits}))
    if '--count' in args:
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        print('COUNT',n,sum(len(p.vertices)-2 for o,t in d.bits for p in o.evaluated_get(dg).data.polygons),keys[n],flush=True)
        return
    if '--cached' not in args:
        subprocess.run(['python','-B',str(here/'wk14_maps.py'),n,*keys[n]],check=True,
            creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    a=assemble(n)
    boards(a,keys[n])
    io.stats(a,limits[k])
    w.export(a)
    io.check(a,limits[k])
    verify(h.load(n),n)

if __name__=='__main__':
    if 'reference' in args:
        init()
        for n in ('BW_Belt100','BW_Belt100_Surface','GS_Chute','GS_40_Barrels','GS_50_Gun','GS_Drum','BW3_Plot','BT_Base','City_House','RR_Guild'):
            o=h.load(n)
            v=h.points(o)
            print(n,len(o.data.polygons),v.min(0).round(3),v.max(0).round(3))
    for k in (limits if 'all' in args else args):
        if k in limits:run(k)
