"""Validate FBX interfaces in UE coordinates against the shipped hull geometry and all 134 ring cells."""
from shop import *
from match_common import clear,load,old
from metrics2 import bb,verts,world,write
from motion2 import posed
def yaw(q,deg,p=zero):
 a=radians(deg);x,y,z=q
 return np.array([x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z])+p
def ring():
 for (x,y,a,n) in [(-2000,-1300,0,40),(2050,-1250,90,25),(2000,1300,180,40),(-2050,1250,270,25)]:
  for i in range(n):yield '100',yaw((50+i*100,0,0),a,[x,y,420]),a
  yield 'Turn',yaw((100*n,0,0),a,[x,y,420]),a
def audit(name,fn):
 clear();init(name,0);fn();base=out/(name+'_fit.json');fit=json.loads(base.read_text());rows=json.loads((out/(name+'.json')).read_text())
 lane=name.startswith('FL')
 meshes={n:verts(load(n,out)) for n in fit['parts']}
 hull=load('BW3_Hull',old);co=verts(hull);tri=co[np.array([q.vertices[:] for q in hull.data.polygons])];lo=tri.min(1);hi=tri.max(1)
 def patch(x0,x1,y0,y1):return (lo[:,0]<x1-.01)&(hi[:,0]>x0+.01)&(lo[:,1]<y1-.01)&(hi[:,1]>y0+.01)
 stats={}
 if lane:
  ringdata=list(ring());worst=0;joins=0;worstwalk=999
  for i,(seg,p,a) in enumerate(ringdata):
   seg2,p2,a2=ringdata[(i+1)%len(ringdata)]
   for path1,path2 in zip(fit['modules'][seg]['lanes'],fit['modules'][seg2]['lanes']):
    for key in (['travel','shelf'] if name=='FL_Board' else ['travel']):
     e=yaw(path1[key][-1],a,p);s=yaw(path2[key][0],a2,p2)
     worst=max(worst,float(np.linalg.norm(s-e)));joins+=1
   m=fit['modules'][seg]['meshes']+(fit['modules']['Gate']['meshes'] if seg=='100' else [])
   points=np.concatenate([meshes[n] for n in m]);ang=radians(a)
   qq=points@np.array([[cos(ang),sin(ang),0],[-sin(ang),cos(ang),0],[0,0,1]])+p
   worstwalk=min(worstwalk,np.min(np.array([2158-45-qq[:,0],qq[:,0]+2140-45,1400-45-np.abs(qq[:,1])])))
  assert worst<.0002 and worstwalk>=0
  for j in sides:
   for rect in [(-2100,2100,j*1300-50,j*1300+50),(j*2050-50,j*2050+50,-1350,1350)]:assert hi[patch(*rect),2].max()<=420.002
  stats=dict(cells=len(ringdata),joins=joins,maxErrorCm=round(worst,5),walk90Margin=round(float(worstwalk),4),hullTopMax=420)
  for k,m in fit['modules'].items():
   if k=='Turn':assert m['bounds'][0][0]>=-.001 and m['bounds'][1][1]<=50.001
   else:assert max(-m['bounds'][0][0],m['bounds'][1][0])<={'100':50,'End':25,'Gate':50}[k]+.001
  for q in t.parts.values():
   if hasattr(q,'samples'):
    assert q.samples[0]['z']==44
    vs=meshes[q.name]
    assert np.count_nonzero(abs(vs[:,2]-44)<.001)>=4
 else:
  vmin=np.full(3,np.inf);vmax=-vmin;ground=1e9;error=0;bottomClear=999;parts={};ropeClear=999
  for u in np.linspace(0.,1.,101):
   state,lines=posed(name,rows,fit,u)
   for r in state:
    n=r['mesh'];vs=world(meshes[n],r)
    xyz=[vs.min(0),vs.max(0)]
    if n not in parts:parts[n]=xyz
    parts[n]=[np.minimum(parts[n][0],xyz[0]),np.maximum(parts[n][1],xyz[1])]
    vmin=np.minimum(vmin,xyz[0]);vmax=np.maximum(vmax,xyz[1])
    ground=min(ground,348.45+u*fit['motion']['heave']+xyz[0][2])
    if '_Arm' in n:
     s=-1 if 'Port' in n else 1
     h=177+45*u;a=sqrt(333**2-h**2)/2
     tip=world(np.array([[-s*333,0,0]]),r)[0]
     error=max(error,np.linalg.norm(tip-[-s*a,r['position'][1],-54-h]))
     bottomClear=min(bottomClear,abs(tip[0])-84)
   if name=='FP_Jack':
    for l in lines:
     if l['kind']=='lower chain':ropeClear=min(ropeClear,l['via'][0][2]-9-(-54-h-15.5))
  assert ground>0 and error<.001 and vmax[2]<.001 and ropeClear>0
  extent=np.maximum(abs(vmin),abs(vmax));dx,dy=extent[:2]
  mounts=[];bottom=1e6
  for x in (-900,900):
   for y in (-810,810):
    sel=patch(x-dx,x+dx,y-dy,y+dy)
    bottom=min(bottom,float(lo[sel,2].min()))
    mounts.append(dict(position=[x,y,348.45],yaw=180 if y>0 else 0))
  assert bottom>=348.449
  # Imported bogie, sides and moving tread capsule.
  bo=verts(load('BW_Bogie',old));long=verts(load('BW3_Crawler',old));track=verts(load('BW_Link',old))
  r=max(hypot(v[0],130+v[2]) for v in track)
  shortGap=900-dx-max(150+r,max(abs(bo[:,0])))
  sideGap=1330-dy-810-max(max(abs(long[:,1])),max(abs(track[:,1])))
  assert min(shortGap,sideGap)>0
  fit['sweptBounds']=bb(np.array([vmin,vmax]));fit['placements']=mounts
  for n,e in parts.items():fit['parts'][n]['sweepInRoot']=bb(np.array(e))
  stats=dict(samples=101,mounts=4,lowestGroundCm=round(float(ground),3),hullUndersideCm=round(bottom,3),innerTrackGap=round(float(shortGap),2),outerTrackGap=round(float(sideGap),2),garageXGap=round(float(1800-900-dx),2),hatchLadderXGap=round(float(2185-900-dx),2),bowPloughXGap=round(float(2232-900-dx),2),aftRampXGap=round(float(2400-900-dx),2))
  if name=='FP_Jack':stats.update(jointErrorCm=round(float(error),6),lowerChainToShoeCm=round(float(ropeClear),2))
 print('PASS',name,stats,flush=True)
 fit['checks']=stats;write(base,fit)

