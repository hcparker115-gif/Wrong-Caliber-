def distance(keys,tag):
 fresh();light((0,0,0),2.7)
 for j,k in enumerate(keys):
  for l in (1,2):
   for a,m in enumerate(play(k,l,[6,36,81])):
    i=(l-1)*3+a
    o=link(k,m,(0,(i-2.5)*1.59,(-2.04*j)),28 if a!=2 else 79)
    if a==2:o.scale=V((.65,)*3);o.location.y-=.57
 shot(tag,(0,0,.91-(len(keys)-1)*1.02),0,3,2400,round(514*len(keys)),9.64,3)
if job=='pair':distance(['Rail','Docker'],'Z2_Industrial')

def surface(tag,color,rough=.75):
 mat=bpy.data.materials.new(tag);mat.use_nodes=True
 s=mat.node_tree.nodes['Principled BSDF'];s.inputs['Base Color'].default_value=(*color,1);s.inputs['Roughness'].default_value=rough
 return mat
def ground():
 noise=surface('Rain darkened concrete',(.086,.079,.075));n=noise.node_tree.nodes;link=noise.node_tree.links.new
 tc=n.new('ShaderNodeTexCoord');texn=n.new('ShaderNodeTexNoise');texn.inputs['Scale'].default_value=.73;texn.inputs['Detail'].default_value=6
 link(tc.outputs['Object'],texn.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.023,.023,.021,1);ramp.color_ramp.elements[1].color=(.26,.229,.204,1)
 link(texn.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],n['Principled BSDF'].inputs['Base Color'])
 bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.003));bpy.context.object.data.materials.append(noise)
 paint=surface('Old lane',(.29,.19,.062))
 for y in [-5.8,5.8]:
  for j in range(-6,7):
   bpy.ops.mesh.primitive_plane_add(size=1,location=(j*3.3,y,-.001));o=bpy.context.object;o.scale=V((2.1,.128,1));o.data.materials.append(paint)
def group():
 fresh();rng=np.random.default_rng(958)
 keys=list(cast);order=[0,7,3,2,11,10,5,1,8,6,4,9]+list(rng.permutation(12))*2+[0,5,10,8]
 store={}
 for index,key in enumerate(keys):
  frames=rng.integers(0,24,order.count(index)).tolist()
  store[key]=play(key,1,frames)
 for j,index in enumerate(order):
  key=keys[index];row=j//10;column=j%10
  x=-row*1.67+float(rng.uniform(-.29,.29));y=(column-4.5)*1.1+(row%2-.5)*.69+float(rng.uniform(-.11,.11))
  o=link(key,store[key].pop(),(x,y,0),float(rng.uniform(-28,29)));o.scale=V((float(rng.uniform(.94,1.045)),)*3)
 ground();sc.world.color=(.29,.34,.41)
 sun=bpy.data.lights.new('Late sun','SUN');sun.angle=.14;sun.energy=2.63;sun.color=(1,.793,.579)
 link('Sun',sun).rotation_euler=V((.47,.83,-.56)).to_track_quat('-Z','Y').to_euler()
 light((-2,0,1),4.56)
 shot('Z2_Forty',(-.0,0,.98),0,math.degrees(math.asin(.64/15)),3000,1000,12.92,6,15,True)
def black():
 fresh();sc.view_settings.view_transform='Standard';sc.world.use_nodes=True;sc.cycles.use_denoising=False
 bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.88,.85,.79,1);bg.inputs[1].default_value=1.0
 ink=bpy.data.materials.new('Soot');ink.use_nodes=True
 n=ink.node_tree.nodes.new('ShaderNodeEmission');n.inputs[0].default_value=(0,0,0,1)
 ink.node_tree.links.new(n.outputs[0],ink.node_tree.nodes.get('Material Output').inputs[0])
 sides=[]
 for j,k in enumerate(cast):
  m=play(k,1,[0])[0];m.materials.clear();m.materials.append(ink)
  link(k,m,(0,(j-5.5)*1.42,0),0)
  sides.append(link(k,m,(0,(j-5.5)*1.42,-2.11),90))
 shot('Z2_Outlines',(0,0,-.13),0,0,3480,855,17.23,3)
 for ob in sides:ob.hide_render=True
 shot('Z2_30m',(0,0,1.02),0,math.degrees(math.asin(.6/30)),3840,176,60,4,30,True)
if job=='line':
 group();black()
 for j in range(3):distance(list(cast)[j*4:j*4+4],'Z2_Playback_'+str(j+1))
if job=='forty':group()
if job=='black':black()

if job=='vat_only':
 fresh();light((0,0,-.13),2.1)
 for j,k in enumerate(cast):
  m=play(k,1,[0])[0]
  link(k,m,(0,1.18*((j%6)-2.5),-2.04*(j//6)),-9)
 shot('Z2_VAT_Only',(0,0,-.123),0,0,2412,1408,7.17,4)
