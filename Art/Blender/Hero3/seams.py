from fabricate import *
def smooth(row,closed=True):
 out=[]
 for i,p in enumerate(row):
  out.append(p)
  if not closed and i==len(row)-1:break
  q=row[(i+1)%len(row)];a=row[i-1] if i or closed else p;d=row[(i+2)%len(row)] if closed or i+2<len(row) else q
  out.append((p+q)*.5625-(a+d)*.0625)
 return out
def dense(rows):
 return [list(r) for r in zip(*[smooth(col,False) for col in zip(*[smooth(row) for row in rows])])]
def perimeter(s):
 knots=[(0,-4),(-4,-4),(-4,0),(-4,4),(0,4),(4,4),(4,0),(4,-4),(0,-4)]
 points=[]
 for a,b in zip(knots,knots[1:]):
  for i in range(8):
   z,x=[int(round(2*p+(q-p)*i/4)) for p,q in zip(a,b)]
   points.append((48+s*z,48+s*(24-x)))
 return points
def sew_yoke(q):
 # One closed shell. The sleeve's terminal loop and the armscye share indices.
 rows=dense(q[0]);index={}
 def yoke(p):
  s=1 if p.y>0 else -1
  if p.z>1240 and abs(p.y)>107:
   return blend('spine_03','clavicle'+side(s),(abs(p.y)-107)/92)
  return trunk(p)
 def vid(j,i):
  i=i%96
  if (j,i) not in index:index[j,i]=vertex(rows[j][i],yoke)
  return index[j,i]
 def quad(a,b,c,d,tag,j,i,m,n):
  face([a,b,c,d],tag,[(i/n,j/m),((i+1)/n,j/m),((i+1)/n,(j+1)/m),(i/n,(j+1)/m)])
 for j in range(64):
  for i in range(96):
   if 40<=j<56 and (16<=i<32 or 64<=i<80):continue
   quad(vid(j,i),vid(j,i+1),vid(j+1,i+1),vid(j+1,i),0,j,i,64,96)
 for j in (0,64):face([vid(j,i) for i in range(96)],0,[(.5+.47*cos(a),.5+.47*sin(a)) for a in sampleloop(96)])
 for s in signs:
  key=9+int(s>0);sr=[smooth(r) for r in q[key]];ix=[]
  rim=perimeter(s);sr[-1]=[rows[j][i] for j,i in rim]
  for j,row in enumerate(sr[:-1]):
   if 4<=j<=18:
    for i,p in enumerate(row):
     a=tau*i/64-pi
     p+=V((cos(a),sin(a),0))*(4.5*gauss(p.z-1140,83)*sin(.128*p.z+1.36*sin(2*a)+s*.4))
   if j>=20:
    t=(j-19)/10
    for i,p in enumerate(row):
     outer=(.5-.5*s*sin(i*tau/64))
     p.y+=s*(17*outer+1.2)*sin(pi*t);p.z+=14.2*outer*sin(pi*t)
  for j,row in enumerate(sr[:-1]):
   def w(p):
    if j<19:return arm(s)(p)
    return blend('upperarm'+side(s),'clavicle'+side(s),(j-20)/10)
   ix.append([vertex(p,w) for p in row])
  ix.append([vid(j,i) for j,i in rim])
  for j in range(len(sr)-1):
   for i in range(64):quad(ix[j][i],ix[j][(i+1)%64],ix[j+1][(i+1)%64],ix[j+1][i],key,j,i,len(sr)-1,64)
  face(ix[0],key,[(.5+.47*cos(a),.5+.47*sin(a)) for a in sampleloop(64)])
  # Seam cord rolled down over the yoke, sewn on the sleeve side.
  def normal(i):
   v=(sr[-1][i]-sr[-2][i]);u=(sr[-1][(i+1)%64]-sr[-1][i-1])
   return u.cross(v).normalized()
  rr=[p+normal(i)*1.25 for i,p in enumerate(sr[-1])]
  wire(rr,1.77,2,yoke,6)
  line=[p.lerp(sr[-2][i],.24)+normal(i)*1.09 for i,p in enumerate(rr)]
  sewing(line+[line[0]],.67,7,yoke,7.4)
