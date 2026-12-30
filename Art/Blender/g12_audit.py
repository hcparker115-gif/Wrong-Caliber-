"""Independent readback of the Gun Stations kit. Does not write or alter FBXs."""
import sys,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import g12_kit as h
from g12_kit import *
import g12_review
items=['GS_Drum','GS_Chute']+['GS_'+c+'_'+p for c in ('50','40') for p in ('Yoke','Gun','Barrels')]
items+=['RR_'+p for p in ('Hull','Link','Wheel','Turret','Turret_Gun','Guild','Pirate','Guild_Lens','Pirate_Lens','Wreck')]
def check():
    fk.init();total=0
    active={}
    for n in items:
        o=load(n);active[n]=o
        v=points(o);f=np.array([p.vertices[:] for p in o.data.polygons])
        assert np.isfinite(v).all()
        _,vertex=np.unique(v.round(3),axis=0,return_inverse=True)
        tri=np.sort(vertex.reshape(-1)[f],axis=1)
        dup=len(f)-len(np.unique(tri,axis=0))
        print(n,len(f),'tris, repeated',dup,v.min(0).round(4),v.max(0).round(4),flush=True)
        assert dup==0,n
        total+=len(f)
    print('TOTAL',len(items),total,flush=True)
    y,g=[active['RR_'+p] for p in ('Turret','Turret_Gun')]
    base=bvh(y)
    for a in range(-8,66):
        g.location.z=.82;g.rotation_euler.y=-rd(a)
        bpy.context.view_layer.update()
        assert not base.overlap(bvh(g)),('turret interference',a)
    print('RR trunnion -8..65 every degree OK',flush=True)
    for c in ('50','40'):g12_review.review(c+'test',h)
    if '--png' in args:
        subprocess.run(['python','-B',str(here/'scenery_audit.py'),'--png',*items],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
if __name__=='__main__':check()
