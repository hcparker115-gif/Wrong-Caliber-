from pathlib import Path
import bpy,sys,math,json
from mathutils import Vector as V,Matrix
from math import pi,cos,sin,tau
import wckit as w,scenery_io as io
here=Path(__file__).resolve().parent
art=here.parent
old=art/'Export'
dest=art/'ExportMatch'
proof=art/'Concepts'/'MatchGuns'
proof.mkdir(exist_ok=True,parents=True)
args=sys.argv[sys.argv.index('--')+1:]
deck='BW_Tub BW_Station BW_Rails_1 City_Panel BW_Belt100 BW_Belt100_Surface BW_Edge100 BW_Edge100_Surface BW2_Lift BW2_Lift_Bucket BW_Hull'.split()
gun='SV_762_B1_Action SV_762_B1_Barrel SV_Mount_Steady SV_Frame SV_Sight_Scope SV_Feed_Box SV_Cool_Loop SV_Trip_Lever SV_End_Brake'.split()
names=deck+gun
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system='METRIC'
def load(name,root):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.fbx(filepath=str(root/name/('SM_'+name+'.fbx')),use_image_search=False)
    a,=bpy.context.selected_objects
    return a
def shape(a):
    me=a.data; me.calc_loop_triangles()
    p=[a.matrix_world@v.co for v in me.vertices]
    return dict(tris=len(me.loop_triangles),bounds=[[round(f(v[i] for v in p)*100,5) for i in range(3)] for f in (min,max)],
        uv=[x.name for x in me.uv_layers],material=[m.name for m in me.materials],colors=[x.name for x in me.color_attributes])
