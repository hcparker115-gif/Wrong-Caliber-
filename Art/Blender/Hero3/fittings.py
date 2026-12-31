from fabricate import *
from mathutils.bvhtree import BVHTree
import hero1_motion as motion
P='pelvis'
def boots(s):
 a=side(s);y=s*113
 def bind(q):return blend('foot'+a,'ball'+a,(q.x-68)/97)
 def bend(q,j,f):
  q.z+=13*sat((q.x-114)/82)**2+3*sat((-q.x-60)/42);q.y+=s*5*sin(f)**2-6*s*sat((q.x-85)/100)
  return q
 sole=loft([(8,54,y,143,64),(11,54,y,147,67),(27,54,y,147,67),(31,54,y,145,66),(34,54,y,146,67),(41,54,y,144,66),(44,54,y,141,64)],[4,4,2,4,8,2],bind,32,.69,bend)
 wire(sole[-2],1.7,3,bind,5)
 for u in (-66,-39,35,62,89,116,143,167):
  for k in signs:box((u,y+26*k,6+12*sat((u-110)/88)**2),(23,48 if u<156 else 34,13),4,bind,3,Quaternion(Z,k*.18))
 rr=loft([(36,54,y,141,63),(45,54,y,141,63),(61,57,y,137,62),(75,56,y,133,61),(84,52,y,124,60),(91,41,y,112,58),(97,24,y,94,58),(104,8,y,76,57),(117,-1,y,67,58),(131,-3,y,60,53),(153,-7,y,54,50),(175,-8,y,50,46)],10,bind,28,.74,bend)
 for k in signs:
  row=[rr[j][14+int(k*v)] for j,v in enumerate([7,7,6,6,6,5,4,3,2,2,2,2])]
  tube(row,2,3,bind,5)
  path=[]
  for j,(x,z) in enumerate([(121,96),(98,105),(80,116),(69,130)]):
   c=V((x,y+k*26,z));d=V((.39,.11*k,.87)).normalized();stud(c,5,6,bind,d,8)
   m=V(((x+([98,80,69,63][j]))*.5,y,z+9))
   path.extend([c+d*2,m,c+V((0,-k*52,0))+d*2]);k=-k
  tube(path,2.6,13,bind,6)
 arc=[V((139+9*cos(t*pi/2),y+61*sin(t*pi/2),43+47*cos(t*pi/2)**.62)) for t in np.linspace(-1,1,15)]
 tube(arc,2.2,3,bind,6)
 sewing(arc,.93,7,bind,9.1)
def glove(s):
 a=side(s);b='hand'+a
 def wrist(p):return blend(b,'lowerarm'+a,(p.z-848)/102)
 rr=loft([(804,69,s*349,37,17),(814,69,s*349,47,22),(827,69,s*350,50,23),(848,70,s*350,49,25),(859,72,s*349,50,25),(876,73,s*350,44,31),(889,70,s*349,39,33),(902,69,s*349,39,33),(920,67,s*346,37,34)],8,wrist,22,.82)
 for k in (2,5):tube([p+Y*s*.9 for p in rr[k] if abs(p.y)>354],1.05,3,wrist,5)
 cuff=loft([(874,72,s*350,44,35),(879,71,s*349,46,36),(895,70,s*349,43,36),(909,68,s*348,41,35),(915,67,s*347,43,38),(933,63,s*346,45,36),(940,62,s*345,43,36)],3,wrist,20,.91)
 for j in (1,-1):wire(cuff[j],2.25,1,wrist,5)
 box((66,385*s,910),(51,7,19),1,wrist,3);stud((85,s*389,910),4,6,wrist,Y*s)
 for j,n in enumerate(motion.digits):
  ns=[n+'_0'+str(k+1)+a for k in range(3)]
  pp=[motion.bones[k][0] for k in ns]+[motion.bones[ns[-1]][1]];d=(pp[-1]-pp[0]).normalized()
  def digit(p):
   k=(p-pp[0]).dot(d)
   if k<10:return blend(b,ns[0],(k+10)/20)
   if k<45:return blend(*ns[:2],(k-(pp[1]-pp[0]).length+9)/18)
   return blend(*ns[1:],(k-(pp[2]-pp[0]).length+8)/16)
  path=[pp[0]-d*13,pp[0],pp[1]-d*6,pp[1],pp[1]+d*4,pp[2]-d*3,pp[2],pp[-1]-d*8,pp[-1]-d*3,pp[-1]]
  rad=[13.5,12.2,11.8,11.55,11.2,10.5,10.4,9.85,8.1,4.55];rad=[r*(1.25 if j==4 else .89 if j==3 else .95) for r in rad]
  tube(path,rad,8,digit,10,1.09,X)
  # Run a single low cord over the outer finger and tuck the thread below the tip.
  tube([v+V((.48,s*.87,0))*r*.97 for v,r in zip(path[:-1],rad)],.61,3,digit,4)
  if j<4:
   for i in [3,6]:
    c=path[i]+Y*s*rad[i];tube([c-X*6-Y*s*2,c-Y*s*.3+Z*.71,c+X*6-Y*s*2],.62,2,digit,4)
