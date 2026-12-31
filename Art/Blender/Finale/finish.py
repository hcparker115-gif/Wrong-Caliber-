"""Publish reproducible clearance envelopes beside the six plain placement lists."""
from pathlib import Path
from PIL import Image
import numpy as np,json,math
root=Path(__file__).resolve().parents[2];out=root/'ExportFinale'
stats={}
for k in ['FN_TideClock','FN_LongDraw','FN_DeadWeight','FS_Wheel','FS_Hall','FS_Plumb']:
 rows=json.loads((out/(k+'.json')).read_text());p=out/(k+'_fit.json');ft=json.loads(p.read_text())
 assert all(set(r)=={'mesh','position','yaw','pitch','roll','scale'} for r in rows)
 assert sorted(sum(ft['groups'].values(),[]))==list(range(len(rows)))
 assert set(r['mesh'] for r in rows)==set(ft['parts'])
 assert all(len(b['half'])==3 and min(b['half'])>0 for b in ft['solids'])
 ft['solids']=[b for b in ft['solids'] if not b.get('added')]
 def proxy(label,c,d,yaw=0):
  ft['solids'].append(dict(label=label,center=c,half=[v/2 for v in d],yaw=yaw,pitch=0,roll=0,group='fixed',added=True))
 if k=='FN_TideClock':
  clearance={'sweptTop':545.1,'outerToPedestal':8.9,'innerToOuterBoresExcludingPivots':21,'ballToInnerBore':20}
  for j in (-1,1):proxy('trunnion end',[j*313,0,310],[39,64,64])
 elif k=='FN_LongDraw':
  clearance={'adjacentLeavesMin':3,'adjacentLeavesMax':19,'endToStockMin':22,'leafBottomZ':75,'deckCableTop':18}
  for j in (-1,1):
   proxy('terminal',[j*165,88,44],[112,62,64])
   proxy('terminal',[j*165,-88,44],[112,62,64])
   proxy('cable tray',[0,j*134,11],[439,80,14])
   proxy('pressure line',[j*380,0,152],[29,32,194])
 elif k=='FN_DeadWeight':
  clearance={'socketToPoint':13,'pointZ':[101,144.69],'sweepX':[90,268],'drumOuterRadius':42.5}
  proxy('brake handle',[-350,125,84],[69,17,69]);proxy('leads',[-38,149,11],[537,54,14])
 elif k=='FS_Wheel':
  clearance={'copingZ':1035,'bottomOfScoopZMin':1199,'scoopClearOverCoping':164,'towerChannelHalfWidth':584,'bucketHalfWidthMax':403}
  for s in (-1,1):
   for j in (-1,1):
    for i in range(4):
     z=2150+i*650;proxy('tapered tower',[967*j,s*(4810+55*i),z],[767,2500-305*i,651])
   for i in range(5):proxy('tower landing',[-1463,-s*(4820+42*i),1130+846*i],[246,2882-i*508,39])
  proxy('wheel service exclusion',[0,0,1540],[812,6100,680])
 elif k=='FS_Hall':
  clearance={'sillZ':3092,'weightBottomMinZ':3099,'verticalGap':7,'lateralGapBetweenWeights':233,'rainSpacing':2640}
  proxy('valve house',[-2096,-8090,2249],[1210,2037,1740])
  for i in range(5):proxy('valve landing',[-2828,-7391,1440+i*358],[283,622,32])
 else:
  clearance={'swayRadius':180,'lowerLipMinZ':4000,'boreRailMaxZ':1132,'tetherChordMin':6603.1,'tetherChordMax':6843,'tetherSectionSag':314}
  assert ft['bounds'][0][2]==0 and ft['bounds'][1][2]==13800
  for s in (-1,1):proxy('annex short rail',[-9757,670*s,1015],[62,16,112])

 ft['clearanceCm']=clearance
 ft['sweptBounds']=json.loads(json.dumps(ft['bounds']))
 if k=='FN_TideClock':ft['sweptBounds'][1][2]=545.1
 if k=='FS_Wheel':ft['sweptBounds'][1][2]=11201
 if k.startswith('FS'):ft['markers']['walkOpeningWidth']=79
 totals=[0,0,0];bytesum=0;files=0
 for n,d in ft['parts'].items():
  folder=out/n
  if k.startswith('FS') and d['triangles'][0]>120:assert len(d['triangles'])==3
  for i,count in enumerate(d['triangles']):
   f=folder/('SM_'+n+(f'_LOD{i}' if i else '')+'.fbx')
   assert f.stat().st_size>5000
   files+=1;totals[i]+=count
  size=None
  for tag in ['BaseColor','Normal','Metallic','Roughness']+(['Paint'] if k.startswith('FN') else []):
   f=folder/f'T_{n}_{tag}.png'
   im=Image.open(f);bytesum+=f.stat().st_size
   if size is None:size=im.size
   assert im.size==size
   if tag=='Paint':
    assert im.mode=='RGB' and 'icc_profile' not in im.info and not (np.asarray(im).sum(axis=2)>255).any()
   im.close()
 assert totals[0]==ft['unique']
 p.write_text(json.dumps(ft,indent=2)+'\n')
 stats[k]=dict(parts=len(ft['parts']),instances=len(rows),boxes=len(ft['solids']),triangles=totals,placedLod0=ft['placed'],fbxs=files,mapBytes=bytesum,sweep=ft['sweptBounds'])
 print(k,stats[k])
print(sum(s['mapBytes'] for s in stats.values()),sum(s['fbxs'] for s in stats.values()))
(root/'Concepts'/'FinaleKit'/'checks.json').write_text(json.dumps(stats,indent=2)+'\n')
