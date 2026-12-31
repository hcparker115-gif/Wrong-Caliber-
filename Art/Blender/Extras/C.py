base(1,1,False,scale=1.09)
for v in arms.data.vertices:
 q=v.co*1000
 t=sat((1090-q.z)/67)
 if t:
  c=V((70-.24*(q.z-890),copysign(350-.21*(q.z-890),q.y),q.z))
  v.co=q.lerp(c,.26*t)*.001
arms.data.update()
begin()
# Riveted letter-box helmet. The opening is a cut-out between separate rolled returns.
def shell(a,z,r=0):
 t=(z-1503)/261
 return V(((125+t*10+r)*cos(a)-10*t,(114+10*t+r)*sin(a),z+4*cos(a-.41)))
for z1,z2,left,right in [(1505,1637,-pi,pi),(1659,1760,-pi,pi),(1636,1660,.572,tau-.572)]:
 grid=[[shell(a,z) for a in lin(left,right,60)] for z in lin(z1,z2,6)]
 sheet(grid,lambda q:V((-.095*q.x,-.09*q.y,0)),0,B)
for z in (1508,1515,1734,1754):wire([shell(a,z,1) for a in sampleloop(60)],5.2 if z==1508 else 3.3,0,B,7)
grid=[[shell(a,z,-11) for a in lin(-.658,.658,23)] for z in (1631,1668)]
sheet(grid,-X*9,12,B)
for z in (1637,1659):tube([shell(a,z) for a in lin(-.572,.572,23)],1.35,5,B,5)
grid=[[shell(a,1698-v*32,3+v*23) for a in lin(-.69,.69,25)] for v in (0,.26,.87,1)]
edge=sheet(grid,-X*7-Z*5,6,B);wire(edge,2,6,B,5)
for s in signs:
 for z in (1661,1680,1696):
  q=shell(.704*s,z,3);bolt(q,radial(.704*s),5,B)
 for z in (1537,1622,1720):studset(shell(.891*s,z),radial(.891*s),4,B)
 edge=[shell(1.58*s,z,2) for z in lin(1511,1755,14)]
 tube(edge,4.6,0,B)
 for z in (1649,):
  q=shell(1.58*s,z,8)
  box(q,(58,7,55),5,B,4)
  for x in signs:
   for v in signs:bolt(q+X*(19*x)+Z*(17*v)+Y*5*s,Y*s,4.6,B)
  for j in range(3):lathe(q+Y*s*4+Z*(j*21-21),Z,[(-10,9),(-8,11),(7,11),(10,9)],6 if j==1 else 5,B,16)
# Tilted stove-pipe lid, off-centre handle screws, key and escutcheon.
lid=loft([(z,-9,0,r,r*.939) for z,r in [(1744,114),(1747,142),(1752,151),(1757,154),(1762,151),(1771,136),(1782,103),(1790,48),(1792,11)]],0,B,54,1,lambda p,j,a:p+Z*(.111*p.y+.05*p.x))
wire(lid[3],3.8,0,B,6);wire(lid[4],1.6,5,B,5)
q=V((130,0,1576));box(q,(11,29,47),5,B,5);frame(q+X*6,Y,Z,28,47,2.5,6,B)
oval(q+X*6+Z*8,(4,8,9),12,B,14);box(q+X*7-Z*6,(5,10,22),12,B,2)
tube([q+X*5-Z*5,q+X*22-Z*6,q+X*32-Z*12,q+X*36-Z*26,q+X*31-Z*35],3.8,6,B,8)
ring(q+X*32-Z*37,V((1,.5,0)),12,3,6,B,21);u=q+X*31-Z*50
tube([u,u+V((9,0,-48))],3.8,6,B,9)
for j in (36,45):box(u+V((8,6,-j)),(7,15,5),6,B,1.6)
shell_obj=end('The Royal Mail',6)
# Avoid polar and meridional stretching at the side of the letter box.
me=shell_obj.data;data=me.uv_layers[0].data
for face0 in me.polygons:
 u,v=data[face0.loop_start].uv
 if u>.25 or v<.75:continue
 for ix in face0.loop_indices:
  p=me.vertices[me.loops[ix].vertex_index].co
  if face0.center.z>1.746 and abs(face0.normal.z)>.5:data[ix].uv=uv(0,sat(.5+p.x*2.96),sat(.5+p.y*3.17))
  else:data[ix].uv=uv(0,.5+atan2(p.y,p.x+.005)/tau,sat((p.z-1.498)/.258))
me.update()
begin()
collar(1,1541,117,15,136,17);placket(1,-2)
for s in signs:
 cuff(s,1 if s<0 else 4,137,1.235)
 path=[front(s*(20+128*u),1341+94*u,10) for u in lin(0,1,15)]
 grid=[[p+Z*(v*44)+X*(4+6*sin(pi*v)) for p in path] for v in lin(-.42,1,6)]
 panel(grid,1,depth=19,edge=2.3,thread=9)
 button(grid[3][6]+X*4,11)
plume(-1,1)
for i,a in enumerate(sampleloop(33)):
 q=V((86*cos(a),-231-68*sin(a),1439-21*sin(a)-8*cos(a)**2))
 dir=V((cos(a),-sin(a),0))
 tube([q+Z*8,q+dir*11-Z*14,q+dir*14-Z*39,q+dir*16-Z*(65+6*sin(5*i))],[3.1,3.7,3.3,1.3],9,'upperarm_r',5)
pin=front(-93,1362,25);frame(pin,Y,Z,64,13,2,6,trunk,5,4)
for s in signs:
 grid=[[pin+Y*(s*(3+24*u)+v*9)+V((5+8*sin(pi*u)+3*sin(v*4),0,-14-62*u+v*4+3*cos(5*v))) for v in lin(-1,1,6)] for u in lin(-.18,1,11)]
 panel(grid,8,depth=4,edge=.9);fringe(grid[-1],8,trunk,7)
p=front(74,1378,24)
tube([p-Y*30-Z*15,p+Y*28+Z*15],3.4,13,trunk,8)
oval(p+Y*31+Z*17,(6,11,15),13,trunk,14)
stud(p-Y*28-Z*14,8,6,trunk)
end('Pensioned epaulette')
include('tails.py');tails(1,198)
begin()
# Charges ledger buckled upright at the left ribs. Separate signatures, loose bills, knotted cord.
smallbook((171,113,1211),Quaternion(X,-.21)@Quaternion(Z,.21),S,163,242)
band([(105,47,1111),(182,49,1118),(210,74,1121),(196,176,1121),(174,196,1127),(112,202,1130),(52,162,1132)],26,Z,S,3,None)
buckle((207,117,1122),Y,Z,S,34,31,2.6)
for y in (66,170):studset((207,y,1120),X,4.3,S)
# The folding gate crank is parked in a socket for gesturing.
q=V((187,-221,944))
stripe([(75,-167,1019),(111,-216,1018),(177,-220,995),q],25,3,P,Y,7)
lathe(q,Y,[(-45,19),(-39,23),(-27,23),(-25,15),(25,15),(28,23),(42,23),(45,19)],5,P,20)
tube([q-Y*36,q-Y*71,q-Y*71+Z*-124,q-Y*99-Z*138],13,5,P,12)
lathe(q-Y*90-Z*138,-Y,[(0,14),(7,19),(11,22),(74,19),(82,13)],0,P,20)
for d in (7,78):ring(q-Y*(90+d)-Z*138,Y,18,3,6,P,18)
end('Ledger and gate crank',9)
headview=((0,0,1604),-39,-4,479)
risk=((32,-61,545),-27,5,728)
