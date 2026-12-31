"""Three in-place steps on the Hero3 FK / analytical two-link skeleton. Units in mm."""
import hero1_motion as hm
from hero1_motion import *
from spec import *
def step(kind,s,i):
 # Two strides for the faster, shorter running stagger. Both stance endpoints are planted.
 period=12 if kind=='lean' else 24
 span=period*.5
 phase=(i+(span if s<0 else 0))%period
 distance=10*speed[kind]/15*span
 t=sat((phase-span)/span); swing=sin(t*pi)**2
 x=distance*(.5-phase/span+2*t*t*(3-2*t))
 if kind=='drag':x+=93*s
 z=swing*({'lean':104,'shuffle':56,'drag':76 if s>0 else 12}[kind])
 return V((x,s*(106+25*swing+(28 if kind=='drag' and s<0 else 0)),98+z)),phase<=span
def pose(rig,kind,clip,i):
 walk=clip=='Shamble';reach=clip=='ReachOverWall'
 t=i/(24 if walk else 30 if reach else 27)
 f=sat((t-.05)/.77) if not (reach or walk) else 0
 collapse=f*f*(3-2*f);phase=t*tau;u=phase*(2 if kind=='lean' and walk else 1)
 a,b=sin(u),cos(u)
 if walk:
  lean={'shuffle':16,'drag':22,'lean':32}[kind]+3.5*cos(2*u-.5)
  sag={'shuffle':-115,'drag':-110,'lean':-97}[kind]+(29 if kind!='lean' else 18)*a*a
  shift=V((0,24*a+(-16 if kind=='drag' else 0),sag))
  bank=(6 if kind=='shuffle' else -13 if kind=='drag' else 11)+6*a;turn=-9*b+3*sin(phase+.9)
 elif reach:
  lean=24+11*a;bank=6*b;turn=-14*b;shift=V((38+24*a,21*b,-98-41*a))
 else:
  lean=17+73*collapse;bank=-7+11*collapse;turn=-5+3*collapse
  shift=V((688*collapse,0,-730*collapse-99))
 rot={'root':Quaternion(),'pelvis':Q(Z,7*b if walk else 0)@Q(Y,90*collapse+4*(1-collapse))@Q(X,(3*a if walk else 0))}
 upper=Q(Z,turn)@Q(X,bank)@Q(Y,lean)
 for j in (1,2,3):rot['spine_0'+str(j)]=rot['pelvis'].slerp(upper,j/3)
 rot['neck_01']=upper@Q(Y,8*(1-collapse))
 rot['head']=Q(Z,turn*.5+7*sin(phase-.61)+collapse*37)@Q(X,bank+(-9 if kind=='drag' else 4)*(1-collapse))@Q(Y,lean*.35+4*cos(u-.4)+49*collapse)
 posns={'root':V((0,0,0)),'pelvis':bones['pelvis'][0]+shift}
 def pos(n):
  if n not in posns:
   p,_,parent=bones[n];posns[n]=pos(parent)+rot[parent]@(p-bones[parent][0])
  return posns[n]
 def chain(a,b,target,pole):
  origin=pos(a);one=bones[a][1]-bones[a][0];two=bones[b][1]-bones[b][0]
  mid=solve(origin,target,pole,one.length,two.length)
  rot[a]=one.rotation_difference(mid-origin);rot[b]=two.rotation_difference(target-mid)
 for s in signs:
  sideid=side(s)
  ankle,stance=step(kind,s,i)
  if reach:ankle=V((112*s,s*153,98))
  if walk or reach:
   chain('thigh'+sideid,'calf'+sideid,ankle,V((1,.08*s,0)))
   if walk and stance:assert (pos('foot'+sideid)-ankle).length<.1,(i,s,pos('foot'+sideid),ankle)
   foot=Q(Z,s*(9 if kind!='drag' or s>0 else 24))@Q(Y,(ankle.z-98)*.178)
  else:
   rot['thigh'+sideid]=Q(X,6*s)@Q(Y,-12+101*collapse)
   rot['calf'+sideid]=Q(X,10*s)@Q(Y,16+80*collapse+42*sin(pi*collapse))
   foot=Q(Y,126*collapse)@Q(Z,s*20)
  rot['foot'+sideid]=rot['ball'+sideid]=foot
  rot['clavicle'+sideid]=upper@Q(Z,-s*(6+7*b))
  shoulder=pos('upperarm'+sideid);swing=sin(u-.83)*s
  if walk:
   if kind=='shuffle':delta=V((370+104*swing,s*(93+45*b),-267+69*swing+76*s));direction=V((.84,-.25*s,-.62+.28*swing))
   elif kind=='lean':
    delta=V((48+159*swing,-115,-494+17*a)) if s<0 else V((458+40*a,41,-113+102*swing))
    direction=V((.32,-.1,-1)) if s<0 else V((.95,-.13,-.41))
   else:
    delta=V((344+73*swing,-104,-231+54*swing)) if s<0 else V((-55+121*swing,149,-494))
    direction=V((.64,.26,-.92)) if s<0 else V((-.02,-.34,-1))
  elif reach:
   delta=V((456+37*s*b,47*s+77*a,164+104*s*b-58*a))
   direction=V((1,-s*.25,-.5+.81*sin(u+s)))
  else:
   delta=V((264+203*collapse,128*s+115*s*collapse,-344+261*collapse+93*s*collapse));direction=V((1,.13*s,-.38+.43*collapse))
  chain('upperarm'+sideid,'lowerarm'+sideid,shoulder+delta,V((-.63,.78*s,-.86)))
  hand=(-Z).rotation_difference(direction.normalized());rot['hand'+sideid]=hand
  for j,digit in enumerate(digits):
   q=hand
   for l in range(3):
    q=q@(Q(X,-s*(10+3*j+6*sin(u+j))) if j!=4 else Q(Y,13))
    rot[digit+'_0'+str(l+1)+sideid]=q
 for pb in rig.pose.bones:
  basis=pb.bone.matrix_local.to_quaternion();q=(rot[pb.parent.name].inverted()@rot[pb.name]) if pb.parent else rot[pb.name]
  pb.rotation_quaternion=basis.inverted()@q@basis
  pb.location=basis.inverted()@shift*.001 if pb.name=='pelvis' else V((0,0,0))
def animate_set(arm,kind,body):
 sc=bpy.context.scene;sc.render.fps=15;acts={}
 for clip,count,loop in clips:
  act=bpy.data.actions.new('A_Z2_'+clip);act.use_fake_user=True;acts[clip]=act;arm.animation_data_create().action=act
  prev={};arm.animation_data.action_slot=act.slots[0] if act.slots else None
  for i in range(count+int(loop)):
   pose(arm,kind,clip,min(i,24) if clip=="Fall" else i)
   if clip=='Fall':
    bpy.context.view_layer.update()
    obj=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    low=min(v.co.z for v in obj.data.vertices);pb=arm.pose.bones['pelvis']
    pb.location-=pb.bone.matrix_local.to_quaternion().inverted()@Z*low
   for b in arm.pose.bones:
    if b.name in prev and prev[b.name].dot(b.rotation_quaternion)<0:b.rotation_quaternion.negate()
    prev[b.name]=b.rotation_quaternion.copy();b.keyframe_insert('rotation_quaternion',frame=i+1)
    if b.name=='pelvis':b.keyframe_insert('location',frame=i+1)
 return acts