def belt():
 rows=[]
 for z,r in [(994,3),(997,6),(1032,6),(1035,3),(1035,-5),(994,-5)]:
  rows.append([V((4+(133+r)*sp(cos(a),.89),(184+r)*sp(sin(a),.89),z-13*sin(a))) for a in sampleloop(48)])
 connect(rows,1,P)
 for j in [1,2]:wire(rows[j],1.37,3,P,5)
 for a in [-2.2,-1.36,-.72,.39,1.38,2.15,3.04]:
  c=V((4+141*sp(cos(a),.89),191*sp(sin(a),.89),1016-13*sin(a)));box(c,(10,20,54),2,P,3,Quaternion(Z,a));stud(c+rad(a)*5,3,6,P,rad(a),8)
 box((147,-14,1015),(8,101,29),3,P,3)
 frame((155,5,1014),Y,Z,54,43,3.6,6,P,8,5);tube([(154,-22,1014),(159,-18,1014),(158,21,1014),(159,31,1014),(156,34,1014)],3,6,P)
 for y in range(-54,4,16):stud((151,y,1015),2.6,4,P,X,7)
def rad(a):return V((cos(a),sin(a),0))
def strap():
 ob=parts['Boiler'];tree=BVHTree.FromPolygons([v.co*1000 for v in ob.data.vertices],[p.vertices[:] for p in ob.data.polygons])
 def hit(q,d):
  p,n,_,_=tree.ray_cast(q,d)
  if p is None:raise ValueError(str(q))
  return p-d*(7.6+9.6*gauss(p.z-1081,24)+3.6*gauss(p.z-1463,24))
 runs=[]
 for k in signs:
  rows=[]
  for z in np.linspace(1041,1440,28):
   y=-154+32*((z-1018)/422)**3 if k>0 else 112-(z-1018)*.556
   rows.append([hit(V((k*440,y+dy,z)),-X*k) for dy in [-18,-16,0,16,18]])
  runs.append(rows)
 back,front=runs;cap=[]
 for i in range(1,12):
  cap.append([hit(V((q.lerp(r,i/12).x,q.lerp(r,i/12).y,1800)),-Z) for q,r in zip(front[-1],back[-1])])
 rows=front+cap+back[::-1]
 def inside(p):return -3.8*V((p.x,0,max(0,p.z-1435)*2)).normalized()
 for k in range(2):
  rows=[rows[0]]+[[p.lerp((a+c)/2,.54) for a,p,c in zip(rows[i-1],rows[i],rows[i+1])] for i in range(1,len(rows)-1)]+[rows[-1]]
 # Normalise the tape's true width after projecting it across the convex shoulder.
 for j,row in enumerate(rows):
  v=(rows[min(len(rows)-1,j+1)][2]-rows[max(0,j-1)][2]).normalized()
  u=(row[-1]-row[0]).normalized();u=(u-v*u.dot(v)).normalized()
  rows[j]=[row[2]+u*x+inside(row[2])*(.26*(x/18)**2) for x in (-18,-15,0,15,18)]
 # Bring the final turn in front of the leather hanger. Lay the return down
 # over the crossbar, at a tangent to the waist rather than the pocket flap.
 for j in range(5):
  center=V((128-4.2*j,-147-2.2*j,1062+j*10))
  axis=V((.65,.76,0)).normalized()
  rows[j]=[point.lerp(center+axis*v,(1-j/5)**1.55) for point,v in zip(rows[j],(-18,-15,0,15,18))]
 for j in [5,20]:
  m=rows[j][2];u=(rows[j][-1]-rows[j][0]).normalized();v=(rows[j+1][2]-rows[j-1][2]).normalized();n=u.cross(v).normalized()
  frame(m+n*5,u,v,45,30,2.9,6,trunk,7,5)
  tube([m-u*22+n*1,m+u*22+n*1],3.2,6,trunk)
  rows[j]=[p+n*7 for p in rows[j]]
 sheet(rows,inside,0,trunk)
 for i in [1,-2]:
  tube([r[i] for r in rows],1.36,1,trunk,5)
  sewing([r[i]-inside(r[i])*.4 for r in rows],.57,7,trunk,9)
 # Each strap doubles back round a brass crossbar on its riveted belt keeper.
 for j in (0,-1):
  p=rows[j][2];u=(rows[j][-1]-rows[j][0]).normalized()
  n=u.cross(Z).normalized()
  if n.dot(p)<0:n=-n
  bar=p-Z*4+n*4
  hw=P
  frame(bar+Z*2,u,Z,44,27,2.7,6,hw,6)
  tube([bar-u*22,bar+u*22],2.9,6,hw,7)
  fold=[p,p+n*1-Z*8,p+n*4-Z*10,p+n*8-Z*8,p+n*9+Z*3,p+n*8+Z*28,p+n*7+Z*37]
  sheet([[q+u*x for x in (-17,17)] for q in fold],-n*3.1,0,hw)
  # Riveted keeper closes on the outer belt wall.
  keeper=[bar+n*2-Z*9,bar-n*4-Z*15,bar-n*13-Z*11,bar-n*18+Z*7,bar-n*24+Z*12]
  if j==0:keeper=[bar+n*2-Z*10,bar+n*2-Z*26,bar-n*8-Z*34,bar-n*28-Z*32,bar-n*38-Z*8]
  sheet([[q+u*x for x in (-12,12)] for q in keeper],-n*4,1,hw)
  stud(fold[-2]+n,3.3,6,hw,n)
 # Follow the yoke when the clavicle rotates. Transfer the weight mix from
 # the closest cloth triangle, then normalise before exporting.
 # Compute the barycentric coordinates directly in object space.
 for j,pt in enumerate(mesh.vs):
  if pt.z<1.29:continue
  loc,normal,idx,dist=tree.find_nearest(pt*1000)
  vv=[ob.data.vertices[i] for i in ob.data.polygons[idx].vertices]
  aa,bb,cc=[v.co for v in vv];tri=(bb-aa).cross(cc-aa);area=max(1.e-23,tri.length_squared)
  local=loc*.001-aa;v1=local.cross(cc-aa).dot(tri)/area;v2=(bb-aa).cross(local).dot(tri)/area
  ww=[1-v1-v2,v1,v2];weights={}
  for v,k in zip(vv,ww):
   for group in v.groups:
    name=ob.vertex_groups[group.group].name;weights[name]=weights.get(name,0)+max(0,k)*group.weight
  weights=sorted(weights.items(),key=lambda q:-q[1])[:4];total=sum(w for key,w in weights)
  if total:mesh.ws[j]={key:w/total for key,w in weights}
 return rows[0][2]
