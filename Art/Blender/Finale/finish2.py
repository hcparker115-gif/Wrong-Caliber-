"""Finish batch 2 after run2.py audit batch2. Do not rebuild the approved batch 1 assets."""
from pathlib import Path
from math import *
import json,numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[2];out=root/'ExportFinale';review=root/'Concepts'/'FinaleKit'
stats={}
def obb(label,c,d,a=0,group='fixed'):
 return dict(label=label,center=list(c),half=[x*.5 for x in d],yaw=a,pitch=0,roll=0,group=group)
def place(p,a,origin):
 x,y,z=p;c=cos(radians(a));s=sin(radians(a))
 return [round(origin[0]+x*c-y*s,5),round(origin[1]+x*s+y*c,5),round(origin[2]+z,5)]
def fitlane(k,f,rows):
 mods=f['modules'];weir=k=='FL_Weir';rack=k=='FL_Rack';board=k=='FL_Board'
 f['markers']=dict(pitch=100,deckTop=420,throughZ=44,outboard='-Y',gate='overlay 100 at same pivot',feed=[0,50,44],end='50 cm terminal. Origin centres its last half cell.',turnCentre=[0,50,0],turnDegrees=90)
 f['motion']=dict(scroll='U + (prior arclength cm - distance travelled cm)/100, wrap U. V 0..1 across. Same phase for the two Board surfaces in one lane.',light='Run lenses steady. Pulse selectA, selectB or selectC exclusively on pickup. Nothing mechanical cycles.',cycleLengthsCm=[13000+2*pi*r for r in (72,50,28)])
 f['sweptBounds']=f['bounds']
 f['solids']=[]
 for m,p in mods.items():
  sb=[];p['solidsLocal']=sb
  if m in ('100','End'):
   length=100 if m=='100' else 50
   if weir:
    sb.append(obb('ceramic trough',[0,0,37],[length,73,24]))
    for u in (.26,.78):
     for j in (-1,1):sb.append(obb('foot',[(u-.5)*length,j*27,13],[16,14,26]))
   if rack:
    sb.append(obb('overhead shoes',[0,0,49],[length,56,10]))
    for u in ([.092,.908] if m=='100' else [.48]):
     x=length*(u-.5)
     for j in (-1,1):sb.append(obb('porcelain standard',[x,j*33,29],[16,15,58]))
     sb.append(obb('crosshead',[x,0,57],[12,70,10.4]))
   if board:sb.append(obb('shelf unit',[0,0,60],[length,78,120]))
  elif m=='Turn':
   # Narrow angular bands along the exact annular sector. Trim outer and inner end tangents to the socket planes.
   for i in range(12):
    a=(i+.5)*7.5
    for j in range(4):
     inside,outside,z,h=(14,86,37,24) if weir else (22,78,49,10) if rack else (11,84.1,60,120)
     w=(outside-inside)/4;r=inside+w*(j+.5)
     c=[r*sin(radians(a)),50-r*cos(radians(a)),z]
     l=2*(r-w*.5 if i in (0,11) else r+w*.5)*tan(radians(3.75))
     sb.append(obb('bend',c,[l,w+.05,h],a))
   if not board:
    a=45 if weir else 43.2
    for s in (-1,1):
     r=50-s*(27 if weir else 33);z=13 if weir else 29
     sb.append(obb('corner foot',[r*sin(radians(a)),50-r*cos(radians(a)),z],[16,15,2*z],a))
    if rack:sb.append(obb('crosshead',[50*sin(radians(a)),50-50*cos(radians(a)),57],[12,70,10],a))
  elif m=='Gate':
   lo,hi=p['bounds'];sb.append(obb('picker',[(a+b)/2 for a,b in zip(lo,hi)],[b-a for a,b in zip(lo,hi)]))
   p['ports']=[]
   for i,d in enumerate((-22,0,22)):
    if weir:pickup=[[0,d,44],[0,d,49],[0,44,49],[0,50,44]]
    elif rack:pickup=[[0,d,44],[0,d,10],[0,37,10],[0,50,44]]
    else:pickup=[[0,d,44],[0,d,44+27*i],[0,-32.7,44+27*i],[0,-37,44],[0,50,44]]
    p['ports'].append(dict(lane='ABC'[i],transfer=pickup,receiver=[0,50,44],mode='light handoff, no physical belt between last tray and feed'))
  row=rows[f['groups'][m][0]]
  for q in sb:f['solids'].append(dict(q,center=place(q['center'],row['yaw'],row['position']),yaw=q['yaw']+row['yaw'],group=m))
 f['ring']=[]
 prior=[0.,0.,0.]
 for x,y,a,n in [(-2000,-1300,0,40),(2050,-1250,90,25),(2000,1300,180,40),(-2050,1250,270,25)]:
  for i in range(n+1):
   m='100' if i<n else 'Turn'
   pivot=place([(50+i*100 if i<n else 100*n),0,0],a,[x,y,420])
   f['ring'].append(dict(module=m,position=pivot,yaw=a,priorCm=prior.copy()))
   for j,q in enumerate(mods[m]['lanes']):prior[j]+=q['length']
 assert len(f['ring'])==134 and max(abs(a-b) for a,b in zip(prior,f['motion']['cycleLengthsCm']))<.001
 for q in f['runtimeLines']:q['parent']='Gate'
 f['routeNote']='All through contacts stay on Z44. Rack carries by base underneath. Board B/C have additional elevated shelf routes in the same scrolling meshes. Transfer between shelves and feed by a pulse. Clear particle/round on transfer, respawn at receiver.'
