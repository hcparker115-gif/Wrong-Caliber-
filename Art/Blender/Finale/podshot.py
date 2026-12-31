from shop import *
from motion2 import posed
from views import dye
from match_common import args,load,old
from proof import worker
def chain(l,m):
 a,b,c=[V(ue(p))*.01 for p in (l['start'],l['via'][0],l['end'])]
 count=round(l['restLength']/l['linkPitch'])
 for i in range(count+1):
  u=i/count
  p=a.lerp(c,u)+Z*(4*u*(1-u)*(b.z-a.z))
  tangent=((c-a)+Z*(4*(1-2*u)*(b.z-a.z))).normalized()
  bpy.ops.mesh.primitive_torus_add(major_segments=14,minor_segments=6,major_radius=.055,minor_radius=l['radius']*.008,location=p)
  ob=bpy.context.object;ob.data.materials.append(m)
  ob.scale.x=1.28;ob.rotation_euler=(X.rotation_difference(tangent).to_matrix()@rot('X',90 if i%2 else 0)).to_euler()
def shoot(name,sc,cam,rows,fit,obs,ground,render,pose,wire):
 # Mock-up of the receiving beam only. No tread or other artist's hull geometry in production parts.
 init('Studio',0);piece('Bearer')
 box(CC,(0,0,19),(913,244,38),5)
 box(F,(0,0,1),(876,246,4))
 box(SH,(0,123,30),(883,3,14))
 for i in range(-8,9):
  nut((i*48,124,13),'Y',3.5,P)
 o,_=t.part.mesh()
 o.data.materials.clear()
 for color in ((.28,.248,.188),(.075,.084,.076),(.47,.259,.041)):
  o.data.materials.append(dye('Beam',color))
 for f in o.data.polygons:
  if f.center.z<.04:f.material_index=1
  if f.center.z>.217 and f.center.y>1.219:f.material_index=2 if int(60+f.center.x*4)%2 else 1
 mat=dye('Service rubber',(.034,.031,.029));steel=dye('Chain iron',(.126,.104,.085),.72)
 bpy.ops.object.light_add(type='AREA',location=(-2.7,3.7,-1.68));key=bpy.context.object;key.data.energy=186;key.data.shape='DISK';key.data.size=3.5;key.data.color=(1,.86,.68)
 key.rotation_euler=(V((0,0,-1.7))-key.location).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.light_add(type='AREA',location=(0,0,-3.04));pool=bpy.context.object;pool.data.energy=58;pool.data.size=1.4;pool.data.color=(.39,1,.74)
 bpy.ops.object.light_add(type='AREA',location=(2,-2.4,-1.18));rim=bpy.context.object;rim.data.energy=144;rim.data.size=2.5;rim.rotation_euler=(V((0,0,-1.4))-rim.location).to_track_quat('-Z','Y').to_euler()
 ratio=1.04 if name=='FP_Bag' else 1
 for u,label in [(1,'lift'),(0,'rest')]:
  if not u and 'single' in args:break
  state,lines=posed(name,rows,fit,u)
  ground.location.z=-3.4845-fit['motion']['heave']*u/100-.004;pool.location.z=ground.location.z+.185
  for o,r in zip(obs,state):pose(o,r)
  seen=set(sc.objects)
  for l in lines:
   if 'chain' in l['kind']:chain(l,steel)
   else:wire([l['start'],*l['via'],l['end']],l['radius'],mat)
  if not u:
   worker((-2.4,.12,-3.485),-110)
   render(name,sc,cam,label,(-3.16,8.8,-2.83),(-.31,0,-1.55),55)
  else:
   render(name,sc,cam,label,(2.32,7.5,-3.29),(.04,0,-1.79),49/ratio)
  for ob in list(set(sc.objects)-seen):bpy.data.objects.remove(ob,do_unlink=True)

