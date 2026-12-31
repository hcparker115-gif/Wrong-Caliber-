"""Contact sheet only. Falling brass, drifts, human scale and lamps never enter the FBXs."""
from shop import *
import random
def dye(label,col,metal=0):
 m=bpy.data.materials.new(label);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=.5
 return m
def grains(name,fit):
 rng=random.Random(38);verts=[];faces=[];colors=[]
 materials=[dye('Cases'+str(j),(.51*k,.298*k,.092*k),.55) for j,k in enumerate((.7,.95,1.3))]
 for stream in fit['drops']:
  a,b=[V(ue(stream[k]))*.01 for k in ('fromCm','toCm')]
  height=14 if name=='FS_Wheel' else 10 if name=='FS_Plumb' else 6.6
  rad=height*1.51
  base=len(verts)
  for i in range(21):
   for j in range(64):
    angle=tau*j/64;rr=rad*i/20.0
    verts.append(b+V((rr*cos(angle),rr*sin(angle),max(0,(1-i/20)**1.34*height+rng.gauss(0,.16)))))
    u=base+64*i+j;v=base+64*i+(j+1)%64
    if i:faces.append((u-64,u,v,v-64));colors.append(0)
  for j in range(5300 if name!='FS_Hall' else 2100):
   u=rng.random()
   p=a.lerp(b,u)
   if name=='FS_Wheel':p.y=a.y+(b.y-a.y)*(1-(1-u**.62)**4.6)
   spread=.4+u**2*1.63
   p+=V((rng.gauss(0,spread),rng.gauss(0,spread),0))
   if name=='FS_Hall':p.y+=rng.uniform(-7,7)
   v=V((rng.uniform(-.095,.095),rng.uniform(-.09,.09),rng.uniform(.08,.39)))
   w=V((.083,.071,0));i=len(verts)
   verts.extend((p-w,p+w,p+v*2,p+v+V((0,-.106,.045))))
   faces.extend(((i,i+1,i+2),(i,i+2,i+3),(i+1,i+3,i+2)));colors.extend([rng.randrange(3)]*3)
 me=bpy.data.meshes.new('Scale FX');me.from_pydata(verts,[],faces)
 ob=bpy.data.objects.new('Rain and drifts • proxy',me);bpy.context.collection.objects.link(ob)
 for m in materials:me.materials.append(m)
 me.polygons.foreach_set('material_index',colors)
def sourceproof(name,render,worker,sc):
 fit=json.loads((out/(name+'_fit.json')).read_text())
 grains(name,fit)
 p=V(ue(fit['markers']['lamp']))*.01
 bpy.ops.object.light_add(type='POINT',location=p-Z*.23)
 li=bpy.context.object.data;li.energy=118;li.color=(1,.59,.26);li.shadow_soft_size=.26
 if name=='FS_Wheel':
  angle=26;aim=(0,-4,55);lens=205;close=((-21.3,4.38,11.25),(-13,-1.6,13.85),26);man=(-15.3,1.04,9.64)
 elif name=='FS_Hall':
  angle=37;aim=(0,1,23);lens=182;close=((-35.8,84.55,11.26),(-26,74.1,14.35),26);man=(-30.1,81.83,9.64)
 else:
  angle=29;aim=(0,0,67);lens=181;close=((-83.5,15.3,11.3),(-72.1,3.5,16.2),24);man=(-81.8,7.66,9.63)
 # Eye height at 1 km, long lens. The view at the foot is at eye height on the service deck.
 worker(man,-34)
 render('km',(-1000*cos(radians(angle)),1000*sin(radians(angle)),1.8),aim,lens)
 render('foot',*close)
