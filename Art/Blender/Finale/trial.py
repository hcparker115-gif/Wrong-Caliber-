"""Check motion against the generated render geometry, with intended bearing and emitter contacts excluded."""
from shop import *
from mathutils.bvhtree import BVHTree
def trial(name,fn):
 init(name,0);fn()
 def tree(key,p=zero,r=I,include=lambda q:True):
  pt=t.parts[key];vs=[r@v+V(p) for v in pt.vertices]
  fs=[f for f in pt.faces if all(include(vs[i]) for i in f)]
  return BVHTree.FromPolygons(vs,fs)
 def log(*items):print('TEST',name,*items,flush=True)
 if name=='FN_DeadWeight':
  bed=tree('Davit')
  p=V((179,0,451));lowest=1000;hits=0
  for angle in range(-6,7):
   for pay in range(0,43,3):
    m=rot('Y',-angle);v=p-m@Z*(54+pay)
    hits+=len(bed.overlap(tree('Bob',v,m)))
    lowest=min(lowest,(v-m@Z*254).z)
  log('195 bob poses',hits,'contact triangle pairs. lowest point',lowest)
  q=tree('Davit',include=lambda v:abs(v.y)<77 and v.z<139)
  log('drum under heel',len(q.overlap(tree('Drum',(-350,0,84)))))
 if name=='FN_TideClock':
  p=V((0,0,310));bed=tree('Bed')
  ring=tree('Outer',include=lambda v:hypot(v.x,v.z)>209)
  a=sum(len(ring.overlap(tree('Inner',r=rot('Z',yaw)))) for yaw in range(48))
  b=sum(len(bed.overlap(tree('Outer',p,rot('X',r),lambda v:abs(v.x)<236))) for r in range(-18,19))
  log('yaw 48 / roll 37 excluding trunnions and hinge pins',a,b)
  if b:
   for angle in [0,9,18]:
    vs=[rot('X',angle)@q+p for q in t.parts['Outer'].vertices]
    fs=[f for f in t.parts['Outer'].faces if all(abs(vs[i].x)<236 for i in f)]
    pairs=bed.overlap(BVHTree.FromPolygons(vs,fs))
    if pairs:log('contacts',angle,[[list(map(round,vs[i])) for i in fs[j]] for _,j in pairs[:3]])
 if name=='FN_LongDraw':
  bed=tree('Bed');hits=0
  for s in range(51,68):
   for j in range(-3,4):hits+=len(bed.overlap(tree('Leaf',(s*j,0,155))))
  log('119 leaf poses',hits,'triangle pairs')
 if name=='FS_Wheel':
  bed=tree('Piers');hits=0
  for deg in range(360):hits+=len(bed.overlap(tree('Pocket',(0,0,6200),rot('X',deg))))
  log('360 pocket vs pier trials',hits,'triangle pairs')
  log('outer radius',max(hypot(v.y,v.z) for v in t.parts['Pocket'].vertices))
 if name=='FS_Hall':
  p=t.parts['Bay'];p.vertices=[V((v.x,v.y*.88,v.z)) for v in p.vertices]
  bed=tree('Bay');hits=sum(len(bed.overlap(tree('Weight',(0,0,z)))) for z in range(3100,3291,5))
  log('39 press heights',hits,'triangle pairs')
 if name=='FS_Plumb':
  q=t.parts['Tether'];lo=99999;hi=0;minz=99999
  for j in range(360):
   u=V((-4470,0,5020))+rot('Z',j)@X*180
   m=rot('Z',degrees(atan2(u.y,u.x)))@rot('Y',-degrees(asin(u.z/u.length)))
   lo=min(u.length,lo);hi=max(u.length,hi)
   for v in q.vertices:
    a=V((7170,0,1660))+m@V((v.x*u.length/6000,v.y,v.z))
    if 4490<hypot(a.x,a.y)<5520:minz=min(minz,a.z)
   assert (u-m@X*u.length).length<.01
  log('360 sweep, tether length extrema',lo,hi,'min bore crossing Z',minz)

