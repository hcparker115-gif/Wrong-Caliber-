"""UV1 is a physically scaled 8 cm repeat. Each group of 128 in U selects
one surface. No detail sample contributes on metal, lenses or bare skin."""
import bpy,os
from pathlib import Path
from math import floor
from mathutils import Vector
def assign(me,name,group):
 density=me.uv_layers.new(name='Fibre')
 a=me.uv_layers['UVMap'].data;d=density.data
 for f in me.polygons:
  x,y=a[f.loop_start].uv;tile=int(x*4)+4*(3-int(y*4))
  pat=4
  if group=='Drill' and tile in (0,1,2,7,8,9,10,11,12,13,15):pat=0
  if group=='Drill' and tile==3:pat=3
  if group=='Leather':
   if tile in (1,2,3,8,10,12,13):pat=3
   if tile==0:pat=1
   if tile in (7,9,11,15):pat=0
  if group in ('Yard','Loader','Forge','Watch','Oxide'):
   if tile in (2,3,11) or (group=='Forge' and tile==14):pat=3
   if tile in (1,8,9,15):pat=0
  if group=='Head':
   if tile==0:pat=2
   if tile==3:pat=3
  axis=max(range(3),key=lambda k:abs(f.normal[k]));j,k=[n for n in range(3) if n!=axis]
  for i in f.loop_indices:
   p=me.vertices[me.loops[i].vertex_index].co
   d[i].uv=(p[j]*12.5+32+128*pat,p[k]*12.5+4)
 me.uv_layers.active_index=0;me.uv_layers[0].active_render=True
def nodes(m,sh,nn,out):
 n=m.node_tree.nodes;l=m.node_tree.links.new
 def node(t,x,y):
  a=n.new(t);a.location=(x,y);return a
 def calc(op,a,b,x,y):
  p=node('ShaderNodeMath',x,y);p.operation=op;l(a,p.inputs[0]);p.inputs[1].default_value=b;return p.outputs[0]
 def vop(op,a,b,x,y):
  p=node('ShaderNodeVectorMath',x,y);p.operation=op;l(a,p.inputs[0])
  if isinstance(b,float):p.inputs['Scale'].default_value=b
  elif b is not None:l(b,p.inputs[1])
  return p.outputs[0]
 uv=node('ShaderNodeUVMap',-2150,-1320);uv.uv_map='Fibre'
 split=node('ShaderNodeSeparateXYZ',-1950,-1150);l(uv.outputs[0],split.inputs[0])
 band=calc('FLOOR',calc('DIVIDE',split.outputs[0],128,-1750,-1130),0,-1550,-1130)
 strength=calc('LESS_THAN',band,3.9,-1350,-940)
 left=calc('MODULO',band,2,-1320,-1180);up=calc('FLOOR',calc('MULTIPLY',band,.5,-1320,-1400),0,-1130,-1380)
 offset=node('ShaderNodeCombineXYZ',-920,-1270);l(left,offset.inputs[0]);l(calc('SUBTRACT',up,1,-938,-1500),offset.inputs[1])
 rep=vop('FRACTION',uv.outputs[0],None,-1560,-1760)
 coord=vop('SCALE',vop('ADD',rep,offset.outputs[0],-710,-1570),.5,-520,-1570)
 image=node('ShaderNodeTexImage',-314,-1590);image.image=bpy.data.images.load(str(out/'Maps/Detail/T_Fibre_Normal.png'),check_existing=True)
 image.image.colorspace_settings.name='Non-Color';l(coord,image.inputs[0])
 fine=node('ShaderNodeNormalMap',6,-1380);fine.uv_map='Fibre';l(image.outputs[0],fine.inputs['Color'])
 l(calc('MULTIPLY',strength,.83,-488,-1065),fine.inputs['Strength'])
 geo=node('ShaderNodeNewGeometry',6,-1800)
 delta=vop('SUBTRACT',fine.outputs[0],geo.outputs['Normal'],240,-1380)
 comb=vop('NORMALIZE',vop('ADD',nn.outputs[0],delta,448,-910),None,660,-910)
 l(comb,sh.inputs['Normal'])
