"""Readback motion, placement and clearance audit. No game or editor dependencies."""
from pathlib import Path
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
import json,itertools,math,cv2
import numpy as np
import motion3 as m
from collections import Counter
cv2.setNumThreads(1)
out=Path(__file__).resolve().parents[2]/'ExportFinale'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf8')
def rowbox(r,meta):
 a,b=np.array(meta[r['mesh']]['bounds'])
 R=m.mat(r);c=R@((a+b)*.5)+r['position'];h=np.abs(R)@((b-a)*.5)
 return c-h,c+h
def audit(name):
 rows=read(out/(name+'.json'));path=out/(name+'_fit.json');f=read(path);meta=f['parts']
 if name[:2]=='FG':f['markers']['crane']['travelX']=[-1150,-50]
 assert Counter(r['mesh'] for r in rows)==f['instanceCounts']
 assert sum(a['triangles'][0] for a in meta.values())==f['unique']
 total=0
 for n,a in meta.items():
  assert (out/n/('SM_'+n+'.fbx')).is_file()
  maps=list((out/n).glob('T_*.png'));assert len(maps)==5
  for p in maps:
   v=cv2.imread(str(p),-1);assert v is not None and v.shape[0]==v.shape[1]
   if 'Paint' in p.stem:assert v.sum(axis=-1).max()<=255
   total+=p.stat().st_size
  a.update(textureSize=v.shape[0])
 protected=[]
 def test(label,a,b):protected.append((label,a,b))
 for s in [-1,1]:
  test('walk side',[-2185,s*1400-45,420],[2203,s*1400+45,627])
  x=-2140 if s<0 else 2158
  test('walk end',[x-45,-1445,420],[x+45,1445,627])
  test('upper gallery',[-1805,s*1500-96,750],[1805,s*1500+96,962])
  for x in [-1350,-450,450,1350]:
   test('gallery ladder',[x-51,min(s*1450,s*1500),420],[x+51,max(s*1450,s*1500),956])
  test('rail stops',[-2005,s*700-22,1273],[-1989,s*700+22,1316])
  test('rail stops',[789,s*700-22,1273],[805,s*700+22,1316])
 test('tower + dish',[1466,-250,420],[2046,250,2131])
 test('tower ladder',[1400,-200,420],[1554,170,960])
 test('garage incl ramp',[-3100,-300,0],[-1800,300,377])
 test('hatch',[-2303,-66,377],[-2170,66,640])
 test('stern ladder',[-2950,350,0],[-2250,542,635])
 test('courier approach',[-3041,-430,385],[-2400,430,2500])
 test('train',[-2857,-1435,188],[-2381,-495,610])
 test('ploughs',[2369,-1617,8],[2701,1617,319])
 test('scoops',[2160,-672,0],[2900,672,390])
 test('crane bridge',[-1258.51,-741,1277],[58.51,741,1427.36])
 band='Bandstand' in name
 reach=842 if band else 2474
 if band:
  test('park sleeve',[-1196,-771,1325],[-4,771,1377])
 else:test('crane sleeve',[-1196,-1870,1325],[-4,1870,1377])
 test('crane tip',[-1190,-reach,1317],[-10,reach,1376])
 test('head travel',[-1186,-reach,1296],[-14,reach,1380])
 test('stowed hook',[-1186,-26,1074],[-13,26,1303])
 lo=np.full((len(rows),3),np.inf);hi=-lo;err=0
 def collect(v):
  nonlocal lo,hi
  box=np.array([rowbox(r,meta) for r in v]);lo=np.minimum(lo,box[:,0]);hi=np.maximum(hi,box[:,1])
 for u in np.linspace(0,1,101):
  rr=m.advance(rows,f,u)
  collect(rr)
  if u==0 or u==1:
   target=rows if u==0 else f['deployed']
   for a,b in zip(rr,target):
    for k in ['position','scale','yaw','pitch','roll']:assert np.allclose(a[k],b[k]),(name,a,b)
  for b in f['markers'].get('forts',[]):
   if not b['bridged']:continue
   u0,u1=rr[b['first']],rr[b['second']]
   for a,q in [(u0,u1['position']),(u1,m.point(rr[b['head']],[-420,0,0]))]:
    err=max(err,np.linalg.norm(np.array(m.point(a,[1100,0,0]))-q))
 assert err<.001
 if 'Harbour' in name:
  end=m.advance(rows,f,1,1);collect(end);m.anchors(f,end,'gateOpen');f['gateOpen']=end
  for island in f['markers']['forts']:
   for tag,rr in [('rest',rows),('deployed',f['deployed']),('gateOpen',end)]:island[tag]=rr[island['head']]['position']
   island['shoeTravel']=[190,0];island['landingZ']=790
  f['maxHingeErrorCm']=float(err)
  assert len(f['markers']['forts'])==4
 # Crown moves after deployment. Calculate the elevation pin after yaw.
 for gun in f['markers'].get('trunnions',[]):
  i=gun['base'];j=gun['elevator'];r=f['deployed'][i]
  gun['pivot']=rows[i]['position'];gun['deployedPivot']=r['position']
  for y in np.linspace(*gun['yaw'],15):
   base=dict(r,yaw=y)
   for p in np.linspace(*gun['pitch'],10):
    barrel=dict(f['deployed'][j],yaw=y,pitch=p,position=m.point(base,[9,0,101]))
    for k,part in [(i,base),(j,barrel)]:
     a,b=rowbox(part,meta);lo[k]=np.minimum(lo[k],a);hi[k]=np.maximum(hi[k],b)
 f['sweptBounds']=[lo.min(0).round(3).tolist(),hi.max(0).round(3).tolist()]
 fail=[];margins={}
 for label,a,b in protected:
  dist=np.maximum(lo-b,a-hi).max(1)
  if label=='upper gallery':
   # The bracket on a Trestle is entirely below the gallery. Re-test its two layers separately.
   for j,r in enumerate(rows):
    if r['mesh'].endswith('_Trestle'):
     d=100000
     for v in meta[r['mesh']]['solidLocal']:
      p=m.point(r,v['center']);h=np.array(v['half'])
      d=min(d,np.maximum(p-h-b,np.array(a)-p-h).max())
     dist[j]=d
  idx=np.where(dist<-.001)[0]
  if len(idx):fail.append([label,sorted(set(rows[j]['mesh'] for j in idx))])
  margins[label]=min(margins.get(label,10000),round(float(dist.min()),3))
 if band:
  f['markers']['crane']=dict(stowBTD=[0,0,0],parkX=-600,jack=400,fullReachWhen='locked at u=1, mute upper drop across working bay',fullReachX=[-520,-200])
  # At full lift and a central bridge station evaluate the complete lateral telescope sweep.
  for phase,rr in [('locked',f['deployed'])]:
   for label,a,b in [('throw',[-566,-2474,1296],[-154,2474,1380]),('empty hook',[-556,-2426,1074],[-163,2426,1304])]:
    distances=[]
    for r in rr:
     aa,bb=rowbox(r,meta);d=max(np.maximum(aa-b,a-bb))
     if d<0:fail.append([phase+' '+label,r['mesh']])
     distances.append(d)
    margins[phase+' '+label]=round(float(min(distances)),3)
 print(name,'poses',len(rows),len(meta),'surfaces',len(f['spans']),'err',err,'bounds',f['sweptBounds'],'conflicts',fail,flush=True)
 f['checks']=dict(samples=101,method='Union of transformed local mesh boxes, cm. Minimum separating distance along a single axis against route boxes. Includes gate translation and 150 aim poses per crown.',clearances=margins,overlaps=fail)
 if name=='FG_Needle':
  for i,l in enumerate(f['runtimeLines']):l['takeUp']=[round(.08*(i//2),4),round(.08*(i//2)+.44,4)]
 if name=='FW_Harbour':
  f['spans'][2]['disableWhen']='courier, garage, boarding, train'
  f['markers']['walkable']=dict(bridgeLocal=dict(x=[0,1100],y=[-66,66],z=0),porches=[dict(ladder=[b['origin'][0]*.982,1468*(1 if b['origin'][1]>0 else -1),420],landing=[b['origin'][0]*.982,1625*(1 if b['origin'][1]>0 else -1),790],to=b['first']) for b in f['markers']['forts'] if b['bridged']],islandLocal=dict(z=0,radius=[269,392],anglesFromEntry=[-72,72],exceptIsland=1))
  for b in f['markers']['forts']:
   b['groupRows']=b['fortRows']+b['guns']
 if name=='FW_Bandstand':
  for a in f['spans'][47:]:a['disableWhen']='crane working through this bay'
  f['motion']['wing']['parentGroup']='rise'
 f['mapBytes']=total
 if 'FG_' in name:
  assert f['sweptBounds'][1][0]-f['sweptBounds'][0][0]<=4600
 if 'Concertina' in name:
  f['markers']['hinges']=[dict(row=i,pivot=rows[i]['position'],axis=[1,0,0],roll=[88,0],order=1) for i in f['groups']['plates']]
 for c in f['spans']:
  if 'corners' not in c:c['corners']=c['rows']+c['rows'][::-1]
 for g in f['markers'].get('hinges',[]):
  if 'row' in g and 'parent' in g:g.update(pivot=rows[g['row']]['position'],deployedPivot=f['deployed'][g['row']]['position'])
  if 'rows' in g:g.update(deployedPivot=f['deployed'][g['rows'][0]]['position'])
 for q in f['runtimeLines']:
  if q['kind']=='service':q['slack']='parabola in -Z, sag is midpoint drop'
 write(path,f)
 return dict(name=name,placements=name+'.json',fit=path.name,instanceCounts=f['instanceCounts'],uniqueTriangles=f['unique'],placedTriangles=f['placed'],bytes=total,spanCount=len(f['spans']),count=len(rows),runtimeLines=len(f['runtimeLines']),bounds=f['sweptBounds'])
if __name__=='__main__':
 data=[audit(x.stem[:-4]) for x in sorted(out.glob('F[GW]_*_fit.json'))]
 write(out/'Finale_Batch3.json',dict(assemblies=data,sourceMapBytes=sum(a['bytes'] for a in data),wholeKitMapBytes=sum(a.stat().st_size for a in out.rglob('*.png'))))

