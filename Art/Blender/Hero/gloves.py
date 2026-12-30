from mesh import *
import mesh,rig
def gloves(i):
 for s in signs:
  a=side(s);b='hand'+a;cy=350*s
  loft([(810,68,cy,31,13),(819,70,cy,44,19),(838,70,cy,47,23),(865,69,cy,43,24),(888,70,cy,37,24),(909,70,cy,35,27)],3,b,16,.71)
  loft([(818,70,cy+s*16,37,8),(841,70,cy+s*20,42,8),(871,70,cy+s*19,36,9),(883,70,cy+s*17,30,7)],10 if i!=1 else 8,b,14,.69)
  for j,n in enumerate(rig.digits):
   pfx=n+'_0';names=[pfx+str(k)+a for k in (1,2,3)]
   pts=[rig.bones[k][0] for k in names]+[rig.bones[names[-1]][1]]
   d=(pts[-1]-pts[0]).normalized();r=[10.7,11.2,10.6,9.8,14][j]
   def bind(q):
    l=(q-pts[0]).dot(d)
    if l<10:return blend(b,names[0],(l+7)/17)
    for k in (1,2):
     gap=l-(pts[k]-pts[0]).length
     if gap<=9:return blend(names[k-1],names[k],(gap+9)/18)
    return names[-1]
   path=[pts[0]-d*11,pts[0],pts[0].lerp(pts[1],.6),pts[1],pts[1].lerp(pts[2],.45),pts[2],pts[3]-d*6,pts[3],pts[3]+d*2]
   tube(path,[r*k for k in (1,1.07,1,.94,.98,.88,.88,.56,.2)],3 if i<2 else 8,bind,9)
   if j<4:
    tube([p+Y*s*r*.94 for p in path[1:-1]],.94,7,bind,4)
    if i>=2:
     for k in (0,1):
      p=pts[k].lerp(pts[k+1],.44)+s*Y*r
      box(p,(17,7,26-k*6),5 if i==3 else 6,names[k],2)
  if i==1:
   loft([(879,70,cy,39,34),(900,70,cy,59,56),(942,62,s*344,74,73),(968,58,s*339,80,78),(1021,42,s*329,86,85),(1032,40,s*327,87,87)],3,arm(s),16,.9)
   loft([(1014,44,s*330,88,86),(1022,42,s*329,90,88),(1034,40,s*327,89,89)],8,arm(s),16)
   tube([(106,cy,880),(134,cy,920),(139,s*337,973),(129,s*327,1032)],1.7,7,arm(s),5)
  else:
   loft([(880,70,cy,36,32),(890,70,cy,44,39),(908,70,cy,48,46),(923,68,cy,52,51)],10,arm(s),16)
   loft([(888,70,cy,45,40),(903,70,cy,48,45)],8,arm(s),16)
   stud((70,s*395,899),7,6,b,Y*s)
  for x in (49,70,91):tube([(x,s*374,821),(x,s*379,848),(x,s*375,876)],1.1,7,b,5)
  if i==2:
   box((70,s*382,852),(67,13,48),5,b,5)
   for x in range(46,98,7):tube([(x,s*390,836),(x,s*390,869)],3,6,b,7)
   tube([(101,s*389,844),(112,s*384,868),(92,s*395,896)],2.6,9,b,6)
  if i==3:
   for j in range(3):
    box((70,s*(382+j*2),833+j*22),(78-4*j,10,25),5,b,4)
    for u in (-1,1):stud((70+u*28,s*(388+j*2),833+j*22),3,6,b,s*Y,7)
def first_person(i,sleeve):
 # Capture the original project's pre-placement grip surfaces without calling its exporter.
 import sys
 sys.path.insert(0,str(HERE.parent))
 import hands
 class Done(Exception):pass
 def done(*args):raise Done()
 from types import SimpleNamespace
 tags={'Tar knit':10,'Split cowhide':3,'Oiled binding':8,'Wax thread':7,'Drill':0,'Folded edge':2}
 original=hands.k,hands.skin,hands.fabric,hands.pack
 hands.k=SimpleNamespace(reset=lambda:None,lib=lambda n,*a:6 if n=='brass' else 5)
 hands.fabric=lambda n,*args,**kw:tags[n]
 hands.pack=done
 A=V((-1,-.47,.46)).normalized();O=V((-64,-9,20));U=A.cross(-Y).normalized();D=A.cross(U).normalized()
 for s in signs:
  support=s>0;b='hand'+side(s)
  def orient(q):
   x,y,z=q
   return V((y,-x,-z)) if support else V((x+y*.16,-z,y))
  base=V((226,0,-36)) if support else V((-4,0,-66));wrist=base+orient(O)
  target=V((-462,225 if support else -190,-255))
  def project(q):
   off=q-O;t=off.dot(A);p=base+orient(q)
   if not support:
    f=sat((q.y-20)/7)*sat((q.x+17)/34);p+=V((11,3,-3))*f
   if t>0:
    f=t/205;bend=sat(t/64);bend=bend*bend*(3-2*bend)
    center=wrist+orient(A)*t+(target-wrist-orient(A)*205)*max(0,(t-48)/157)
    d=(target-wrist-orient(A)*48).normalized();R=orient(A).normalized().rotation_difference(d)
    dr=orient(U*off.dot(U)+D*off.dot(D));dr=dr.lerp(R@dr,bend)
    if 12<t<34:dr*=1+.017*sin(t*1.9)
    p=center+dr*(1-.64*max(0,(f-.86)/.14))
   return p
  mesh.trans=project
  def capture(rows,m,cap=True,loop=True):
   t=sum((q-O).dot(A) for q in rows[0])/len(rows[0])
   iscloth=m in (0,2) or t>48
   if iscloth!=sleeve:return
   if sleeve and m==0 and len(rows)>15:
    tags=[0]*(len(rows)-1)
    for j in ([10,12] if i==0 else [13,14] if i==3 else [12]):
     tags[j]=1 if i!=2 else 2
    m=tags
   skin(rows,m,b,cap,loop)
  hands.skin=capture
  try:hands.glove('Hand_Turret_R')
  except Done:pass
  if not sleeve and i==1:
   skin([[O+A*t+(U*cos(j*tau/28)+D*sin(j*tau/28))*r for j in range(28)] for t,r in [(-10,42),(19,51),(40,65),(53,67),(92,72),(96,74)]],3,b)
   tube([O+A*t+U*r for t,r in [(-9,39),(20,47),(52,58),(95,69)]],1.7,7,b)
  if not sleeve and i>=2:
   for j in range(3):
    box((-43+17*j,0,52+j*.6),(19,68,9),5,b,3)
    if i==2:
     for k in range(3):tube([(-49+17*j+5*k,-25,57),(-49+17*j+5*k,25,57)],2,6,b,7)
    else:
     for a in signs:stud((-43+17*j,a*25,57),3,6,b,Z,7)
  mesh.trans=lambda q:q
 hands.k,hands.skin,hands.fabric,hands.pack=original
