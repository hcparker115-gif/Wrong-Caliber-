from mesh import *
import mesh,gear,gloves,hero1_cut as cut,hero1_drape as drape
import numpy as np
def close_surface(y,z,front=True):
 # Intersect a sagittal slice with the actual relaxed panel, then follow its interpolated seam.
 rows=drape.panels['torso'];curve=[]
 for r in rows:
  pts=r[10:31] if front else np.concatenate((r[30:],r[:11]),axis=0)[::-1]
  order=np.argsort(pts[:,1]);pts=pts[order]
  curve.append((np.interp(y,pts[:,1],pts[:,2]),np.interp(y,pts[:,1],pts[:,0])))
 curve.sort()
 return float(np.interp(z,[p[0] for p in curve],[p[1] for p in curve]))
def turned(grid,t,b,d=2):
 # Narrow return around the cloth perimeter, with a visible stitched lip.
 skin(grid,t,b,False,False)
 line=grid[0]+[r[-1] for r in grid[1:]]+grid[-1][-2::-1]+[r[0] for r in grid[-2::-1]]
 skin([line,[V(p)-d*X for p in line]],t,b,False,False)
 return line
def patch_pocket(s):
 b=trunk
 def p(u,v):
  y=s*(75+u*48+5*sin(v*pi));z=1215+137*v-u*(10+13*v)-4*sin(pi*v)-s*6
  x=close_surface(y,z)+3+12*(1-u*u)*sin(pi*v)+6*v+3*sin(4*u+v)*v
  return V((x,y,z))
 grid=[[p(k/4-1,j/7) for k in range(9)] for j in range(8)]
 line=turned(grid,2,b,4)
 tube(line,1.65,8,b,4)
 for col in (0,8):
  tube([r[col].lerp(r[4],.07)+X*1.2 for r in grid],.72,7,b,4)
 flap=[]
 for j in range(4):
  row=[]
  for k in range(9):
   a=k/4-1;q=p(a,.816+.078*j);q.x+=6+2*sin(j);q.z-=5*(1-a*a)
   row.append(q)
  flap.append(row)
 line=turned(flap,2,b,4);tube(line,1.5,8,b,4)
 tube([q+X*1.7+Z*3.2 for q in flap[0]],.88,7,b,4)
 for k in (1,7):stud(flap[1][k]+X*3,5.5,6,b,X,10)
def brace(s):
 b=trunk
 grid=[]
 for back in (False,True):
  seg=[]
  for z in (1005,1040,1090,1130,1170,1210,1260,1310,1360,1400,1427,1445,1455):
   cy=(143-31*sat((z-1060)/388)) if back else (155-31*sat((z-1060)/374))
   if back:cy=34+78*sat((z-1050)/410)
   row=[]
   for j in range(5):
    y=s*(cy+9*(j-2));d=(-1 if back else 1)
    x=close_surface(y,z,not back)+d*(6+2*sin(pi*j/4)+3*gauss(z-1320,84))
    row.append(V((x,y,z)))
   seg.append(row)
  if not back:grid=seg
  else:
   for j in range(1,8):
    t=j/8
    row=[]
    for a,c in zip(grid[12],seg[-1]):
     q=a.lerp(c,t);q.z+=sin(pi*t)*(24+(127-abs(q.y))*.29);row.append(q)
    grid.append(row)
   grid+=seg[::-1]
 skin(grid,8,b,False,False)
 for j in (0,4):tube([r[j] for r in grid],2.3,3,b,5)
 for j in (2,8):
  q=grid[j][2];across=(grid[j][-1]-grid[j][0]).normalized()*s
  normal=across.cross(Z).normalized()
  def pt(u,v):return q+normal*5+across*u+Z*v
  tube([pt(u,v) for u,v in [(-20,15),(20,15),(20,-15),(-20,-15),(-20,15)]],3.2,6,b,6)
  tube([pt(0,-15),pt(0,5)],2.3,6,b,5)
 for j in (4,5,6):stud(grid[j][2]+X*2,3.4,6,b,X,7)
