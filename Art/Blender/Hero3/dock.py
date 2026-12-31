"""Modular conversion and common helpers for the four working-party rigs."""
import bpy,bmesh,os,json,sys
from pathlib import Path
from fabricate import *
import fabricate as fab
from mathutils.bvhtree import BVHTree
import hero1_motion as motion
from seams import smooth
keys=['Head','Torso','Arms','Hands','Legs','Feet','Belt']
core={'Head':['Hood','HardHat','Lamp','Goggles','Respirator','Filter_l','Filter_r'],'Torso':['Yoke','Sling'],'Arms':['Sleeves'],'Hands':['Glove_l','Glove_r'],'Legs':['Drill'],'Feet':['Boot_l','Boot_r'],'Belt':['Belt','Pouch','Cup','Chain','Clip','Rag']}
sockets=json.loads((out/'Sockets.json').read_text())
def split(body):
 # Separate the yoke on the actual shared set-in seam. Classify all trim
 # islands by their skin influences so the rolled cuffs go with the sleeves.
 bm=bmesh.new();bm.from_mesh(body.data);bm.faces.index_update()
 uv0=bm.loops.layers.uv['UVMap'];vg=bm.verts.layers.deform.active
 todo=set(bm.faces);outer=set();selvage=set()
 while todo:
  f=todo.pop();island=[f]
  for face0 in island:
   for ed in face0.edges:
    for neighbor in ed.link_faces:
     if neighbor in todo:todo.remove(neighbor);island.append(neighbor)
  if len(island)>10000:
   for face0 in island:
    a,b=face0.loops[0][uv0].uv
    if int(a*4)+4*(3-int(4*b)) in (1,9,10,11):outer.add(face0.index)
  elif len(island)<140 and all(v.co.x<-.042 and 1.126<v.co.z<1.231 for f in island for v in f.verts):
   # The old turned rear pocket facing is unsupported after the armscye split.
   print('trimmed rear facing',len(island),flush=True)
   selvage.update(f.index for f in island)
  elif any('arm_' in body.vertex_groups[idx].name or 'hand_' in body.vertex_groups[idx].name for idx in island[0].verts[0][vg].keys()):
   outer.update(f.index for f in island)
 bm.free()
 for key in ['Yoke','Sleeves']:
  ob=body.copy();ob.data=body.data.copy();ob.name=key;ob.data.name=key;bpy.context.collection.objects.link(ob)
  bm=bmesh.new();bm.from_mesh(ob.data);bm.faces.index_update()
  bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index in selvage or (f.index in outer)!=(key=='Sleeves')],context='FACES')
  edges=[e for e in bm.edges if e.is_boundary]
  print('seam',key,len(edges),flush=True)
  assert len(edges)==128
  # Both sides have matching rim positions and identical weights. An inward
  # turned lip closes each surface independently for lower-detail swaps.
  ret=bmesh.ops.extrude_edge_only(bm,edges=edges)['geom']
  for v in ret:
   if isinstance(v,bmesh.types.BMVert):
    c=V((0,copysign(.189,v.co.y),1.395));v.co=v.co.lerp(c,.18)
    v.co.y+=copysign(.011 if key=='Yoke' else -.011,v.co.y) if key=='Yoke' else -copysign(.011,v.co.y)
  bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary])
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bmesh.ops.triangulate(bm,faces=list(bm.faces))
  for layer in bm.loops.layers.uv.values():
   for f in bm.faces:
    if all(l[layer].uv.length_squared<1.e-9 for l in f.loops):
     for l in f.loops:l[layer].uv=uv(0,.5+l.vert.co.x*1.75,.5+(l.vert.co.z-1.4)*1.75)
  signed(bm,True);bm.to_mesh(ob.data);bm.free();ob.data.update()
  parts[key]=ob
  # A very light reduction to the cloth, leaving all fitted gear unchanged.
  if key=='Sleeves':continue
  select(ob);md=ob.modifiers.new('Ease internal hems','DECIMATE');md.ratio=.89
  bpy.ops.object.modifier_move_to_index(modifier=md.name,index=0);bpy.ops.object.modifier_apply(modifier=md.name)
  bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4);bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL',lock_active=False)
 bpy.data.objects.remove(body,do_unlink=True)
def cleanpose(arm):
 arm.animation_data_clear()
 if 'AirLine_Clearance' in arm:arm['AirLine_Clearance']=0.
 if 'Hide_Splay' in arm:
  import apron
  apron.pose(arm,'Bind',0)
 for p in arm.pose.bones:p.matrix_basis=Matrix.Identity(4)
 for k in list(arm.keys()):
  if k in ('Cup_Forward','Cup_Back','Chain_Forward','Chain_Back','Pouch_Lift','Rag_Down','Rag_Clear','Rag_Half'):arm[k]=0.
 bpy.context.view_layer.update()
