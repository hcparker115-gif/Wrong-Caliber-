"""Upstairs | Blender 5.3, UE centimetres, negate Y when modelling."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bt13_kit as bt
from bt13_kit import *
limits=dict(Gallery=9000,Gallery_Rail=4000,Gallery_End=1000,Lift=5000,Trough=2500,
    Ladder_Top=800,Ladder_Mid=600,Ladder_Low=600,StreetLamp=1750,StreetLamp_Lens=250,
    Bunting=2000,Sign=1500,Bench=1500,Planter=1500,PostBox=1500,Cradle=5000,Davit=1500,
    Train_Loco=9000,Train_Wagon=6000,Train_Claw=2000,Train_Lens=400)
bt.limits=limits
def build(k):
    import up15_models as models
    bt.limits=limits
    init()
    n='UP_'+k
    rng.seed(1500+sum(map(ord,k)))
    getattr(models,k)()
    keys[n]=layout(sorted({t for o,t in d.bits}))
    if '--count' in args:
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        print('COUNT',n,sum(len(p.vertices)-2 for o,t in d.bits for p in o.evaluated_get(dg).data.polygons),keys[n],flush=True)
        return
    if '--cached' not in args:
        subprocess.run(['python','-B',str(here/'up15_maps.py'),n,*keys[n]],check=True,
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
        for n in 'BW3_Rails BW3_Plot BW2_Lift BW2_Lift_Bucket BW2_Edge2_100 BW2_Edge2_100_Surface_A BW2_Pad BW_Tub BW_Ramp_4 BT_Tower BT_Ladder_Top BW_Station GS_Drum GS_Chute GS_50_Gun Auto_Base Auto_Yoke Auto_50 BW_Down_Base BW_Crate'.split():
            o=h.load(n)
            v=h.points(o)
            print('REF',n,len(o.data.polygons),v.min(0).round(3),v.max(0).round(3),flush=True)
            if n=='BW3_Rails':
                print('REF side centre X',np.unique(v[(abs(v[:,0])<215)&(v[:,1]>1500),0].round(1))[:75])
    for k in (limits if 'all' in args else args):
        if k in limits:build(k)
