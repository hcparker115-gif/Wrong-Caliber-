from mesh import *
bones={}
digits=['index','middle','ring','pinky','thumb']
def create():
 def add(n,a,b,p=None):bones[n]=(V(a),V(b),p)
 add('root',(0,0,0),(0,0,145));add('pelvis',(0,0,930),(0,0,1025),'root')
 for j,(z,h) in enumerate([(1025,1160),(1160,1320),(1320,1460),(1460,1560),(1560,1790)]):
  add(['spine_01','spine_02','spine_03','neck_01','head'][j],(0,0,z),(0,0,h),['pelvis','spine_01','spine_02','spine_03','neck_01'][j])
 for s in signs:
  a=side(s)
  for names,points,parent in [(['thigh','calf','foot','ball'],[(0,93*s,930),(21,113*s,475),(0,113*s,98),(120,113*s,38),(188,113*s,38)],'pelvis'),(['clavicle','upperarm','lowerarm','hand'],[(0,30*s,1435),(0,198*s,1435),(0,295*s,1160),(70,350*s,900),(70,350*s,820)],'spine_03')]:
   for j,name in enumerate(names):add(name+a,points[j],points[j+1],parent);parent=name+a
  for j,n in enumerate(digits):
   p=V((70+32-j*21,s*350,820+(j==3)*6)) if j!=4 else V((105,339*s,867))
   parent='hand'+a
   for k,length in enumerate(([37,25,19],[41,27,20],[38,25,19],[31,20,15],[31,27,21])[j]):
    q=p+V((0,-s*.09,-1))*length if j!=4 else p+V((.56,-.54*s,-.67))*length
    name=n+'_0'+str(k+1)+a;add(name,p,q,parent);parent=name;p=q
 data=bpy.data.armatures.new('WC_Hero');o=bpy.data.objects.new('Armature',data);bpy.context.collection.objects.link(o);select(o)
 bpy.ops.object.mode_set(mode='EDIT')
 for n,(p,q,parent) in bones.items():
  b=data.edit_bones.new(n);b.head=p*.001;b.tail=q*.001
  if parent:b.parent=data.edit_bones[parent]
 bpy.ops.object.mode_set(mode='OBJECT');data.display_type='STICK';o.show_in_front=False
 return o
def Q(axis,angle):return Quaternion(axis,radians(angle))
def solve(a,c,pole,l,m):
 ac=c-a;v=ac.normalized();d=max(.01,min(l+m-.01,ac.length));h=(d*d+l*l-m*m)/(2*d)
 u=(pole-v*pole.dot(v)).normalized()
 return a+v*h+u*sqrt(max(0,l*l-h*h))
