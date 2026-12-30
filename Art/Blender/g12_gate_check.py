"""Rebuild only the gate and compare the FBX loops to the pre-build binary."""
import sys,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import r2_kit as r
from r2_kit import *
def read():
    fk.init()
    bpy.ops.import_scene.fbx(filepath=str(Path(w.EXPORT)/'R2_Gate'/'SM_R2_Gate.fbx'),use_image_search=False)
    a,=bpy.context.selected_objects
    me=a.data
    pts=np.array([a.matrix_world@p.co for p in me.vertices])
    verts=pts[[loop.vertex_index for loop in me.loops]]
    uv=np.array([e.uv[:] for e in me.uv_layers.active.data])
    return a,verts,uv
_,pts,uv0=read()
sys.argv.extend(['--final','--check'])
r.build('Gate')
a,pts2,uv=read()
assert np.allclose(pts,pts2,atol=1.e-5)
sign=(uv[:,1]<.2)&(uv[:,0]>.2)
assert sum(sign)==72 and np.array_equal(uv0[~sign],uv[~sign])
print('V2 identical other UV loops',sum(~sign),'new span',np.ptp(uv[sign],axis=0)*2048,flush=True)
io.apply_maps(a,'R2_Gate')
bpy.context.scene.cycles.max_bounces=2
for yaw,dist,half,key in [(-84,40,14.7,'R2_Gate_deck'),(96,60,12.8,'R2_Gate_v2_reverse')]:
    r.shot([a],key,yaw,(0,0,8),dist,6,half,2.95,True)
w.render([a],'R2_Gate_v2_sign.jpg',yaw=-89,pitch=-8,focus=(1.50,0,13.4),focus_radius=2.47,lens=81,res=(1510,450),samples=5)
w.render([a],'R2_Gate.jpg',yaw=-79,pitch=17,fill=1.06,res=(1120,784),samples=5)
