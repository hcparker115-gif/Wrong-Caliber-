"""Review branch for the green boiler worker only. Never replace the first-pass wardrobe."""
import sys,os,json,bpy
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
exec(compile((HERE/'build.py').read_text().split('primary=sum(')[0],'hero_core','exec'))
import hero1_head as head
import hero1_cut as pattern,hero1_motion as motion,mesh,studio,gear,numpy as np
from mathutils import Euler
from studio import shot,clear
rig=motion;studio.rig=motion;gloves.rig=motion
OUT=ART/'ExportHero'/'Hero1'
OUT.mkdir(exist_ok=True)
parts=['Drill','Boiler','Ellis','Hide','Beacon','Tools','Mug','Shift','Rolltop']
def grey(n,a):
 new()
 if n=='Boiler':pattern.jacket(0,0)
 elif n=='Drill':pattern.trousers(0)
 elif n=='Ellis':head.worker()
 elif n=='Hide':
  import hero1_kit;hero1_kit.hand()
 elif n=='Shift':
  import hero1_kit;hero1_kit.boots()
 if n=='Ellis':
  for p in mesh.vs:
   w=sat((p.z-1.476)/.096);p.z-=.032*w;p.x+=.014*w;p.y*=1+.04*w
 o=finish(n,a)
 if n=='Ellis':reduce(o,.833)
 mat=bpy.data.materials.get('Clay') or bpy.data.materials.new('Clay');mat.diffuse_color=(.27,.265,.25,1);o.data.materials.append(mat)
 return o
def make_studio():
 studio.studio();sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.406,.34,.305,1)
 # Match the seamless paper backdrop and retain true contact occlusion on the deck.
 mat=studio.ground.data.materials[0];mat.use_nodes=True
 tree=mat.node_tree;nodes=tree.nodes;link=tree.links.new
 ao=nodes.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.55;ao.samples=5
 ao.inputs['Color'].default_value=(.406,.34,.305,1)
 em=nodes.new('ShaderNodeEmission');em.inputs['Strength'].default_value=.67
 output=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
 link(ao.outputs[0],em.inputs[0]);link(em.outputs[0],output.inputs['Surface'])
 for o in sc.objects:
  if o.type=='LIGHT':
   o.data.energy*=.77 if o.location.y<0 else .39
   if o.location.x<0:o.data.energy=405
   o.data.color=(1,.94,.84) if o.location.y<0 else (.92,.94,1)
def grey_sheet():
 make_studio()
 for j,angle in enumerate([0,90,35]):
  a=studio.actor(grey,parts[:4]+['Shift'],(0,.83*(j-1),0),angle,'Idle',.12)
  if j==0:
   bpy.context.view_layer.update()
   for o in a.children:
    if o.hide_render:continue
    me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=np.array([list(p.co*1000) for p in me.vertices]);print(o.name,v.min(0),v.max(0),flush=True)
    if o.name.startswith('Boiler'):
     print('shoulder span',np.ptp(v[(v[:,2]>1370)&(v[:,2]<1445),1]),flush=True)
 shot('Hero1_Clay',(0,0,.9),0,2,1410,1100,2.49,5)
if job=='grey':grey_sheet()
elif job=='profile':
 make_studio()
 for j,angle in enumerate([0,44,90]):
  a=studio.actor(grey,['Boiler','Ellis'],(0,.34*(j-1),0),angle,None)
  print([tris(o) for o in a.children],flush=True)
 shot('Hero1_Profile',(0,0,1.617),0,1,1620,654,1.03,6,False)
elif job=='drape':
 import hero1_drape
 hero1_drape.run()
else:
 exec(compile((HERE/'hero1_work.py').read_text(), 'hero1_work','exec'))