def pose(rig,name,t):
 phase=t*tau;sn=sin(phase);cs=cos(phase);pulse=sin(pi*t)**2;delta=CLIPS.get(name,(1,0))[0]/30;speed=CLIPS.get(name,(1,0))[1]*10
 rot={};offset=V((0,0,0));angles=[0,0,0];tilt=0;roll=0;yaw=0
 gait=name in ('Walk','Run','Push','Carry','StrafeL','StrafeR');run=name=='Run';lateral=name.startswith('Strafe')
 if gait:
  offset.z=(-128+24*cos(2*phase)) if run else (-68+17*cos(2*phase)) if not lateral else (-65+12*cos(2*phase))
  offset.y=13*cs;tilt=14 if run else 19 if name=='Push' else 5 if name!='Carry' else -4
  yaw=sn*(3 if name in ('Push','Carry') else 8)
  if name in ('Walk','Run'):
   # From mid stance to toe-off. Double-frequency rise peaks during the flight phase.
   offset.y=(17 if run else 26)*cos(phase-.06)
   tilt=(17 if run else 4)+(2.9 if run else 1.35)*sin(2*phase+.23)
   yaw=-(13 if run else 9)*sin(phase-.22);roll=-(4 if run else 2.5)*cos(phase+.13)
   if run:offset.z=-112+34*cos(2*phase-1.9)
 elif name=='Portrait':offset=V((8,56,-15));tilt=3;roll=-3;yaw=1
 elif name=='Idle':offset=V((4*sn,15+12*sin(phase-.45),-5+2*sn));tilt=2+.96*sn;roll=-1.3-.8*cs;yaw=-2.5+2*sn
 elif name in ('Sit','Drive'):offset.z=-395;tilt=-7+sn
 elif name=='Crouch':offset.z=-324+3*sn;offset.x=-150;tilt=27+sn
 elif name=='Ladder':offset.z=-75;offset.x=-67;tilt=10
 elif name=='Bitten':tilt=-23*pulse;roll=19*pulse;yaw=-26*pulse;offset.z=-120*pulse
 elif name=='Fall':
  f=sat((t-.08)/.75);f=f*f*(3-2*f);tilt=-90*f;offset=V((-340*f,0,-470*f));roll=2*f
 else:tilt=1.6+sn*.8;offset.z=-15+3*sn;offset.y=6*cs
 total=Q(Z,yaw)@Q(X,roll)@Q(Y,tilt)
 rot['root']=Quaternion();rot['pelvis']=Q(Y,tilt if name=='Fall' else tilt*.15)
 if name in ('Walk','Run'):
  rot['pelvis']=Q(Z,(11 if run else 7)*sn)@Q(X,(4 if run else 3)*cs)@Q(Y,tilt*.25)
 elif name in ('Idle','Portrait'):rot['pelvis']=Q(X,6.8 if name=='Portrait' else 2.4)@Q(Z,4+1.2*sn)
 for i in range(1,4):rot['spine_0'+str(i)]=rot['pelvis'].slerp(total,i/3)
 rot['neck_01']=total@Q(Y,-tilt*.40 if name!='Fall' else 0)
 rot['head']=total@Q(Y,(-.76*tilt if name!='Fall' else 3)+(22 if name in ('Drone','Reload') else 0))@Q(Z,4*sn)
 if name=='Portrait':rot['head']=Q(Z,-21)@Q(Y,-12)@Q(X,-13)
 if name=='Idle':rot['head']=Q(Z,5*sin(phase-.6))@Q(Y,-3+1.4*sin(phase-.36))@Q(X,-4+sn)
 if name in ('Walk','Run'):rot['head']=Q(Z,.19*yaw)@Q(Y,tilt*.22)@Q(X,roll*.3)
 positions={'root':V((0,0,0)),'pelvis':bones['pelvis'][0]+offset}
 def pos(n):
  if n not in positions:
   a,_,p=bones[n];positions[n]=pos(p)+rot[p]@(a-bones[p][0])
  return positions[n]
 def chain(a,b,target,pole):
  start=pos(a);d1=bones[a][1]-bones[a][0];d2=bones[b][1]-bones[b][0]
  mid=solve(start,target,pole,d1.length,d2.length)
  rot[a]=d1.rotation_difference(mid-start);rot[b]=d2.rotation_difference(target-mid)
 for s in signs:
  a=side(s);f=(t+(.5 if s<0 else 0)+.25)%1;stance=.335 if run else .50
  span=delta*speed*stance
  if f<stance:travel=span*(.5-f/stance);lift=0
  else:
   u=(f-stance)/(1-stance);travel=span*(u*u*(3-2*u)-.5);lift=(223 if run else 68)*sin(u*pi)**1.5
  ankle=V((0,113*s,98));foot=Quaternion()
  if gait:
   ankle.z+=lift
   if lateral:ankle.y=224*s+travel*(1 if name=='StrafeL' else -1)
   else:ankle.x+=travel
   if name in ('Walk','Run'):
    # Plant, rock over the ball of the foot and recover. Maintain the toe pivot in late stance.
    if f<stance:
     u=sat((f/stance-.70)/.3);alpha=(23 if run else 12)*u*u*(3-2*u)
    else:
     u=(f-stance)/(1-stance);alpha=(23 if run else 12)*(1-u)**2+(30 if run else 13)*sin(pi*u)**2-7*sin(pi*u)**4
    foot=Q(Y,alpha)
    pivot=V((176,0,-98))
    ankle+=pivot-foot@pivot
  if name=='Portrait':ankle.y=s*198-32;ankle.x=-18*s;foot=Q(Z,s*14)
  if name=='Idle':ankle.x=-31*s;foot=Q(Z,s*8)
  if name=='Ladder':
   ankle.x=174+49*cos(phase)*s;ankle.z=298+200*sn*s
  if name in ('Drive','Sit'):ankle.x=530 if name=='Drive' else 415;ankle.y=s*145
  if name=='Crouch':ankle.y=170*s
  if name=='Fall':
   w=-tilt/90;ankle.x=(375+39*s)*w;foot=Q(Y,-56*w);ankle.z=98*cos(radians(56*w))+85*sin(radians(56*w))
  chain('thigh'+a,'calf'+a,ankle,V((1,1.65*sat((-ankle.y-220)/90) if lateral and s<0 else (-.42*s if name=='Portrait' else .1*s),0)))
  rot['foot'+a]=foot;rot['ball'+a]=foot
  rot['clavicle'+a]=total
  if name in ('Walk','Run'):rot['clavicle'+a]=total@Q(Z,-s*(3 if run else 1.6)*cos(phase-.3))@Q(X,s*(3 if run else 1.4)*sin(2*phase))
  shoulder=pos('upperarm'+a)
  target=shoulder+V((61+10*sn,114*s,-530));direction=V((.04,-.16*s,-1));curl=13;pole=V((-.8,s*.58,-.65))
  if gait:
   x=(320 if run else 197)*sn*s
   target=shoulder+V((x+(208 if run else 65),108*s,-(308 if run else 485)+x*.15));direction=V((.75 if run else .23,-.18*s,-.68));curl=27
  if lateral:target.y+=s*(82 if s<0 else 41);direction.y=-s*.05
  if name=='Idle':
   target=shoulder+V((60+10*s+10*sin(phase-.39),s*(118+6*cs),-549+4*s+2*sn));pole=V((-1,s*.2,-.3));direction=V((.12,-s*.17,-1));curl=16+4*s+sn
  if name=='Portrait':
   target=V((90+s*3,s*176+56,988+s*14));direction=V((-.38,-s*.65,-.88));curl=4;pole=V((-.82,s*.68,-.15))
  if name in ('Walk','Run'):
   swing=s*sin(phase-.28);lag=s*sin(phase-.55)
   pole=V((-.9,.37*s,-.38))
   if run:
    target=shoulder+V((113+269*swing,46*s-107*s*swing,-269+163*lag+54*lag*lag))
    direction=V((.88,-s*.39,.36+.78*lag));curl=38
   else:
    target=shoulder+V((45+232*swing,s*(88-15*swing+(108 if s<0 else 12)*gauss(swing+.23,.67)),-523+36*lag+66*lag*lag))
    direction=V((.12+.51*lag,-s*.17,-.94));curl=20
  if name in ('Carry','Drive','Drone','Push'):
   x,y,z={'Carry':(339,238,1117),'Drive':(386,187,1090),'Drone':(330,132,1195),'Push':(633,209,1320)}[name]
   target=V((x,y*s,z+(offset.z if name in ('Carry','Push') else sn*5*s)));direction=V((1,-.31*s,.14 if name!='Push' else .85));curl=6 if name=='Push' else 37
  if name=='Sit':target=V((285,170*s,675));direction=V((1,0,-.1))
  if name=='Crouch':target=V((368,240*s,706));direction=V((.8,0,-.4))
  if name=='Ladder':
   target=V((246+49*cs*s,229*s,1520-236*sn*s));direction=V((.65,0,.9));curl=38;pole=V((-.4,s,-.7))
  if name in ('LongGun','Pistol','Reload') and (s<0 or name!='Pistol'):
   target=V((481 if s<0 else 553,-55 if s<0 else 40,1391 if s<0 else 1410));direction=V((1,-.27*s,.04));curl=42
   if name in ('LongGun','Reload') and s<0:target.x=247
   if name in ('LongGun','Reload') and s>0:target.x=489;target.z=1437;direction=V((1,-.22,.12))
   if name=='Reload':target+=V((-19*pulse,-50*pulse,-117*pulse)) if s<0 else V((-117*pulse,-147*pulse,-264*pulse))
  if name=='Bitten':target=shoulder+V((245,125*s,-430+555*pulse));direction=V((1,0,pulse));curl=28
  if name=='Fall':target=shoulder+total@V((60,s*(140+180*pulse),-428));target.z-=259*(-tilt/90)**3;direction=total@V((-.46,0,-1))
  if name in ('Wave','Point') and s<0:
   u=sat(min(t,1-t)*5);u=u*u*(3-2*u)
   dst=V((212,-355+93*sin(3*phase),1728)) if name=='Wave' else V((551,-180,1450))
   target=target.lerp(dst,u);direction=direction.lerp(V((.14,.5*sin(3*phase),1)) if name=='Wave' else X,u);curl=4 if name=='Wave' else 43*u
  chain('upperarm'+a,'lowerarm'+a,target,pole)
  hand=(-Z).rotation_difference(direction.normalized());rot['hand'+a]=hand
  for j,n in enumerate(digits):
   angle=3 if (j==0 and s<0 and name in ('Point','Pistol','LongGun')) else curl
   q=hand
   for k in range(3):
    if j==4:q=q@Q(Y,(9,12,6)[k])@Q(X,-s*angle*.27)
    else:
     loose=name in ('Idle','Portrait','Walk','Run','Wave','Fall','Bitten')
     bend=angle*(.82,1.15,.89)[k]+((-.33,-.045,.19,.43)[j]*min(18,angle) if loose else 0)
     q=q@Q(X,-s*bend)
    rot[n+'_0'+str(k+1)+a]=q
 for p in rig.pose.bones:
  n=p.name;basis=p.bone.matrix_local.to_quaternion();parent=p.parent
  q=rot[parent.name].inverted()@rot[n] if parent else rot[n]
  p.rotation_quaternion=basis.inverted()@q@basis
  p.location=basis.inverted()@offset*.001 if n=='pelvis' else V((0,0,0))
def animate(o,name):
 sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=CLIPS[name][0]+1
 act=bpy.data.actions.new('A_'+name);act.use_fake_user=True;o.animation_data_create().action=act
 prev={}
 for frame in range(1,sc.frame_end+1):
  pose(o,name,(frame-1)/(sc.frame_end-1))
  for b in o.pose.bones:
   if b.name in prev and prev[b.name].dot(b.rotation_quaternion)<0:b.rotation_quaternion.negate()
   prev[b.name]=b.rotation_quaternion.copy();b.keyframe_insert('rotation_quaternion',frame=frame)
   if b.name=='pelvis':b.keyframe_insert('location',frame=frame)
 sc.frame_set(1)
 return act