def fitpod(k,f,rows):
 f['solids']=[]
 for i,row in enumerate(rows):
  n=row['mesh']
  if n.endswith('_Lens'):continue
  lo,hi=f['parts'][n]['bounds']
  group=next(j for j,ids in f['groups'].items() if i in ids)
  c=[(a+b)/2 for a,b in zip(lo,hi)];d=[b-a for a,b in zip(lo,hi)]
  local=obb(n,c,d,group=group)
  f['parts'][n]['solidLocal']=local
  a=radians(row['pitch']);x,y,z=[v*s for v,s in zip(c,row['scale'])]
  world=[v+w for v,w in zip(row['position'],[x*cos(a)-z*sin(a),y,x*sin(a)+z*cos(a)])]
  f['solids'].append(dict(obb(n,world,[v*s for v,s in zip(d,row['scale'])],group=group),pitch=row['pitch'],row=i))
 f['motion']['witness']='PinL_Lens and PinR_Lens are rooted at the upper ferrules. Scale local Z by 1+1.5u. Length 8..20. Independent of the steady journals.'
 f['markers']={'bearerTop':[0,0,0],'groundAtRest':-348.45,'mountRule':'Four independent choices at placements. u is 0 seated to 1 at full lift. Match commanded heave, clamp by actual ground. XY nominal scale 1.'}
 for q in f['runtimeLines']:
  q.setdefault('parent','root')
  if q['kind']=='lower chain':q['formula']='Upper-arm local X=-s*.82*333. Follow the eye axes in root space at [±.64a,Y,-54-.82h]. Fit a 186 cm parabolic arc through both eyes.'
 f['fitNote']='Transform each part solidLocal by its live row. Solids here are root rest boxes, not a second set to add. The compound hull is conservative near curves. Flexible and light parts have no solids.'
for n in ['FL_Weir','FL_Rack','FL_Board','FP_Churn','FP_Jack','FP_Bag']:
 fpath=out/(n+'_fit.json');f=json.loads(fpath.read_text());rows=json.loads((out/(n+'.json')).read_text())
 assert sorted(sum(f['groups'].values(),[]))==list(range(len(rows)))
 assert all(set(r)=={'mesh','position','yaw','pitch','roll','scale'} for r in rows)
 assert set(r['mesh'] for r in rows)==set(f['parts'])
 assert f['checks']
 (fitlane if n.startswith('FL') else fitpod)(n,f,rows)
 assert f['solids'] and all(min(b['half'])>0 for b in f['solids'])
 total=0
 for q in f['parts']:
  stem=out/q
  assert (stem/('SM_'+q+'.fbx')).stat().st_size>5000
  size=None
  for tag in ['BaseColor','Normal','Roughness','Metallic','Paint']:
   path=stem/('T_'+q+'_'+tag+'.png');total+=path.stat().st_size
   with Image.open(path) as im:
    size=size or im.size;assert im.size==size
    if tag=='Paint':assert im.mode=='RGB' and 'icc_profile' not in im.info and np.asarray(im).sum(2).max()<=255
 stats[n]=dict(fbx=len(f['parts']),triangles=f['placed'],boxes=len(f['solids']),mapBytes=total,bounds=f['sweptBounds'],checks=f['checks'])
 if n.startswith('FL'):stats[n]['cells']={m:x['triangles'] for m,x in f['modules'].items()}
 print(n,stats[n],flush=True)
 fpath.write_text(json.dumps(f,indent=2)+'\n')
print('Maps total',sum(s['mapBytes'] for s in stats.values()),'FBX',sum(s['fbx'] for s in stats.values()))
(review/'checks2.json').write_text(json.dumps(stats,indent=2)+'\n')
