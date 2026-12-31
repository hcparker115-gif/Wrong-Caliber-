"""Single adjustable shoulder sling. Trace its edges over the actual pressed suit."""
from mesh import *
from mathutils.bvhtree import BVHTree
import mesh
surface=None
def measure():
 global surface
 surface=BVHTree.FromPolygons([v*1000 for v in mesh.vs],mesh.fs)
def build():
 b=trunk
 def cast(o,d):
  p=surface.ray_cast(o,d,520)[0]
  return p if p is not None else o+200*d
 def line(back):
  sign=-1 if back else 1
  grid=[]
  heights=[1030,1055,1073,1091,1110,1128,1145,1163,1182,1198,1215,1231,1249,1266,1284,1300,1315,1330,1347,1364,1381,1398,1413,1428,1442,1456]
  for z in heights:
   t=(z-1030)/426
   cy=(103-222*t) if back else (-43-77*t+4*sin(4*t))
   row=[]
   for k in range(5):
    y=cy+(k-2)*9
    p=cast(V((302*sign,y,z)),-X*sign)
    row.append(p)
   grid.append(row)
  # Bridge small local obstructions without pushing the whole sling away from the shirt.
  for i,row in enumerate(grid):
   for j,p in enumerate(row):
    near=[sign*grid[x][j].x-7.8*abs(x-i) for x in range(max(0,i-2),min(len(grid),i+3))]
    p.x=sign*max(near)
  for row in grid:
   for j,p in enumerate(row):p.x+=sign*(4.6+1.2*sin(j*pi/4))
  return grid
 front=line(False);back=line(True)
 rows=front[:]
 for j in range(1,10):
  row=[]
  for start,end in zip(front[-1],back[-1]):
   p=start.lerp(end,j/10)
   q=cast(V((p.x,p.y,1565)),-Z)
   p.z=max(p.z,q.z+2.9)
   row.append(p)
  rows.append(row)
 rows+=back[::-1]
 idx=len(mesh.coords)
 skin(rows,8,b,False,False)
 # Tile along the curved centreline to keep the leather grain at its physical scale.
 v=.04
 for lower,upper in zip(rows,rows[1:]):
  step=(upper[2]-lower[2]).length/150
  if v+step>.97:v=.04
  for k in range(4):
   u=.32+k*.06
   mesh.coords[idx:idx+4]=[uv(8,u,v),uv(8,u+.06,v),uv(8,u+.06,v+step),uv(8,u,v+step)]
   idx+=4
  v+=step
 for j in (0,-1):tube([row[j] for row in rows],2.15,3,b,4)
 # Buckles follow the local frame including the skew of the cross-strap.
 for j in (5,19):
  c=rows[j][2];l=(rows[j+1][2]-rows[j-1][2]).normalized()
  n=(rows[j][4]-rows[j][0]).cross(l).normalized();w=l.cross(n).normalized()
  def point(u,v):return c+w*u+l*v+n*5
  tube([point(u,v) for u,v in [(-20,15),(20,15),(20,-15),(-20,-15),(-20,15)]],3.4,6,b,7)
  tube([point(-19,-2),point(19,-2)],2.1,6,b,5)
 for j in (2,7,9,11):stud(front[j][2]+X*1.9,3.6,6,b,X,8)