def setup(arm):
 global rig
 rig=arm;fab.rig=arm;cleanpose(arm)
 for ob in list(bpy.context.scene.objects):
  if ob.type=='LIGHT' or ob.name.startswith('Shadow catcher'):bpy.data.objects.remove(ob,do_unlink=True)
 for key in sockets:parts[key]=bpy.data.objects[key]
 for material in bpy.data.materials:mats[material.name]=material
 split(parts.pop('Boiler'))
 for key in ('Yoke','Sleeves'):anchors[key]=dict(sockets['Boiler'])
 for key in parts:
  if key in sockets:anchors[key]=sockets[key]
 bpy.context.view_layer.update()
def surface(key):
 o=parts[key]
 return BVHTree.FromPolygons([v.co*1000 for v in o.data.vertices],[f.vertices[:] for f in o.data.polygons])
def attach(name,slot,socket,group='Yard',project=True):
 ref=sockets[socket];key=code+'_'+name
 ob=close(key,ref['bone'],ref['position_mm'],group);anchors[key]['socket']=ref['socket'];ob['socket']=ref['socket'];ob['kit_slot']=slot
 if group in ('Yard','Loader','Forge','Watch','Oxide') and project:
  # Constant scale for bindings and turned hardware. Large formed panels
  # retain the cloth maker's continuous UVs from the drafting grid.
  me=ob.data;layer=me.uv_layers[0].data
  for f in me.polygons:
   a,b=layer[f.loop_start].uv;tile=int(a*4)+4*(3-int(b*4))
   if name=='FlipShield' and tile==0:
    for li in f.loop_indices:
     p=me.vertices[me.loops[li].vertex_index].co
     layer[li].uv=uv(0,.5+copysign(.485*atan2(abs(p.y),p.x)/1.93,p.y),sat((p.z-1.483)/.274))
    continue
   if name=='Bellows' and tile==4:continue
   if code=='04' and name in ('Gauntlets','FP_Gauntlet') and tile==3:continue
   if tile in (0,1,7,8,11,14,15) and project!='all':continue
   sample=.074 if tile in (5,6,10,13) else .175
   axis=max(range(3),key=lambda i:abs(f.normal[i]));u,v=[i for i in range(3) if i!=axis]
   def axisuv(p):return .02+.96*abs((p/sample+1.337)%2-1)
   for i in f.loop_indices:
    p=me.vertices[me.loops[i].vertex_index].co;layer[i].uv=uv(tile,axisuv(p[u]),axisuv(p[v]))
 if slot=='FP':ob.hide_render=True;ob.hide_set(True)
 else:slots[slot].append(key)
 return ob
def base(number):
 global code,slots
 code=number
 slots={k:v.copy() for k,v in core.items()};slots['Head']=['Hood'];slots['Torso']=['Yoke']
def finish():
 keep=sum(slots.values(),[])
 for k in list(parts):
  if k not in keep and not k.startswith('FP_') and '_FP_' not in k:
   bpy.data.objects.remove(parts.pop(k),do_unlink=True);anchors.pop(k,None)
 for k in parts:parts[k]['kit_slot']=next((s for s,items in slots.items() if k in items),'FP')
 bpy.context.view_layer.update()
 print('dressed',sum(tris(parts[k]) for k in keep),{s:sum(tris(parts[k]) for k in items) for s,items in slots.items()},flush=True)
def studset(p,n,r,b,t=6,count=10):
 n=V(n).normalized();p=V(p)
 lathe(p,n,[(-1.8,r*.86),(.2,r),(1.3,r*.94),(2.5,r*.56)],t,b,count)
def hemline(pts,n,b,t=2,r=2.1,seam=True):
 path=[V(p) for p in pts]
 tube(path,r,t,b,5)
 if seam:sewing([q+V(n) for q in path],.77,9,b,9)
def buckle(p,u,v,b,width=38,height=31,r=3):
 u=V(u).normalized();v=V(v).normalized();p=V(p);n=u.cross(v).normalized()
 frame(p,u,v,width,height,r,6,b,7,5)
 tube([p-u*(width*.5),p+u*(width*.5)],r*.95,6,b,7)
 tube([p-n*1.5,p+n*(r+1.7),p+v*(height*.5)+n*r,p+v*(height*.5+1.6)+n*1.4],r*.7,6,b,6)
def weltband(center,axis,span,radii,b,tag=2,N=24):
 c=V(center);d=V(axis).normalized();u=d.orthogonal().normalized();v=d.cross(u)
 rings=[[c+z*d+(u*cos(a)+v*sin(a))*(r+sin(3*a+.13*z)*1.5) for a in sampleloop(N)] for z,r in zip(span,radii)]
 skin(rings,tag,b)
 for ring in [rings[1],rings[-2]]:wire(ring,1.65,2,b,5)
 return rings
