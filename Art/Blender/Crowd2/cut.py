# Executed inside patterns.py to use the same shared primitive library and rig.
import carve
def chart(t,u,v):
 if t==5:return ((1.08+1.84*u)/4,1-(2.92-1.84*v)/4)
 if t in (6,9,10,11):
  j=(6,9,10,11).index(t)
  return ((3+.5*(j%2)+.02+.46*u)/4,1-(2+.5*(j//2)+.48-.46*v)/4)
 return ((t%4+.04+.92*u)/4,1-(t//4+.96-.92*v)/4)
mesh.uv=chart
def cut(part,s=1):
 a,v=carve.grid(k,part,lod)
 uv0,uv1=np.meshgrid(a,v)
 data=carve.skull(k,uv0,uv1) if part==5 else carve.cloth(k,part,uv0,uv1,s)
 if part==5:t=5;b=B
 if part==0:t=[1 if q<.164 else 0 for q in v];b=trunk
 if part==1:t=1;b=leg(s)
 if part==15:
  t=[4 if q<.48 and k in ('Docker','Shop','Baker','Clerk') else 15 for q in v];b=mesh.arm(s)
  
 rows=[[V(p) for p in row[:-1]] for row in data]
 if part==0:
  for row in rows:
   for p in row:
    if p.z<980:p.z+=17*gauss(p.z-870,59)
 if part==0:
  old=len(mesh.coords)
  skin(rows,t,b,vv=v.tolist())
  for j in range(old,len(mesh.coords)):
   u0,v0=mesh.coords[j]
   if .25<u0<.5 and .75<v0<.845:mesh.coords[j]=(u0,v0+.148)
 else:skin(rows,t,b,vv=v.tolist())
 return rows
def head():
 if k=='Hazmat':
  loft([(1510,8,0,67,63),(1617,1,0,89,79),(1725,-6,0,84,74)],8,B,10);return
 cut(5)
 if lod==2:return
 for s in signs:
  w=carve.types[k][0]
  # Solid auricle, asymmetric lobule and shallow recessed bowl.
  rr=[]
  for j in range([7,4][lod]):
   v=j/[6,3][lod]
   row=[]
   for a in loops([12,8][lod]):
    x=13+15*cos(a)*(1-.84*v)-6*sin(a)+12*v
    z=1609+31*sin(a)*(1-.86*v)
    y=(67*w+10*sin(v*pi)+8*v+5*cos(a)-2*sin(2*a)+7*g2(v-.33,.18))
    row.append(V((x,y*s,z)))
   rr.append(row)
  skin(rr,4,B)
  if not lod:
   wire([V((16+12*cos(a)-6*sin(a),s*(w*75+7+5*cos(a)),1610+25*sin(a))) for a in loops(15)],3.7,4,B,5)
   dome((19,s*(w*75+6),1608),(7,4,13),8,B,9,4)
   cord([(6,s*84*w,1620),(15,s*86*w,1611),(17,s*86*w,1597)],[2.4,3.3,1.4],4,B,5)
 if k in ('Gown','Shop','Postman','Rail','Ground','Soldier','Guard') and lod<2:
  loft([(z,-15,0,x,y*carve.types[k][0]) for z,x,y in [(1649,92,80),(1677,105,82),(1706,102,84),(1730,97,80),(1754,74,62),(1770,40,39),(1776,15,11)]],3,B,[26,15][lod],1,lambda p,j,a:p+Z*((59*cos(a)+8*sin(4*a+j)*gauss(j,1.5)+3*sin(a*11))*sat((3-j)/3)))
def g2(a,b):return gauss(a,b)
def hands(s):
 a=side(s);b='hand'+a;glove=k in ('Rail','Ground','Hazmat','Soldier');t=8 if glove else 4
 loft([(z,x,y*s,r,h) for z,x,y,r,h in [(807,69,350,35,11),(821,70,350,42,14),(840,70,350,40,16),(862,74,350,36,17),(890,71,350,30,19),(920,62,344,29,21)]],t,b,[12,9,6][lod],.72)
 if lod==2:
  tube([(70,350*s,824),(73,343*s,768),(78,325*s,739)],[36,33,24],t,b,5,.43);return
 for j,d in enumerate(hm.digits):
  p,q,r=[hm.bones[d+'_0'+str(l)+a][0] for l in (1,2,3)]
  end=hm.bones[d+'_03'+a][1]
  def bind(pt):
   ds=[(pt-v).length for v in (p,q,r)]
   return d+'_0'+str(ds.index(min(ds))+1)+a
  size=[.96,1,.94,.82,1.15][j]*(1.09 if glove else 1)
  path=[p+Z*12,p,q.lerp(p,.18),q,q.lerp(r,.25),r,r.lerp(end,.73),end] if not lod else [p+Z*9,q,r,end]
  rad=[10.8,10.7,8.3,9.2,8.1,8.2,7.1,4.2] if not lod else [10.7,9,8,4.6]
  tube(path,[v*size for v in rad],t,bind,6 if not lod else 5,.94)
  if not lod and not glove:
   n=V((0,s,.14)) if j<4 else V((.48,s*.76,-.32))
   c=r.lerp(end,.57)+n*6.9*size
   dome(c,(5.2*size,1.41,5.9),10,d+'_03'+a,6,3)
   cord([p+V((0,10*s,0)),p+V((0,14*s,14)),V((p.x*.52+34,366*s,867)),V((73,367*s,890))],[4.3,4.7,2.7,1.2],4,b,4)
def pants(s):
 b=leg(s);boots(s);rr=cut(1,s)
 if lod==2:return
 if k=='Rail':
  # Follow the hem rather than building a rigid ring around it.
  wrap=[]
  for z in [219,226,254,261]:
   samples=[]
   for j in range(len(rr[0])):
    h=(z-103)*(len(rr)-1)/915; i=int(h)
    p=rr[i][j].lerp(rr[i+1][j],h-i)
    samples.append(p+V((p.x,p.y-111*s,0)).normalized()*4.8)
   wrap.append(samples)
  skin(wrap,[2,9,2],b)
 elif k in ('Ground','Hazmat'):
  loft([(z,1,111*s,w+8,w+3) for z,w in [(228,86),(237,86),(263,87),(272,86)]],[2,9,2],b,18 if not lod else 11)
 if not lod:
  edge=[row[round(len(row)*(.5+.25*s))] for row in rr[:-3]]
  cord(edge,3.1,1,b,4)
  if s==-1 and k not in ('Gown','Hazmat','Clerk','Shop','Soldier'):
   q=V((4,-193,709));box(q,(128,22,142),1,b,7);box(q+V((0,-11,46)),(132,11,43),6,b,4)
  if s==1 and k in ('Docker','Rail','Guard','Ground','Postman'):
   g=[]
   for j in (10,11,12,13,14):
    g.append([p+X*4.1 for p in rr[j][7:12]])
   sheet(g,-X*6,6 if k=='Docker' else 15 if k=='Rail' else 0,b)
   for line1 in [g[0],g[-1],[r[0] for r in g],[r[-1] for r in g]]:cord(line1,2.3,1,b,4)
def sleeve(s):
 hands(s);rows=cut(15,s);b=mesh.arm(s)
 short=k in ('Docker','Shop','Baker','Clerk')
 if lod==2:return
 z,x,y,r=(1163,4,295,64) if short else (919,65,346,47)
 t=8 if k=='Docker' else 15
 def warp(p,j,a):return p+Z*(4*sin(a*2+s)+5*cos(a+.31*j)+1.7*sin(5*a+s))
 loft([(z+j,x-j*.18,(y-j*.2)*s,(r+h),(r+h)*.954) for j,h in [(-21,-5),(-19,0),(-13,3),(-2,2),(4,-1),(7,3),(17,4),(23,-1)]],t,b,22 if not lod else 12,.96,warp)
 if k in ('Rail','Ground','Guard','Postman','Hazmat'):
  loft([(z,0,s*(267-(z-1252)*.34),75+5*s,73+4*s) for z in [1242,1252,1279,1291]],[2,9 if k!='Guard' else 0,2],b,19 if not lod else 12)
 if not lod:
  cord([r[round(len(r)*(.5+.25*s))] for r in rows[-11:]],2.35,15,b,4)
def collar(shoulders):
 if lod==2:return
 if k=='Hazmat':return
 if k not in ('Docker','Gown','Baker'):
  # Stand under the folded leaves, tied into the neck at the top seam.
  loft([(z,-3,0,r,r*.94) for z,r in [(1420,100),(1452,94),(1488,87),(1512,81),(1516,77),(1512,61),(1494,57)]],8 if k in ('Rail','Soldier','Ground') else 15,trunk,26 if not lod else 16,.96,lambda p,j,a:p-Z*(34*gauss(a,.66)+4*cos(3*a)))
 if k=='Docker':
  rr=[]
  for v,rad,height in [(0,104,1442),(.2,100,1465),(.42,91,1485),(.62,84,1500),(.75,76,1505),(.9,67,1504),(1,55,1495)]:
   row=[]
   for a in loops(36 if not lod else 20):
    z=height-(10+7*(1-v))*g2(a,.79)-5*sin(a)
    row.append(V(((rad+6)*cos(a),rad*sin(a),z)))
   rr.append(row)
  skin(rr,8,trunk)
  return
 if k in ('Baker','Gown'):
  t=8 if k=='Docker' else 2
  loft([(z,0,0,r,r*.959) for z,r in [(1414,93),(1438,101),(1455,98),(1473,89),(1491,80),(1497,73),(1492,67),(1485,59),(1464,56)]],t,trunk,32 if not lod else 17,.94,lambda p,j,a:p-Z*(17*gauss(a,.74)-7*sin(a)+3*cos(a*3))+Z*(2*cos(a*17)))
  return
 t=15 if k=='Rail' else 0
 for s in signs:
  q=[(-81,0,1513),(-68,51,1509),(-26,79,1503),(38,78,1496),(78,47,1475),(89,15,1457)]
  h=[(-108,0,1467),(-97,79,1464),(-30,125,1458),(59,140,1436),(119,88,1389),(111,22,1445)]
  if k=='Soldier':q=[(x,y,z+21) for x,y,z in q]
  rows=[]
  for v in (0,.15,.66,1):
   rows.append([V((x,y*s,z)).lerp(V((a,b*s,c)),v)+X*(9*sin(pi*v)) for (x,y,z),(a,b,c) in zip(q,h)])
  sheet(rows,-Z*7,t,trunk)
  if not lod:cord(rows[-1],2.8,t,trunk,5)
def base():
 for s in signs:pants(s);sleeve(s)
 shoulders=cut(0)
 loft([(z,x,0,r,w) for z,x,r,w in [(1403,0,75,71),(1460,0,74,68),(1491,-6,63,58),(1518,-4,59,56),(1556,2,55,55),(1600,5,47,49)]],4,trunk,[20,13,7][lod])
 collar(shoulders)
 if lod<2 and k not in ('Gown','Hazmat','Baker'):
  loft([(z,0,0,140*bulk+d,187+62*(bulk-1)+d) for z,d in [(976,-3),(981,1),(1016,1),(1021,-3)]],6,P,24 if not lod else 14,.87)
  if not lod:
   frame((141*bulk+3,0,998),Y,Z,61,42,4,7,P,5,3)
   tube([(141*bulk+5,-31,997),(141*bulk+9,31,997)],3,7,P,5)
 head()