def tools():
 b='pelvis'
 for s in signs:
  brace(s)
  # Welt at the opening of the trouser pocket.
  rim=[(23,171,971),(52,161,940),(83,143,906),(91,117,872)]
  tube([(x,s*y,z) for x,y,z in rim],5.8,8,b,6)
  tube([(x+2,s*(y+2),z-5) for x,y,z in rim],1.6,3,b,5)
 loft([(1013,1,0,127,172),(1018,1,0,130,175),(1053,1,0,128,174),(1056,0,0,126,173)],8,b,36,.81)
 gear.buckle((134,13,1036),43,31,b)
 # Side leather pouch, bevelled bottom, flap curved over the contents, pressed brass corners.
 for s in (-1,):
  c=V((32,s*202,819));r=Matrix.Rotation(-1.08,3,'Z')@Matrix.Rotation(.135,3,'Y')@Matrix.Rotation(-.084,3,'X')
  def local(q):return c+r@V(q)
  box(c,(71,141,171),3,b,12,r)
  box(local((34,0,53)),(15,151,62),8,b,6,r)
  for k in (-1,1):
   tube([local((39,62*k,z)) for z in (-73,-22,19,62)],2.1,8,b,5)
   stud(local((44,47*k,44)),8,6,b,r@X)
   anchor=V((24+45*k,-173 if k<0 else -158,1034))
   stripe([local((-21,48*k,20)),local((-18,48*k,87)),local((-16,48*k,120)).lerp(anchor,.32),anchor-Y*4,anchor+Y*11+Z*10],25,8,b,r@Y,6)
   stud(anchor-Y*7,5.5,6,b,-Y,8)
  tube([local((36,y,-73)) for y in (-62,-30,32,62)],1.45,7,b,5)
  tube([local((45,y,30)) for y in (-66,-33,30,66)],1.45,3,b,5)
 # Belt hook and rag.
 tube([(101,-111,1040),(128,-120,1026),(136,-124,990),(131,-123,980),(117,-118,982),(110,-114,1006),(111,-112,1028)],4.2,6,b,7)
 tube([(131,-120,988),(138,-121,920),(132,-129,891)],7,8,b,6)
 rag=[]
 for j in range(13):
  t=j/12;row=[]
  for k in range(13):
   u=k/6-1;dy=12+37*sqrt(t)
   x=131+12*t+8*sin(3*t)+6*t*u+9*sin(10*u+3*t)+4*cos(17*u-7*t)
   row.append(V((x,-130+u*dy-22*t,907-210*t+t**3*(13*sin(6*u+1)+28*abs(u)+5*cos(k*9)))))
  rag.append(row)
 turned(rag,11,b,1.4)
 tube(rag[-1],1.32,7,b,4)
 for k in range(12):
  q=rag[-1][k];tube([q,q+V((1,1,-3-k%5))],.67,7,b,3)
def mug():
 b='pelvis'
 c=V((22,-291,659));r=Matrix.Rotation(.26,3,'Y')@Matrix.Rotation(.11,3,'X')
 mesh.trans=lambda q:c+r@q
 loft([(-55,0,0,46,46),(-52,0,0,50,50),(-48,0,0,48,48),(45,0,0,48,48),(49,0,0,51,51),(53,0,0,50,50),(53,0,0,45,45),(-47,0,0,45,45)],[5,5,5,5,5,5,4],b,22)
 tube([(-43,0,-28),(-73,0,-28),(-81,0,-21),(-81,0,28),(-73,0,36),(-43,0,36)],5,5,b,7)
 mesh.trans=lambda q:q
 p=c+r@V((-68,0,36))
 tube([p+Y*9,p-Z*5,p-Y*8,p+Z*21,(-16,-255,735),(1,-224,770)],5,8,b,7)
