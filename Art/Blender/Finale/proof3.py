"""Batch three review. Geometry from the shipping binaries. Old fittings in muted shipyard colours."""
from proof2 import *
import motion3 as m
cache={}
def add(n,p=zero,yaw=0,pitch=0,material=None):
 root=old if not n.startswith(('FG_','FW_','FN_')) else out
 if n in cache:
  o=cache[n].copy();bpy.context.collection.objects.link(o)
 else:
  o=load(n,root);o.data.transform(o.matrix_world);o.matrix_world=M.Identity(4);cache[n]=o
  if material:
   o.data.materials.clear();o.data.materials.append(material)
  else:
   w.EXPORT=str(root);io.apply_maps(o,n)
   if n.endswith('_Lens'):
    bs=next(n for n in o.data.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Emission Color'].default_value=(.48,1,.8,1);bs.inputs['Emission Strength'].default_value=4.1
 pose(o,dict(position=p,yaw=yaw,pitch=pitch,roll=0,scale=[1]*3))
 return o
def crane(short=False):
 rust=dye('Oxide',(.22,.068,.036),.33)
 for s in sides:
  for x in range(-1950,751,100):add('BW2_Crane_Rail',(x,s*700,1240),material=rust)
  for x in (-1997,797):add('BW3_Crane_Stop',(x,700*s,1277))
  if not short:
   for x in range(-1850,651,500):
    for n,z in [('Leg',420),('Rod',820)]:add('BW3_Crane_'+n,(x,s*728,z),0 if s>0 else 180,material=rust)
 for n in ['BW2_Crane_Bridge2','BW3_Crane_Sleeve','BW3_Crane_Boom_Tip','BW2_Crane_Head','BW2_Crane_Hook']:
  add(n,(-600,0,1302 if 'Hook' in n else 1277),material=rust)
def ship():
 iron=dye('Dark plate',(.071,.085,.082),.5);sage=dye('Battleship',(.109,.15,.134),.29);yellow=dye('Work yellow',(.53,.29,.045),.42)
 for n in 'BW3_Hull BW3_Rails BW3_Nose BW3_Flank_L BW3_Flank_R BW3_SidePlough_L BW3_SidePlough_R'.split():add(n)
 for y in (440,-440,0):add('City_Shoe',(2400,y,160),material=yellow)
 for n in 'BW_Intake_L BW_Intake_R BW2_Intake_M'.split():
  for suffix in ('','_Surface'):add(n+suffix,(1200 if not 'BW2' in n else 600,0,0),material=iron)
 for n in 'Base Tower Wheelhouse Mast Dish'.split():add('BT_'+n,(1756,0,420 if n not in ('Mast','Dish') else 1320))
 add('BW2_Pad',(-2720,0,420),material=sage);add('UP_Cradle',material=sage)
 for s in sides:
  for x in (-2359,2359):add('BW_Tub',(x,s*1559,420),material=sage)
  for x in (-1350,-450,450,1350):
   add('UP_Gallery',(x,s*1500,420),180 if s<0 else 0,material=sage)
   add('UP_Gallery_Rail',(x,s*1500,420),180 if s<0 else 0,material=yellow)
  add('BW3_Crawler',(0,1330*s,0),material=iron)
  for a,y,x,L in [(1642.69648,1330*s,0,146)]+[(150,775*s,x,28) for x in [-1835,0,1835]]:
   if L==28:add('BW_Bogie',(x,y,.3),material=iron)
   for j in sides:add('BW_BigWheel',(x+j*a,y,150.3),material=sage)
   for i in range(28 if L>28 else 1):add('BW_SmallWheel',(x+(i-13.5)*106.4 if L>28 else x,y,72.3),material=iron)
   for j in range(L):
    d=j*(4*a+260*pi)/L;sign=1
    if d>=2*a+130*pi:sign=-1;d-=2*a+130*pi
    ang=max(0,(d-2*a)/130);u=d-a if ang==0 else a+130*sin(ang)
    add('BW_Link',(x+u*sign,y,150.3+sign*130*cos(ang)),0,-degrees(ang)+(180 if sign<0 else 0),iron)
 crane()
 for r in json.loads((out/'FN_TideClock.json').read_text()):
  q=add(r['mesh']);pose(q,r);q.location.z+=4.2;q.location.x-=2.5
 for s in sides:
  add('BW2_Silo',(-1460,s*383,420))
  for j,h in enumerate(('Kiosk','Gunsmith','Welder','Kiosk','Chemist','Gunsmith')):
   add('FK_'+h,(-1550+500*j,s*1000,420),0 if s==1 else 180)
 for r in json.loads((out/'FG_Viaduct.json').read_text()):
  q=add(r['mesh']);pose(q,r)
def lights():
 glass=dye('Optical field',(.29,.65,.6));nt=glass.node_tree
 bs=nt.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.22,.62,.58,1);bs.inputs['Emission Strength'].default_value=.9
 a=nt.nodes.new('ShaderNodeBsdfTransparent');b=nt.nodes.new('ShaderNodeMixShader');b.inputs[0].default_value=.24
 nt.links.new(a.outputs[0],b.inputs[1]);nt.links.new(bs.outputs[0],b.inputs[2]);nt.links.new(b.outputs[0],nt.nodes.get('Material Output').inputs[0])
 line=dye('Filament',(.57,1,.88));bs=line.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.51,1,.82,1);bs.inputs['Emission Strength'].default_value=4.6
 return glass,line