def carry():
 c=V((54,-214,863));rot=Quaternion(Z,-1.12);n=rot@X;u=rot@Y
 def p(x,y,z):return c+n*x+u*y+Z*z
 # Float the leather off the raised thigh on the folded hanger. The two
 # upper returns keep their existing belt sockets while the shell flares out.
 def offsetbag(pt):
  delta=pt-c;u0=sat((delta.z-89)/80)
  shell=c+Quaternion(Z,-.29)@delta-Y*32+max(0,-delta.dot(n))*.49*n
  shell.y-=10*sat((shell.x-75)/36)*sat((-shell.y-161)/36)
  return shell.lerp(pt,u0)
 begin()
 mesh.trans=offsetbag
 for v in [-55,55]:
  path=[p(-18,v,51),p(-16,v,108),p(-21,v,146),p(-29,v,179),p(-33,v,196),p(-39 if v>0 else -44,v,198),p(-33 if v>0 else -43,v,172)]
  path=[q+u*(copysign(23,v)*sat((q.z-935)/60)) for q in path]
  sheet([[q-u*11,q+u*11] for q in path],-n*5,1,P)
  frame(p(-12,v,105),u,Z,36,29,3.6,6,P)
  stud(p(-10,v+copysign(15,v),126),4,6,P,n)
 box(c,(74,173,172),1,P,24,rot)
 for k in signs:
  box(p(0,k*83,-2),(58,12,141),3,P,6,rot)
  tube([p(18,k*89,-62),p(26,k*89,13),p(20,k*89,64)],2,2,P,5)
 for i in (0,1):
  grid=[]
  for j in range(9):
   y0=77 if not i else 88
   grid.append([p((36 if not i else 47)+5*cos(v*pi/2)+3*sin(j*.43+v),v*(y0-9*gauss(j,1)),(-79+17*j if not i else 4+10*j)+10*abs(v)**4) for v in np.linspace(-1,1,13)])
  if i:grid.extend([[p(x,v*87,z+4.6*cos(v*2.8)+3.8*sin(v*4.2+x*.026)) for v in np.linspace(-1,1,13)] for x,z in [(38,91),(26,96),(8,97),(-15,92),(-31,87),(-39,75),(-39,60)]])
  edge=sheet(grid,-n*6,3 if i else 1,P);tube(edge,1.65,2,P,5)
  sewing([q+n*.55+Z*5 for q in grid[0]],.94,7,P,10)
 for k in signs:stud(p(53,k*56,26),8,6,P,n,14)
 box(p(48,32,-31),(9,27,97),3,P,4,rot);frame(p(56,32,-7),u,Z,31,23,3.2,6,P)
 mesh.trans=lambda p:p
 close('Pouch',P,p(-45,0,182),'Leather')
 begin()
 # Deep-drawn enamel mug. The side loop takes the clip above its outboard end.
 d=(Z-.4*u).normalized();h=(u+.4*Z).normalized();at=p(110,-12,-161)+V((5,-12,0))
 lathe(at,d,[(-52,6),(-52,42),(-51,46),(-47,48),(44,48),(49,49),(51,48),(51,46),(48,45.8),(-47,45),(-48,7)],14,P,56)
 for z in [-47,49]:lathe(at+d*z,d,[(-2,47),(-1,50),(1.6,50),(2.6,47)],5,P,48,True)
 def m(x,z):return at+h*x+d*z
 from seams import smooth
 loop=[m(x,z) for x,z in [(45,-29),(54,-29),(65,-29),(74,-26),(80,-20),(82,-12),(82,20),(80,30),(74,37),(67,39),(58,39),(45,39)]]
 tube(smooth(smooth(loop,False),False),4.4,14,P,10)
 for z in [-29,39]:stud(m(48,z),7,5,P,h)
 q=m(67,39)
 frame(q-Z*3,n,Z,20,26,3.8,6,P,8,6)
 lug=offsetbag(p(51,32,-51))
 axis=Quaternion(Z,-.29)@n
 lathe(lug,axis,[(-4,9),(2,9.1),(4,7.8),(4,5),(0,4.85),(-4,5)],6,P,18,True)
 tube(smooth([lug-axis*4,lug+axis*6,offsetbag(p(61,32,-66)),offsetbag(p(66,32,-80)).lerp(q,.35),q-n*14+Z*9,q+Z*11],False),4.3,5,P,9)
 bolt(q+Z*9,n,3.1,P,6)
 close('Cup',P,p(52,32,-54),'Leather')['pivot_mm']=list(q)
 begin()
 top=V((215,-277,910));grid=[]
 for j in range(19):
  t=j/18
  def handkerchief(v):
   a=11.83*v+1.12*t+1.2*sin(t*3.67+1.81*v)
   w=1.95+48*t**.73
   return top+V(((1.5+9*t)*sin(a)+2.2*cos(a*1.82)+17*t+11*sin(3.3*t)+w*v*.83,-23*t+w*.42*v+(2+11*t)*cos(a)+9*sin(5*t)*t,-t*(208+48*v)+t*(10*sin(5*v+.81)+13*cos(a*.84)+18*abs(v)+6*sin(26*v))))
  grid.append([handkerchief(v) for v in np.linspace(-1,1,19)])
 edge=sheet(grid,-X*2.6,11,P);wire(edge,1.45,9,P,5)
 for k in (1,17):sewing([r[k]+X*.72 for r in grid],.72,7,P,7.7)
 sewing([v+X*.77 for v in grid[-2]],.68,7,P,7)
 for i,q in enumerate(grid[-1]):
  for k in range(3):
   tip=q.lerp(grid[-1][min(i+1,18)],.32*k)
   tube([tip,tip-Z*(3+i%4)+X*sin(i+k),tip-Z*(9+5*sin(4*i+k)+i%4)-Y*cos(i)*1.9+X*1.9],.57,9,P,3)
 close('Rag',P,(186,-226,910),'Leather')
 begin()
 first=V((143,-106,1040))
 # Stay on the outside of a lifted thigh. Resample the bent chain on arc length.
 run=[first.lerp(top,t)+V((19,-37,33))*sin(t*pi) for t in np.linspace(0,1,65)]
 lengths=np.cumsum([0]+[(r-q).length for q,r in zip(run,run[1:])])
 count=round(lengths[-1]/26.6)+1
 nodes=[V([np.interp(t,lengths,[p[i] for p in run]) for i in range(3)]) for t in np.linspace(0,lengths[-1],count)]
 for j,q in enumerate(nodes):
  axis=(nodes[min(j+1,count-1)]-nodes[max(0,j-1)]).normalized()
  across=(X-axis*axis.x).normalized();perp=axis.cross(across).normalized()
  frame(q,(across if j%2 else perp),axis,20 if j!=count-1 else 29,35,3.4,6,P,7,5)
 close('Chain',P,(134,-97,1040),'Leather')
 begin()
 frame(first+Z*9,u,Z,29,37,3.6,6,P,7,5);tube([first+u*14-Z*3,first+u*14+Z*23],3.82,6,P,8)
 sheet([[first+u*v+n*x+Z*z for v in [-11,11]] for x,z in [(4,13),(-4,-25),(-20,-32),(-44,1),(-48,22)]],-n*5,3,P)
 stud(first+Z*9+n*5,5,6,P,n)
 close('Clip',P,(134,-97,1040),'Leather')
def build():
 for s in signs:
  begin();boots(s);close('Boot'+side(s),'foot'+side(s),(0,s*113,98),'Leather')
  begin();glove(s);close('Glove'+side(s),'hand'+side(s),(70,s*350,900),'Leather')
 begin();mesh.trans=lambda p:p+Z*24;belt();close('Belt',P,(134,0,1040),'Leather')
 begin();q=strap();close('Sling','spine_03',(82.12728118896484,-153.99481201171875,1041.),'Leather')
 carry()