def boots():
 # Low field boot. Welt and multi-part commando sole sit under the hanging trouser leg.
 for s in signs:
  y=s*113;b='foot'+side(s)
  def foot(q):return blend(b,'ball'+side(s),(q.x-96)/52)
  sole=loft([(8,48,y,139,62),(15,48,y,142,66),(31,48,y,143,67),(36,48,y,144,68),(41,48,y,141,66),(46,48,y,137,64)],[4,4,8,3,8],foot,22,.61)
  for j in range(7):
   for u in signs:box((-71+38.5*j,y+u*28,6),(20,57,12),4,foot,1.5,Matrix.Rotation(u*.2,3,'Z'))
  shoe=loft([(40,47,y,137,64),(50,48,y,137,64),(69,44,y,135,64),(80,38,y,128,62),(87,25,y,112,60),(97,16,y,100,58),(109,8,y,91,57),(123,3,y,81,55),(146,0,y,72,52),(171,0,y,67,51)],3,leg(s),22,.73)
  for j in (2,4):tube(sole[j]+[sole[j][0]],1.6,8 if j==2 else 3,foot,5)
  for j in range(4):
   z=92+j*13;x=127-j*14
   for u in signs:
    tube([(x,y+u*33,z),(x-1,y+u*34,z+3)],5,6,leg(s),8)
    tube([(x,y+u*33,z+4),(x+3,y,z+10),(x-12,y-u*33,z+17)],2.6,8,leg(s),5)
  for u in signs:
   tube([(130,y+u*59,50),(123,y+u*58,67),(107,y+u*52,80),(99,y+u*38,91)],2.3,8,foot,5)
  for q in (99,105):tube([(q+3*sin(a),y+51*a,99-16*a*a) for a in [-1+j*.2 for j in range(11)]],1.48,8,foot,4)
def hand():
 import hero1_glove
 hero1_glove.pair()
def fp_sleeve():
 # Retain the original right and support grip projections, including the camera-side bend.
 axis=V((-1,-.47,.46)).normalized();origin=V((-64,-9,20));u=axis.cross(-Y).normalized();v=axis.cross(u).normalized()
 for s in signs:
  b='hand'+side(s)
  def orient(q):
   x,y,z=q
   return V((y,-x,-z)) if s>0 else V((x+y*.16,-z,y))
  wrist=(V((226,0,-36)) if s>0 else V((-4,0,-66)))+orient(origin)
  target=V((-462,225 if s>0 else -190,-255))
  direction=(target-wrist-orient(axis)*48).normalized()
  rotation=orient(axis).normalized().rotation_difference(direction)
  def point(t,a,r):
   center=wrist+orient(axis)*t+(target-wrist-orient(axis)*205)*max(0,(t-48)/157)
   w=sat(t/64);d=orient(u*cos(a)+v*sin(a));return center+d.lerp(rotation@d,w*w*(3-2*w))*r
  skin([[point(t,a,r+1.4*sin(a*3+t*.052)+1.2*cos(5*a-t*.031)) for a in [k*tau/32 for k in range(32)]] for t,r in [(31,34),(42,34),(52,35),(64,38),(76,41),(82,43),(99,46),(116,48)]],14,b)
  rows=[]
  for t,r in [(83,46),(84,57),(85,60),(88,63),(91,61),(94,63),(97,62),(99,59),(101,55),(105,56),(109,61),(113,64),(117,59),(122,55),(129,63),(135,65),(141,61),(146,60),(155,65),(158,66),(169,68),(173,66),(186,66),(205,48)]:
   row=[]
   for k in range(32):
    a=k*tau/32;f=2.4*sin(a*4+.087*t+s)+1.9*cos(7*a-.09*t)+3.3*sin(3*a+.22*t)*gauss(t-125,27)
    row.append(point(t+2.4*sin(a*2+s+t*.03)+1.4*cos(3*a+t*.06),a,r+f))
   rows.append(row)
  skin(rows,[8 if j<8 else 1 if j in (17,19) else 0 for j in range(len(rows)-1)],b)
  for j in (2,5,7):tube(rows[j]+[rows[j][0]],1.25,3,b,5)
  tube([row[8 if s>0 else 24] for row in rows[9:]],1.7,2,b,5)
