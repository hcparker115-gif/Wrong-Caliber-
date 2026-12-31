base(scale=1.33)
for v in jacket.data.vertices:
 p=v.co
 if p.x>0:p.x+=.048*gauss(p.z-1.16,.123)*sat(p.x/.06)*sat((p.z-1.051)/.077)
jacket.data.update();chest=tree(jacket)
begin()
# Sewn hide hood, dark curved eye strip and slotted breather plate.
rr=loft([(z,0,0,x,y) for z,x,y in [(1444,107,109),(1478,118,118),(1493,112,112),(1504,101,98),(1522,111,103),(1537,103,95),(1563,111,100),(1603,117,98),(1661,108,96),(1718,96,92)]],3,trunk,42,1,lambda p,i,a:p+Z*(6*sin(a*3+.8*i)+4*cos(4*a)))
for i in (10,31):sewing([r[i] for r in rr],1.1,9,trunk,12)
visor(1656,.99,33)
def vent(a,z,d=0):return V(((128+d)*cos(a),(109+d)*sin(a),z+9*abs(a)))
grid=[[vent(a,z) for a in lin(-.96,.96,27)] for z in lin(1528,1618,8)]
rim=sheet(grid,lambda p:-V((p.x,p.y,0))*.14,3,B);wire(rim,3,11,B,5)
for i in range(-3,4):
 a=i*.192;path=[vent(a,1544+abs(i)*3,2),vent(a,1596-abs(i)*3,2)]
 tube([p-X*3 for p in path],5.8,12,B,10)
 d=V((-sin(a),cos(a),0));c=(path[0]+path[-1])*.5
 frame(c+X,d,Z,13.6,56-6*abs(i),1.93,11,B,5,4)
for s in signs:
 for z in (1540,1603):bolt(vent(s*.81,z,3),radial(s*.81),4,B)
# Watch cap has individual ribbing, face seam, a folded welt and a slouched crown.
rr=loft([(z,x,0,r,.918*r) for z,x,r in [(1684,-6,111),(1689,-7,122),(1696,-8,125),(1727,-12,123),(1733,-14,121),(1737,-16,109),(1751,-24,107),(1782,-31,94),(1805,-44,73),(1815,-55,46),(1818,-57,14)]],8,B,52,1,lambda p,i,a:p+Z*(15*cos(a)+.05*p.y+3*cos(a*4+.14*i)))
for i in (1,4):wire(rr[i],3.3,8,B,5)
for a in sampleloop(72):
 path=[V((x+r*cos(a),.92*r*sin(a),z+15*cos(a)+.05*r*sin(a)+3*cos(a*4+.4))) for z,x,r in ((1689,-7,122),(1696,-8,126),(1727,-12,124),(1734,-14,120))]
 tube(path,2.73,8,B,5)
for j in range(0,52,2):tube([r[j] for r in rr[5:]],2.6,8,B,5)
grill=end('Stoker cap and louvres',6)
for f in grill.data.polygons:
 data=grill.data.uv_layers[0].data
 u,v=data[f.loop_start].uv
 if .75<u and v>.75 and f.center.x>.061 and 1.525<f.center.z<1.62:
  for k in f.loop_indices:
   p=grill.data.vertices[grill.data.loops[k].vertex_index].co
   data[k].uv=uv(3,.5+p.y*4.,sat((p.z-1.516)/.12))
begin()
placket(15)
box((-153,0,1311),(97,451,279),3,S,11)
for s in signs:
 pocket(s,82,1302,92,113,15)
 # Twin accumulator yokes and genuine continuous helical springs.
 x=-163;y=210*s
 hoop=[(x,y+84*s,1221),(x,y+84*s,1642)]+[(x,y+84*cos(a)*s,1642+100*sin(a)) for a in lin(.04,pi,21)]+[(x,y-84*s,1302)]
 tube(hoop,18,5,S,10)
 for a in (-84,84):
  q=V((x,y+a*s,1372));box(q,(51,59,128),3,S,8);bolt(q+X*25,X,10,S)
 box((x,y,1378),(70,207,47),5,S,7)
 for z in (1432,1693):
  ring((x,y,z),X,23,6.9,5,S,18)
  ring((x,y,z+(19 if z>1500 else -19)),Y,17,5,5,S,14);tube([(x,y,z+(-29 if z<1500 else 29)),(x,y,1399 if z<1500 else 1742)],7,5,S,8)
 tube([(x,y,1448),(x,y,1682)],12,5,S,10)
 tube([(x+27*cos(a),y+27*sin(a),1452+219*a/(22*pi)) for a in lin(0,22*pi,181)],8.1,13,S,7)
 c=V((143,154*s,1325));d=Y*s
 lathe(c,d,[(-36,31),(-29,36),(-19,36),(-18,30),(18,30),(23,36),(29,36),(33,30)],6,S,20)
 lathe(c,d,[(-22,33),(22,33)],9,S,26);bolt(c+d*34,d,10,S)
 from seams import smooth
 arc=smooth(list(map(V,[(-162,170*s,1390),(-91,168*s,1444),(-25,159*s,1465),(35,158*s,1465),(87,155*s,1445),(129,154*s,1384),c])),False)
 band(arc,46,Y,trunk,3,9)
 below=[front(s*(124+25*u),1040+268*u,14) for u in lin(0,1,26)]
 below[-1]=c
 band([front(s*125,1015,5)]+below,42,Y,trunk,3,9)
 buckle(below[15]+X*4,Y,Z,trunk,48,46,3)
 for i in (4,7,19):studset(below[i]+X*4,X,4,trunk)

 cuff(s,3,159,1.13);handpatch(s)
 b=leg(s);trousers=tree(legs);rows=[]
 for z in [-18,-11,0,11,18]:
  path=[]
  for a in sampleloop(46):
   center=V((13,s*109,646+s*18*cos(a)+z));d=V((cos(a),s*sin(a),0))
   p=trousers.ray_cast(center+d*121,-d,86)[0]
   path.append((p if p else center+d*96)+d*8)
  rows.append(path)
 connect(rows+[[p-d*12 for p,d in zip(row,[V((cos(a),s*sin(a),0)) for a in sampleloop(46)])] for row in rows[::-1]],3,b)
 for row in (rows[0],rows[-1]):wire(row,1.85,11,b,5)
 buckle(rows[2][23]+X*4,Y,Z,b,53,40,4)
q=V((-159,335,1598))
tube([(-159,278,1666),(-159,307,1651),(-159,335,1640),q],4,9,S)
lathe(q,Z,[(-43,31),(-37,29),(-26,18),(-2,11),(1,4)],6,S,23)
oval(q-Z*45,(8,8,8),6,S)
end('Two spring windlass')
begin()
mug((212,-149,853),14)
stripe([(112,-148,1027),(182,-149,1012),(212,-149,948)],19,3,P,Y,6)
end('Lunch pail',9)
headview=((-49,0,1605),-27,-3,710)
risk=((-168,-208,1558),-163,2,515)
