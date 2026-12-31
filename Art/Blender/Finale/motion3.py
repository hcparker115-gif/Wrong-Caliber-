from math import *
import numpy as np
def advance(rows,fit,u,gate=0):
 res=[dict(r) for r in rows]
 def ramp(lo,hi):return min(1,max(0,(u-lo)/(hi-lo)))
 for g,m in fit['motion'].items():
  f=ramp(*m['interval'])
  for i in fit['groups'][g]:
   a=res[i];v=m['translate']
   a['position']=[q+f*d for q,d in zip(a['position'],v)]
   a['scale']=[q+f*d for q,d in zip(a['scale'],m['addScale'])]
   for k,d in zip(('yaw','pitch','roll'),m['addYawPitchRoll']):a[k]+=f*d
   if g.startswith('case'):
    a['position'][0]=rows[i]['position'][0]+sum(s['dx']*ramp(*s['interval']) for s in fit['markers']['sequence'] if s['fromCase']<=int(g[4:]))
 for i in fit['groups'].get('wing',[]):res[i]['position'][2]+=593*ramp(.38,.84)
 for b in fit['markers'].get('forts',[]):
  t=ramp(.12,.92);l=b['halfLength'];x,y,z=b['origin'];dx,dy=b['dir']
  d=b['closedReach']+(2*l-b['closedReach'])*t
  if b['bridged']:
   ang=degrees(acos(min(1,d/(2*l))))
   res[b['first']]['pitch']=ang
   r=res[b['second']];r['position']=[x+dx*d/2,y+dy*d/2,z+sqrt(max(0,l*l-d*d/4))]
   r['pitch']=-ang
  for i in b['fortRows']:
   res[i]['position']=[x+dx*(d+420),y+dy*(d+420)+(0 if b['bridged'] else gate*560),z]
  for i in b['guns']:res[i]['position']=[v+f for v,f in zip(res[b['head']]['position'],b['offsets'][str(i)])]
  for i in b['shoes']:res[i]['position'][2]+=190*(1-ramp(.92,1))
 return res
def mat(r):
 y,p,b=map(radians,(r['yaw'],r['pitch'],r['roll']));cy,sy,cp,sp,cb,sb=cos(y),sin(y),cos(p),sin(p),cos(b),sin(b)
 return np.array([[cy*cp,cy*sp*sb-sy*cb,-cy*sp*cb-sy*sb],[sy*cp,sy*sp*sb+cy*cb,-sy*sp*cb+cy*sb],[sp,-cp*sb,cp*cb]])*r['scale']
def point(r,p):return (mat(r)@p+r['position']).round(4).tolist()
def anchors(fit,rows,tag):
 for a in fit['spans']:
  a[tag]=[point(rows[i],p) for i,p in zip(a.get('corners',a['rows']+a['rows'][::-1]),a['localABCD'])]
 for l in fit['runtimeLines']:
  l[tag]=[point(rows[l[i]],l['local'+i.upper()]) for i in 'ab']

