"""Verify the published manifests, budget and test evidence. No Blender or editor required."""
from collections import Counter
from itertools import product
from outfit import *
def inspect():
 totals=Counter();atlas=set();files=set();kits={};count=0
 geometry,models=pool()
 for c in labels:
  manifest=json.loads((deck/c/'Kit.json').read_text())
  assert set(manifest['files'])==set(manifest['sockets'])
  assert set(manifest['files'])==set(sum(manifest['slots'].values(),[])+manifest['first_person']+list(manifest.get('boot04',{}).values()))
  for name,path in manifest['files'].items():
   file=base/path
   for j in range(4):
    f=file if not j else file.with_name(file.stem+'_LOD'+str(j)+'.fbx')
    assert f.is_file() and f.stat().st_size>1000,f
    files.add(f)
  for k in manifest.get('sockets',{}).values():atlas.add(k['atlas'])
  code=c[-1]*7;kits[c]=[resolve(code,i)['triangles'] for i in range(4)]
 for group in atlas:
  for name in ['BaseColor','Roughness','Metallic','Normal','Paint']:
   assert (base/'Maps'/group/('T_'+group+'_'+name+'.png')).is_file()
 plan=json.loads((deck/'Budget.json').read_text())
 peak=0
 for combo in product(labels,repeat=7):
  selection=''.join(code[1] for code in combo);pieces=assemble(combo,models)
  assert len(pieces)==len(set(pieces))
  assert ('04_AirLine' in pieces)==(combo[0]==combo[6]=='04')
  assert 'Hood' in pieces and sum(k.endswith('Sleeves') for k in pieces)==1 and sum(k.endswith(('Yoke','Undercoat')) for k in pieces)==1
  assert sum(k.endswith(('Drill','Lining','Tucked')) for k in pieces)==1
  overrides=plan['lod1_overrides'].get(selection,[])
  assert all(k in pieces for k in overrides)
  n=sum(geometry[k][int(k in overrides)]['tris'] for k in pieces)
  assert n<=150000,(selection,n)
  peak=max(peak,n);count+=1
 print('LOD totals',kits,'files',len(files),'atlases',sorted(atlas),'plans',count,peak)
 mixes=json.loads((deck/'Mix/Combinations.json').read_text())
 assert len(mixes)==10
 for row in mixes:
  selection=''.join(c[1] for c in row['choices'].values())
  req=resolve(selection)
  assert req['triangles']==row['tris'] and [it['piece'] for it in req['dressed']]==row['pieces']
 for col in slots:assert Counter(r['choices'][col] for r in mixes)==Counter(labels*2)
 for p in sorted(deck.glob('*/Checks_*.json')):
  r=json.loads(p.read_text());assert r['views']==936 and len(r['frames'])==39
  for k,v in r.items():
   if k!='frames':totals[k]+=v
 print('tests',dict(totals))
 union=json.loads((deck/'Mix/PairSweep.json').read_text())
 print('union',sum(fr['pairs'] for fr in union),sum(len(fr['crossings']) for fr in union))
 fbxs=json.loads((deck/'RoundTrip.json').read_text())
 print('reopened',len(fbxs),'failed',sum(not a['ok'] for a in fbxs.values()))
 for i in range(2,6):
  art=base.parent/'Concepts/Hero'
  for key in ('vs_Concept','head_vs_Concept','Folds','Details','Motion'):
   f=art/('Hero3_0'+str(i)+'_'+key+'.png');assert f.stat().st_size>10000
  assert (base.parent/'Blender/Scenes'/('Hero3_0'+str(i)+'.blend')).is_file()
 assert (art/'Hero3_Mix.png').is_file() and (art/'Hero3_Silhouette.png').is_file()
 readback=json.loads((deck/'SceneReadback.json').read_text())
 assert set(readback)==set(labels[1:])
 assert all(r['actions']==19 and not r['missing_images'] for r in readback.values())
 assert all(readback[c]['frames']==998 and not readback[c]['errors'] for c in ('02','04'))
 assert readback['05']['bones']==['upperarm_l','upperarm_r']
 assert sum(r.get('values',0) for r in readback.values())==19960
 print('scene readback',len(readback),'scenes, 19960 driven values')
 jacket=json.loads((deck/'02/ApronSweep.json').read_text())
 assert len(jacket)==998 and not any(p['contacts'] for p in jacket)
 for c,f,n in [('02','Apron',19),('04','Hose',1)]:
  q=json.loads((deck/c/(f+'Curves.json')).read_text())
  assert len(q['channels'])==n and len(q['clips'])==19 and sum(map(len,q['clips'].values()))==998
  assert all(0<=v<=1 for rows in q['clips'].values() for row in rows for v in row)
 for k,v in fbxs.items():
  if 'SplitApron' in k:assert len(v['targets'])==19
  if 'AirLine' in k:assert len(v['targets'])==1
 assert totals['views']==15*936 and not any(totals[k] for k in ['unmounted','interior','gaps','crossing_poses'])
 assert len(fbxs)==sum(len(json.loads(p.read_text()))*4 for p in deck.glob('0?/Geometry.json'))
 for src in sorted(deck.glob('0?/Geometry.json')):
  for k,levels in json.loads(src.read_text()).items():
   for j,item in enumerate(levels):
    name='SK_'+k+('_LOD'+str(j) if j else '')
    assert fbxs[name]['triangles']==item['tris'] and fbxs[name]['uv']==2
    assert item['weights']<=4 and not any(item[v] for v in ('boundary','flipped','nonmanifold','badverts','inconsistent','zero','unnormalized'))
 assert all(a['ok'] for a in fbxs.values()) and all(not fr['crossings'] for fr in union)
if __name__=='__main__':inspect()
