"""Two short pendulums. Export signed arcs as pairs of positive morphs.
The chain turns around the belt clip. The rag follows its last link, then drapes over the pouch in Fall.
Only the mug and handle turn on the small captive ring, leaving the hook fixed.
"""
from fabricate import *
import hero1_motion as motion
channels=('Cup_Forward','Cup_Back','Chain_Forward','Chain_Back','Pouch_Lift','Rag_Half','Rag_Down','Rag_Clear')
def values(name,t):
 phase=t*tau
 amp={'Walk':.77,'Run':1.,'Carry':.55,'StrafeL':.54,'StrafeR':.56,'Ladder':.54,'Push':.49,'Crouch':.22,'Idle':.078,'Wave':.19,'Point':.15,'Drive':.18,'Sit':.055}.get(name,.106)
 cup=amp*(.83*sin(phase-.81)+.17*sin(phase*2-1.31))
 chain=amp*(.88*sin(phase-.26)+.12*sin(phase*2-.41))
 if name in ('Bitten','Fall'):
  cup=sin(t*pi)*sin(3.3*phase-.9)*.95;chain=sin(t*pi)*sin(2.1*phase-.2)*.91
 if name not in CLIPS:cup=chain=0
 # The right thigh lifts the hanging bag on early swing. The mug hook follows.
 lift=0.
 if name in ('Walk','Run'):
  centre=.132 if name=='Run' else .101
  dist=abs((t-centre+.5)%1-.5)
  lift=(.94 if name=='Run' else .35)*(.5+.5*cos(pi*min(1,dist/.173)))
 # The fabric trails the falling belt, then drops under its last link.
 fall=sat((t-.16)/.755) if name=='Fall' else 0.
 fall=fall*fall*(3-2*fall)
 return (max(0,cup),max(0,-cup),max(0,chain),max(0,-chain),lift,1-abs(2*fall-1),max(0,2*fall-1),sin(pi*sat((t-.173)/.554))**1.09 if name=="Fall" else 0.)
def animate(arm,name,t,key=False):
 for k,v in zip(channels,values(name,t)):
  arm[k]=float(v)
  if key:arm.keyframe_insert(data_path='["'+k+'"]',frame=round(t*CLIPS[name][0])+1,group='Loose gear')
 arm.update_tag()
def morph(ob,name,arm,driven):
 if name not in ('Cup','Chain','Rag','Pouch'):return
 cup=name=='Cup';obj=parts[name]
 if cup:
  pivot=V(obj['pivot_mm'])*.001
  axis=V((.434,-.901,0)).normalized()
 else:
  pivot=V((.143,-.106,1.04));axis=V((.28,-.96,.07)).normalized()
 ob.shape_key_add(name='Basis',from_mix=False)
 # Isolate the body and folded handle from the fixed clip by shell centroid.
 verts=ob.data.vertices
 movable=set(range(len(verts)))
 if cup:
  adj=[[] for v in verts]
  for e in ob.data.edges:
   i,j=e.vertices;adj[i].append(j);adj[j].append(i)
  remain=set(movable)
  while remain:
   i=remain.pop();shell=[i]
   for j in shell:
    for k in adj[j]:
     if k in remain:shell.append(k);remain.remove(k)
   cen=sum((verts[j].co for j in shell),V((0,0,0)))/len(shell)
   if cen.z>pivot.z-.009 and (cen-pivot).length<.132:movable.difference_update(shell)
 if name in ('Pouch','Cup'):
  key=ob.shape_key_add(name='Pouch_Lift',from_mix=False)
  at=V((.064,-.19,1.04));q=Quaternion(X,-radians(16))
  for v in verts:
   amount=sat((1.039-v.co.z)/.082) if not cup else 1
   key.data[v.index].co=v.co.lerp(at+q@(v.co-at),amount)
  if driven:
   driver=key.driver_add('value').driver;driver.type='AVERAGE'
   v=driver.variables.new();v.name='lift';v.type='SINGLE_PROP';v.targets[0].id=arm;v.targets[0].data_path='["Pouch_Lift"]'
 if name=='Pouch':return
 if name=='Rag':
  fixed=V((.215,-.277,.910))
  for label,angle in [('Rag_Half',48),('Rag_Down',95),('Rag_Clear',0)]:
   key=ob.shape_key_add(name=label,from_mix=False)
   for v in verts:
    q=v.co-fixed
    # Ease around the outside of the leather flap before the free hem drops.
    u=sat(-q.z/.195);s=sat(u/.62);s=s*s*(3-2*s)
    if angle:
     key.data[v.index].co=fixed+Quaternion(Y,radians(angle))@q-Y*(.059*s+.015*sin(u*pi))*(angle/95)**.69
     if label=='Rag_Down':
      key.data[v.index].co.y=fixed.y+(1-s)*q.y+s*(-.077+.48*(q.y+.035*u))
    else:
     key.data[v.index].co=v.co-Y*(.123*s)+Z*(.041*u)
   if driven:
    var=key.driver_add('value').driver;var.type='AVERAGE'
    v=var.variables.new();v.name='fall';v.type='SINGLE_PROP';v.targets[0].id=arm;v.targets[0].data_path='["'+label+'"]'
 for i in range(2):
  label=channels[i+(0 if cup else 2)]
  key=ob.shape_key_add(name=label,from_mix=False)
  q=Quaternion(axis,(1-2*i)*radians(14 if cup else 6.5))
  for idx in movable:key.data[idx].co=pivot+q@(verts[idx].co-pivot)
  if driven:
   var=key.driver_add('value').driver;var.type='AVERAGE'
   v=var.variables.new();v.name='swing';v.type='SINGLE_PROP';v.targets[0].id=arm;v.targets[0].data_path='["'+label+'"]'
def setup(arm):
 animate(arm,'Bind',0)
 for key in ('Cup','Chain','Rag','Pouch'):morph(parts[key],key,arm,True)
def curves():
 data={'fps':30,'channels':channels,'clips':{name:[[round(x,6) for x in values(name,i/n)] for i in range(n+1)] for name,(n,speed) in CLIPS.items()}}
 (out/'GearCurves.json').write_text(json.dumps(data,indent=1))
