base(scale=1.08)
begin()
# A coiled bun with locks streaming out under the bandanna.
c=V((-67,0,1766))
oval(c,(69,83,67),9,B,25,15)
for i in range(45):
 a=i*2.4;d=V((cos(a),sin(a),0));t=d.cross(Z)
 path=[c+(d*(67+8*sin(3*i))+t*(19*sin(2*f+i)+39*cos(f)))*sin(f)+Z*(69*cos(f)+7*sin(4*f+i)) for f in lin(-.25,2.72,16)]
 tube(path,[2]+[7+2*sin(u*.3+i) for u in range(14)]+[2],9 if i%3 else 4,B,6)
 tube([p+(p-c).normalized()*(11+4*sin(j+i)) for j,p in enumerate(path)],1.26,4 if i%2 else 3,B,4)
for i in range(4):
 rr=loft([(1655+15*i+j,-8,0,r,r*.928) for j,r in ((-13,104),(-4,120),(8,120),(22,107),(31,95))],8,B,42,1,lambda p,j,a:p+Z*(24*cos(a)+16*sin(a+i*.6)+3*sin(5*a+j*.4)))
 wire(rr[2],1.82,8,B)
for s in signs:
 for j in range(6):
  tube([(-41+j*8,91*s,1662),(-8+j*6,101*s,1620),(-22+j*7,105*s,1570),(-61+j*7,93*s,1536+8*sin(j))],[4,7,6,.62],4 if j%2 else 9,B,6)
for j in range(2):
 grid=[]
 for v in lin(0,1,17):
  row=[]
  for u in lin(-1,1,33):
   a=u*1.65;f=abs(u);r=115+v*29+5*sin(6*a+v*7)+7*j
   row.append(V((r*cos(a)+v*16,r*.83*sin(a),1617+9*sin(a*4+v*8)-v*(225-138*f+28*u-62*j))))
  grid.append(row)
 edge=sheet(grid,lambda p:V((-p.x,-p.y,0)).normalized()*8,15,B)
 sewing(grid[-1],1.28,9,B,9);fringe(grid[-1],15,B,7)
headstrap(1646)
# Spoon, pivot, concentric lens tubes, compound magnifier and shade.
for s in signs:
 c=V((36,s*104,1650))
 lathe(c,s*Y,[(-19,20),(0,22),(5,21),(9,17)],6,B,22);bolt(c+Y*s*10,s*Y,8)
 tube([c+s*Y*9,(94,92*s,1651),(131,64*s,1658)],6,6,B)
 lens((131,42*s,1652),X,39,B,6,36)
 ring((116,42*s,1652),X,40,5,3,B)
tube([(106,-117,1651),(115,-119,1698),(140,-92,1736),(139,0,1739),(138,65,1729)],4.4,6,B)
for q in ((105,-117,1651),(115,-119,1698),(140,-92,1736)):bolt(q,-Y,7)
n=V((.48,0,.879)).normalized()
c=V((170,-23,1751));t=Y.cross(n)
edge=[c+Y*66*sp(cos(a),.75)+t*39*sp(sin(a),.75) for a in sampleloop(34)]
wire(edge,4,6,B);skin([edge,[p-6*n for p in edge]],7,B)
for i in range(2):
 q=V((183+37*i,6+i*29,1644-12*i))
 lens(q,X,23-i*9);tube([(133,66,1681),(q.x-7,q.y,1683-7*i),q-X*7+Z*(20-9*i)],3,6,B);lathe(q-X*7+Z*(39-7*i),X,[(-5,5),(5,5),(7,4)],6,B,12)
