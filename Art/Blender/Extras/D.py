base(scale=1.16)
begin()
# Rescued searchlight helmet. Cage bars bow out over each fluted reflector.
shell=loft([(z,x,0,r,r*.893) for z,x,r in [(1669,0,128),(1670,0,153),(1675,-2,157),(1681,-2,148),(1693,-3,128),(1725,-3,115),(1759,-6,87),(1774,-6,59),(1781,-6,23)]],5,B,53,.99,lambda p,j,a:p+Z*(18*cos(a)*sat((7-j)/6)))
wire(shell[2],3.7,6,B,6);wire(shell[3],2.3,5,B,6)
for a in sampleloop(12):bolt((125*cos(a),112*sin(a),1695+11*cos(a)),radial(a),4,B)
def lamp(loc,n,r,origin,tag=4,broken=False):
 p=V(loc);n=V(n).normalized();v=n.cross(Z).normalized();u=v.cross(n)
 rod=V(origin);joint=p-Z*r*.83
 tube([rod,rod.lerp(joint,.63)+X*3,joint,p-n*7],11,5,B,9)
 bolt(rod,X,7,B);bolt(joint,v,8,B)
 lathe(p,n,[(-r*.96,r*.31),(-r*.72,r*.64),(-r*.33,r*.92),(-r*.17,r),(0,r),(2,r*.94),(-r*.5,r*.56)],5,B,28,True)
 ring(p,n,r*.95,3.2,6,B,28)
 for a in sampleloop(6):studset(p+(v*cos(a)+u*sin(a))*.98*r,n,3.25,B)
 if broken:
  lathe(p,n,[(-r*.72,r*.55),(-r*.53,r*.46)],12,B,16)
  for a in (-.79,.79):tube([p-n*24,p+v*12*a-n*16,p+v*12*a+Z*8],2.5,6,B,6)
  return
 lathe(p,n,[(-9,r*.85),(-1,r*.92),(5,r*.69),(9,r*.33)],tag,B,25)
 for angle in (0,pi*.5):
  x=v*cos(angle)+u*sin(angle);y=u*cos(angle)-v*sin(angle)
  for s in signs:tube([p+x*(r*k)+y*s*.35*r+n*(1+14*(1-k*k)) for k in lin(-.93,.93,10)],2.61,5,B,5)
 for j in range(-3,4):
  t=j*.18
  tube([p+v*(r*k)+u*t*r+n*(9-9*k*k) for k in lin(-.73,.73,8)],1,9,B,4)
 tube([p-n*r*.88,p-n*r*1.33-Z*9,rod-X*22,(-63,-42,1758),(-112,0,1699)],5,12,B,6)
lamp((83,109,1848),(1,-.09,.026),64,(46,83,1741))
lamp((32,-122,1822),(.75,-.75,.15),45,(9,-105,1722))
lamp((108,0,1808),(1,0,0),33,(88,0,1745),10)
lamp((-43,-38,1903),(.6,-.54,.38),39,(-51,-31,1763),5,True)
lamp((-149,-27,1736),(-1,-.65,0),31,(-81,-33,1721),9)
for j in range(3):tube([(-117,-59,1671),(-93,-90,1725+j*4),(-48,-86,1779+j*5),(0,-48,1794+j*5),(54,4,1766+j*6),(87,48,1749)],5,12,B,6)
headstrap();glasses(37,1656);stitchmask()
for j in range(4):
 rr=loft([(1461+j*23+z,1,0,99+r,96+r) for z,r in [(-14,-8),(0,9),(13,10),(27,-5)]],1,trunk,32,.94,lambda p,i,a:p+Z*(7*cos(3*a+.63*j)+7*sin(a+2*j)))
end('Lights out',6)
begin()
# Salvaged hessian sandbags, pinched corners and cinched seams.
def sack(c,r,rot,b):
 c=V(c);rx,ry,rz=r
 def position(a,t):
  d=sp(cos(t),.53);l=sp(sin(t),.65)
  return c+rot@V((rx*sp(cos(a),.78)*d*(1+.065*sin(7*a+3*t)+.065*sin(a*3-t*7)) ,ry*sp(sin(a),.67)*d,rz*l+6.4*sin(a*5+2*t)+6*cos(3*a+2*t)+9*sin(a+t*.4)))
 rows=[[position(a,t) for a in sampleloop(22)] for t in lin(-1.547,1.547,10)]
 skin(rows,9,b)
 path=[r[10] for r in rows]+[r[21] for r in rows[::-1]]
 for i in range(-4,5):
  p=position(.01,i*.264)
  tube([p+rot@V((-8,-9,-3)),p+rot@V((3,-6,-1)),p+rot@V((3,7,2)),p+rot@V((-8,9,6))],1.35,4,b,4)
 wire(path,2.4,3,b,5);sewing(path,.86,4,b,13)
 d=rot@Y;q=c+d*ry*.86
 tube([q,q+d*ry*.12,q+d*ry*.24],[23,10,18],9,b,8)
 ring(q+d*ry*.12,d,11,2.8,3,b,12)
for s in signs:
 sack((0,178*s,1439),(139,85,59),Quaternion(X,-s*.34),S)
 for j in range(3):
  sack((114,97*s,1097+118*j),(81,108,73),Quaternion(X,s*(.21-j*.122))@Quaternion(Y,-.14+.125*j),trunk)
  sack((-111,88*s,1098+j*119),(72,108,71),Quaternion(X,.12*s),trunk)
 path=[(-127,s*111,1096),(-165,s*127,1342),(-121,156*s,1451),(-42,164*s,1503),(54,s*155,1506),(140,143*s,1456),(192,132*s,1376),(204,121*s,1263),(216,114*s,1137),(210,114*s,1050),(170,105*s,1024),(104,94*s,1013)]
 band(path,44,Y,trunk,3,4)
 for j in (5,7,9):buckle(path[j],Y,Z,trunk,47,40,3.5)
 handpatch(s,8)
def roundbelt(path,d,b):
 band(path,49,d,b,3,None)
 for j,c in enumerate(path):
  q=c+X*15
  lathe(q,d,[(-28,11),(-24,12),(-22,9),(-20,11),(9,10),(14,7),(17,7)],6,b,10)
  lathe(q,d,[(15,7),(22,7),(34,2)],13 if j%4==1 else 2,b,10)
  lathe(q,d,[(-18,12),(-3,12)],3,b,10)
roundbelt([V((197+28*sin(u*pi),-176+354*u,1412-318*u)) for u in lin(0,1,18)],V((0,.599,.801)),trunk)
# Medals made from a washer, bottled drink caps and an old pull.
for j in range(3):
 q=V((212,42+42*j,1355-j*5))
 stripe([q+Z*43-X*14,q+Z*8,q],24,14 if j==1 else 8,S,Y,5)
 ring(q-Z*12,X,14,4,6 if j!=1 else 13,S,16)
 if j!=1:lathe(q-Z*12,X,[(-2,13),(1,13)],0,S,17)
tube([(194,35,1398),(194,145,1385)],3,6,S,6)
end('Sandbag waistcoat')
begin()
roundbelt([V((158+57*sin(pi*u),-184+366*u,1012-115*sin(pi*u))) for u in lin(0,1,16)],Z,P)
for s in signs:
 ring((151,182*s,1016),X,26,5,6,P,20)
 stripe([(69,s*164,1038),(147,184*s,1032),(153,s*181,1009)],23,3,P,Y,6)
end('Reserve belt',9)
headview=((-6,-5,1708),-39,2,548)
risk=((142,-37,1285),-30,11,398)