def captoe(s,tag=2,wide=False):
 # Spline under a safety toe welt on the common last.
 b=lambda q:blend('foot'+side(s),'ball'+side(s),(q.x-68)/97)
 rows=[]
 for j,(x,r,z,h) in enumerate([(125,58,71,29),(130,63,71,32),(147,62,71,31),(164,58,71,29),(179,50,72,26),(189,41,72,22),(196,30,72,18),(200,16,72,12)]):
  row=[V((x,s*(113-5*sat((x-124)/73))+r*sp(sin(a),.69),z+h*sp(cos(a),.61))) for a in sampleloop(20)]
  rows.append(row)
 skin(rows,tag,b);wire(rows[1],2,5 if wide else 2,b,5)
 for k in signs:studset((146,s*111+k*61,66),k*Y,3.8,b,6)
def snapcurve(path,r,tag,b,n=8):tube(smooth([V(q) for q in path],False),r,tag,b,n)

def undercoat(scale=.88,neck=True,plain=False):
 # Keep the exact armscye, remove only the loose cut pieces replaced by the bib.
 ob=parts.pop('Yoke');k=code+'_Undercoat';ob.name=k;ob.data.name=k
 bm=bmesh.new();bm.from_mesh(ob.data)
 unseen=set(bm.verts);delete=[]
 while unseen:
  v=unseen.pop();isle=[v]
  for q in isle:
   for e in q.link_edges:
    other=e.other_vert(q)
    if other in unseen:unseen.remove(other);isle.append(other)
  if len(isle)>3400:
   for q in isle:
    p=q.co
    t=sat((p.z-.99)/.071)*sat((1.49-p.z)/.085)*sat((.179-abs(p.y))/.037)
    p.x*=1-(1-scale)*t if p.x>0 else 1-.04*t
    p.y*=1-(1-scale)*.93*sat((p.z-1.005)/.046)*sat((1.32-p.z)/.11)
   continue
  c=sum((v.co for v in isle),V((0,0,0)))/len(isle)
  if abs(c.y)>.153 and c.z>1.285:continue
  if c.z>1.394 and not neck:continue
  if c.x>0 or (neck and c.z>1.4) or plain or (c.z>1.09 and abs(c.y)>.137):delete+=isle
 bmesh.ops.delete(bm,geom=delete,context='VERTS');bm.to_mesh(ob.data);bm.free();ob.data.update()
 parts[k]=ob;anchors[k]=anchors.pop('Yoke');slots['Torso'][0]=k;ob['kit_slot']='Torso'
 return ob
def mitts(variant):
 begin()
 for s in signs:
  b=mesh.arm(s)
  c=V((61,345*s,939));axis=V((-.22,-s*.19,1)).normalized()
  rings=weltband(c,axis,[-32,-21,-13,-8,11,24,41,53,59,62],[41,47,49,49,48,46,48,51,51,47],b,variant,24)
  sewing(rings[6]+[rings[6][0]],.67,9,b,14)
  line=[r[12] for r in rings]
  tube(line,1.5,2,b,5)
 gauntlets=attach('Gauntlets','Hands','Glove_r',project='all')
 for v in gauntlets.data.vertices:
  q=v.co
  if q.y<0 and q.y>-.319:q.y=-.319+(q.y+.319)*.54
 gauntlets.data.update()
def fpmitten(tag):
 begin()
 for s in signs:
  b='hand'+side(s);wr=V((226,0,-36) if s>0 else (-4,0,-66))+V((-5,69,-23) if s>0 else (-69.8,-23,-5))
  d=(V((-448,225 if s>0 else -190,-267))-wr).normalized()
  weltband(wr,d,[19,31,47,63,83,98,105,109],[36,45,45,42,47,50,50,48],b,tag,20)
 attach('FP_Gauntlet','FP','FP_Hide',project='all')
def shoeguard(title,tag):
 begin()
 for s in signs:captoe(s,tag,True)
 attach(title,'Feet','Boot_r',project='all')

def carrier(z=1041):
 return V((-61,201,z)),V((-.38,.924,0)),V((.924,.38,0)),Matrix.Rotation(.39,3,'Z')
def beltloop(c,n,u,t=2,width=22,b='pelvis'):
 p=V(c)
 stripe([p+n*9-Z*25,p+n*13+Z*19,p+n*7+Z*27,p-n*23+Z*24,p-n*24-Z*10],width,t,b,u,5)
 studset(p+n*16-Z*14,n,4,b)
def bound_panel(rows,delta,t,b,edgetag=2,rad=1.8):
 rim=sheet(rows,delta,t,b)
 wire(rim,rad,edgetag,b,5)
 return rim
def mmray(key,origin,direction):
 h=surface(key)
 def at(p):
  q=h.ray_cast(V(p),V(direction),1800)[0]
  return q
 return [at(q) for q in origin]
def snapbelt(c,n,r,t,b='pelvis'):
 n=V(n).normalized()
 lathe(c,n,[(-2,r*.89),(-.3,r),(2,r),(4,r*.86),(5,r*.72)],t,b,18)
 studset(V(c)+n*5,n,r*.35,b,5)