tube([(14,-108,1579),(1,-116,1652),(-18,-125,1694)],5,6,B)
oval((-23,-125,1708),(17,5,26),6,B,18,10)
box((3,-121,1646),(28,10,25),3,B,3);bolt((3,-127,1646),-Y,5)
end('Watch repair optics',6)
begin()
collar(15,1484)
for s in signs:
 b='lowerarm'+side(s);cuff(s,3,189,1.08)
 n=Y*s;d=V((-.23,-s*.20,1)).normalized();u=n.cross(d).normalized();n=d.cross(u)
 rot=Matrix((u,n,d)).transposed().to_quaternion()
 def q(x,y,z):return V((42,335*s,999))+u*x+n*y+d*z
 box(q(0,58,0),(99,44,166),11,b,6,rot)
 for j in signs:
  tube([q(49*j,81,z) for z in (-82,80)],4.5,3,b)
  for k in range(10):
   z=-71+k*15;tube([q(48*j,65,z),q(51*j,70,z+3),q(45*j,85,z+6)],1.72,9,b,5)
 for k in (-1,0,1):
  z=k*52;y=82+32*(k==-1)
  box(q(0,y,z),(82,6,44),5,b,3,rot)
  box(q(0,y+5,z),(33,5,15),6,b,1,rot)
  tube([q(x,y+v,z) for x,v in ((-14,5),(-14,12),(14,12),(14,5))],3.4,6,b,6)
  if k==-1:
   box(q(0,94,z-20),(82,42,5),5,b,1,rot)
   for j in signs:box(q(39*j,95,z),(4,40,42),5,b,1,rot)
   for i in range(3):
    p=q(-20+i*20,96,z);lathe(p,d+u*.27,[(-18,7),(21,7),(25,8),(27,8)],6,b,12)
 handpatch(s)
 band([(-168,129*s,1271),(-95,150*s,1428),(-23,158*s,1480),(60,145*s,1456),(102,140*s,1411),(135,127*s,1341),(148,119*s,1261),(103,166*s,1163),(51,183*s,1063),(-50,170*s,1041)],39,Y,trunk)
 buckle((135,127*s,1341),Y,Z,trunk,47,44,4)
 pocket(s,89,1160,110,122,15)
band([front(y,1267,21) for y in lin(-123,123,16)],31,Z,trunk)
buckle(front(0,1267,24),Y,Z,trunk,48,38,3)
toe(5)
end('Haberdashery')
begin()
# Strapped stool with one darned sock protecting a leg.
c=V((-188,0,1283));n=V((-.96,0,.28)).normalized()
lathe(c,n,[(-24,208),(-14,222),(8,222),(15,216),(19,195)],3,S,48)
ring(c+n*16,n,207,4,11,S,40)
for i in (-1,0,1):
 a=V((-222,127*i,1336-86*(i==0)));d=V((-.36,.16*i,1 if i else -1)).normalized()
 lathe(a,d,[(-31,34),(24,32),(38,25),(351,19),(367,22),(377,16)],3,S,18)
 for j in (37,58,340):ring(a+j*d,d,26 if j<100 else 22,3,6,S,16)
 if i==-1:
  lathe(a,d,[(272,25),(285,31),(310,25),(371,25),(392,20),(397,9)],9,S,21)
  for u in (319,334):ring(a+u*d,d,26,5,8,S)
for j in range(2):
 wire([V(((162+4*cos(a*37+j*pi))*cos(a),(195+4*sin(a*37+j*pi))*sin(a),1026+5*cos(a*37+j*pi))) for a in sampleloop(100)],6,9,P)
end('Sitting room')
begin()
for k in signs:
 path=[V((165+25*sin(a*.5),k*36*(1-cos(a)),1024+27*sin(a)-a*2)) for a in lin(0,6.28,17)]
 tube(path+[V((195,32*k,898+20*k)),V((211,24*k,784+54*k))],6,9,P,7)
oval((176,0,1019),(18,18,15),9,P,12,7)
mug((-208,-187,813),13)
tube([(-98,-164,1023),(-179,-183,975),(-214,-185,901)],6,6,P)
end('Drawstring and tea',9)
headview=((39,0,1631),-48,6,492)
risk=((43,-355,981),-86,20,380)
