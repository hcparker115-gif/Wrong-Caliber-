"""Generate the modular slot guide. Count the cost of every possible combination."""
from pathlib import Path
import itertools,json,random
base=Path(__file__).resolve().parents[2]/'ExportHero3'
deck=base/'Modules'
labels=['01','02','03','04','05']
slots=['Head','Torso','Arms','Hands','Legs','Feet','Belt']
def pool():
 geometry=json.loads((base/'Geometry.json').read_text());models={}
 for code in labels:
  models[code]=json.loads((deck/code/'Kit.json').read_text())['slots']
  geometry.update(json.loads((deck/code/'Geometry.json').read_text()))
 return geometry,models
def assemble(code,models):
 return sum((models[c][s] for c,s in zip(code,slots)),[])
def pick():
 geometry,models=pool()
 costs=[[sum(geometry[q][0]['tris'] for q in models[c][s]) for c in labels] for s in slots]
 def total(code):return sum(costs[j][int(c)-1] for j,c in enumerate(code))
 rng=random.Random(31517)
 while True:
  bags=[rng.sample(labels*2,10) for s in slots]
  kits=list(zip(*bags))
  if min(len(set(row)) for row in kits)>=4 and max(total(row) for row in kits)<=150000:break
 mixes=[dict(id='Mix%02d'%(j+1),choices=dict(zip(slots,row)),pieces=assemble(row,models),tris=total(row)) for j,row in enumerate(kits)]
 return mixes
def publish():
 geometry,models=pool()
 # A bounded optional LOD plan for mixed sets. Prefer reductions on covered
 # surfaces and small fittings. Do not change layer choices, morphs or bones.
 counts={};rate=[];largest=0
 costs={key:[r['tris'] for r in values] for key,values in geometry.items()}
 pref={'02_Lining':0,'Sleeves':1,'Yoke':2,'Drill':3}
 for combo in itertools.product(labels,repeat=7):
  keys=assemble(combo,models);value=sum(costs[k][0] for k in keys);largest=max(largest,value)
  if value>150000:
   order=sorted(keys,key=lambda k:(pref.get(k,10),-costs[k][0]))
   switches=[]
   for k in order:
    if value<=150000:break
    value-=costs[k][0]-costs[k][1];switches.append(k)
   counts[''.join(c[1] for c in combo)]=switches
  rate.append(value)
 data={'order':slots,'combinations':len(rate),'native_max':largest,'planned_max':max(rate),'planned_min':min(rate),'number_with_LOD1_substitutions':len(counts),'slot_costs':{code:{s:[sum(costs[i][j] for i in keys) for j in range(4)] for s,keys in models[code].items()} for code in labels},'lod1_overrides':counts}
 (deck/'Budget.json').write_text(json.dumps(data,indent=1))
 print({k:v for k,v in data.items() if k not in ['slot_costs','lod1_overrides']})
 print([(''.join(v[1] for v in x['choices'].values()),x['tris']) for x in pick()])
if __name__=='__main__':publish()
