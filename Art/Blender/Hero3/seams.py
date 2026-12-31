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
     p.y+=s*(8*outer+1.2)*sin(pi*t);p.z+=5.1*outer*sin(pi*t)
  for _ in range(2):
   sr=sr[:4]+[[pt.lerp((a+b)*.5,.38) for pt,a,b in zip(sr[j],sr[j-1],sr[j+1])] for j in range(4,16)]+sr[16:]
  # Even the set-in transition over neighbouring rings, preserve a taut outer seam.
  for _ in range(2):
   sr=sr[:18]+[[pt.lerp((a+b)*.5,.52) for pt,a,b in zip(sr[j],sr[j-1],sr[j+1])] for j in range(18,29)]+sr[29:]
  # Paired compression crests run on the bias from the elbow to the turned cuff.
  for j in range(4,16):
   for i,p in enumerate(sr[j]):
    a=tau*i/64-pi
    d=j+.88*sin(2*a+.35*s)+.61*cos(a-.86*s)
    lift=8.1*gauss(d-7.1,.91)-4*gauss(d-8.43,.88)+7.6*gauss(d-10.25,1.01)-3.5*gauss(d-11.42,.93)+4.2*gauss(d-13.12,1.06)
    p+=V((cos(a),sin(a),-.17))*lift*(.64+.27*cos(2*a+.42*s))
  if s<0:
   for j in range(3,17):
    for i,p in enumerate(sr[j]):
     a=tau*i/64-pi
     x=j+.48*sin(2*a)+.53*cos(a)
     roll=sum(gauss(x-k,.96) for k in (5.4,8.65,11.85,14.93))
     # Bias the fabric forward over the inside bend, leaving the elbow tip free.
     inner=.5+.5*cos(a+.38)
     p+=V((cos(a),sin(a),0))*gauss(j-10.3,5.6)*sat((j-4)/2.1)*(2+6.2*inner+14*(roll-.38))
   for j in range(1,7):
    for i,p in enumerate(sr[j]):
     a=tau*i/64-pi
     p-=V((cos(a),sin(a),0))*gauss(j-3,2.45)*10
   # Round off the three principal ridges without erasing the biased crests.
   sr=sr[:5]+[[pt.lerp((a+b)*.5,.31) for pt,a,b in zip(sr[j],sr[j-1],sr[j+1])] for j in range(5,16)]+sr[16:]
  levels=list(range(len(sr)))
  if s<0:
   spline=[list(r) for r in zip(*[smooth(col,False) for col in zip(*sr)])]
   levels=[q/2 for q in range(2*len(sr)-1) if not q%2 or 14<q<28]
   samples=[spline[round(q*2)] for q in levels]
  else:samples=sr
  for j,row in zip(levels[:-1],samples[:-1]):
   def w(p):
    if j<19:return arm(s)(p)
    return blend('upperarm'+side(s),'clavicle'+side(s),(j-18)/11)
   ix.append([vertex(p,w) for p in row])
  ix.append([vid(j,i) for j,i in rim])
  for j,level in enumerate(levels[:-1]):
   band=16<=level<19
   for i in range(64):
    ids=[ix[j][i],ix[j][(i+1)%64],ix[j+1][(i+1)%64],ix[j+1][i]]
    if band:
     # The heat-bonded safety tape shares the deformed sleeve vertices.
     # Reuse a full tile vertically at each colour, with a little torn edging.
     face(ids,11 if level==17 else 1,[(i/64,.04),((i+1)/64,.04),((i+1)/64,.96),(i/64,.96)])
    else:
     a=level/(len(sr)-1);b=levels[j+1]/(len(sr)-1)
     face(ids,key,[(i/64,a),((i+1)/64,a),((i+1)/64,b),(i/64,b)])
  for j in [16,19]:
   wgt=arm(s) if j==16 else blend('upperarm'+side(s),'clavicle'+side(s),1/11)
   wire(sr[j],1.36,1,wgt,4)
  face(ix[0],key,[(.5+.47*cos(a),.5+.47*sin(a)) for a in sampleloop(64)])
  # Seam cord rolled down over the yoke, sewn on the sleeve side.
  def normal(i):
   v=(sr[-1][i]-sr[-2][i]);u=(sr[-1][(i+1)%64]-sr[-1][i-1])
   return u.cross(v).normalized()
  rr=[p+normal(i)*.65 for i,p in enumerate(sr[-1])]
  wire(rr,1.77,2,yoke,6)
  line=[p.lerp(sr[-2][i],.24)+normal(i)*1.09 for i,p in enumerate(rr)]
  # The continuous fell sits in the shoulder, without exposed running stitch tips.