def curtain(span,glass,line):
 a,b,c,d=map(V,span['deployed']);sag=span.get('midSag',0);n=32 if sag else 1
 def arc(p,q,i):return p.lerp(q,i/n)-Z*(sag*4*(i/n)*(1-i/n))
 verts=[];faces=[]
 for i in range(n+1):
  for p,q in ((a,b),(d,c)):verts.append(V(ue(arc(p,q,i)))*.01)
  if i:faces.append([2*i-2,2*i-1,2*i+1,2*i])
 me=bpy.data.meshes.new('Runtime only');me.from_pydata(verts,[],faces);me.materials.append(glass)
 o=bpy.data.objects.new('Light span',me);bpy.context.collection.objects.link(o)
 obs=[o]
 for p,q in [(a,b),(d,c)]:
  obs.append(wire([arc(p,q,j) for j in range(n+1)],5 if sag else 2.5,line))
 if span['kind']=='upper drop':obs.append(wire([a,d],2.7,line))
 return obs
def show(name):
 cache.clear();clear();sc=bpy.context.scene;spine=name.startswith('FG');fort='Harbour' in name;draft='draft' in args
 sc.render.engine='CYCLES';sc.render.threads_mode='FIXED';sc.render.threads=3
 sc.cycles.samples=3 if draft else 6;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;sc.cycles.device='CPU';sc.cycles.transparent_max_bounces=12
 sc.view_settings.look='AgX - Medium High Contrast'
 sc.world=bpy.data.worlds.new('Cloud');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.75,.76,.78,1);bg.inputs[1].default_value=.85
 sc.render.resolution_x=680 if draft else 1240;sc.render.resolution_y=532 if draft else 970;sc.render.resolution_percentage=100
 rest=json.loads((out/(name+'.json')).read_text());fit=json.loads((out/(name+'_fit.json')).read_text());rows=fit['deployed']
 obs=[];runtime=[];glass,filament=lights()
 for r in rows:
  o=add(r['mesh']);pose(o,r);obs.append(o)
 if spine:
  crane(True);worker((17.36,-7.14,15.935),42)
  if 'Viaduct' in name:runtime.append(wire(fit['markers']['beam'],2.4,filament))
 else:
  ship();worker((24,-19,0),33)
  for s in fit['spans']:runtime+=curtain(s,glass,filament)
 flex=dye('Coated stays',(.041,.039,.034),.41)
 def lines(tag):
  for l in fit['runtimeLines']:
   a,b=map(V,l[tag])
   runtime.append(wire([a,(a+b)*.5-Z*l['sag'][int(tag=='deployed')],b],l['radius'],flex))
 lines('deployed')
 bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,0,12.399 if spine else -.01))
 ground=bpy.context.object;ground.data.materials.append(dye('Slipway',(.34,.282,.226)))
 bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.data.energy=2.5;sun.data.color=(1,.84,.68);sun.data.angle=.23;sun.rotation_euler=V((.41,.52,-.91)).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.camera_add();cam=sc.camera=bpy.context.object;cam.data.clip_end=1100;cam.data.clip_start=.02
 def photo(*a):render(name,sc,cam,*a)
 wide,close={
 'FG_Viaduct':(((37,-20,25),(7,-4.6,16.7),40),((26.5,-12,18.8),(20.2,-4.9,18.55),35)),
 'FG_Concertina':(((38,-24,28),(6,-4.3,16.6),43),((24,-12,21.9),(17,-4.97,18.08),47)),
 'FG_Needle':(((37,-31,30),(5,-4,17.6),40),((10,-17,21),(0,-4.9,19),40)),
 'FW_Shutters':(((61,-73,47),(0,0,8),49),((32,-28.4,13.4),(22,-16,7),48)),
 'FW_Bandstand':(((61,-76,47),(0,0,8),49),((30,-33,24),(17.6,-18.4,15.3),48)),
 'FW_Harbour':(((103,-118,90),(0,0,4.4),49),((53,-56,21),(35.5,-37,6.5),49))
 }[name]
 photo('open',*wide)
 if 'single' in args:return
 sc.render.resolution_y=390 if draft else 712
 photo('foot',*close)
 for o in runtime:o.hide_render=True
 lines('rest')
 for o,r in zip(obs,rest):pose(o,r)
 if spine:photo('stow',(4,-72,24),(0,-3,17),46)
 else:photo('stow',(57,-87,46),(0,0,7),41 if fort else 49)

