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
 parts=sum((models[c][s] for c,s in zip(code,slots)),[])
 if '04_AirLine' in parts and '04_DemandValve' not in parts:parts.remove('04_AirLine')
 if code[5]=='04' and code[4]!='04':
  parts[parts.index(models[code[4]]['Legs'][0])]=code[4]+'_Tucked'
 if code[5]!='04' and code[4]=='04':
  parts[parts.index('04_Drill')]='03_Drill'
 return parts
def plan(keys,geometry,value):
 pref={'02_Lining':0,'Sleeves':1,'Yoke':2,'Drill':3}
 switches=[]
 for k in sorted(keys,key=lambda k:(pref.get(k,10),-geometry[k][0]['tris'])):
  if value<=150000:break
  value-=geometry[k][0]['tris']-geometry[k][1]['tris'];switches.append(k)
 return switches
def pick():
 geometry,models=pool()
 def total(code):return sum(geometry[k][0]["tris"] for k in assemble(code,models))
 # Replay the accepted balanced random sample, including the original boot transfers.
 kits=[[('0'+c) for c in row] for row in ['5114243', '1235421', '4412534', '5353142', '3543254', '3324521', '2545435', '1421315', '4151312', '2232153']]
 mixes=[]
 for j,row in enumerate(kits):
  keys=assemble(row,models);value=total(row);sw=plan(keys,geometry,value)
  actual=sum(geometry[k][int(k in sw)]['tris'] for k in keys)
  mixes.append(dict(id='Mix%02d'%(j+1),choices=dict(zip(slots,row)),pieces=keys,tris=actual,native=value,lod1=sw))
 return mixes
def publish():
 geometry,models=pool()
 path=deck/'01/Kit.json';first=json.loads(path.read_text())
 sockets=json.loads((base/'Sockets.json').read_text())
 first['first_person']=['FP_Boiler','FP_Hide']
 for k in first['first_person']:first['files'][k]=k+'/SK_'+k+'.fbx'
 first['sockets']={k:sockets['Drill' if k=='01_Tucked' else 'Boiler' if k in ('Yoke','Sleeves') else k] for k in first['files']}
 first['requires']={}
 first['lods']=[sum(geometry[key][lev]['tris'] for key in assemble(['01']*7,models)) for lev in range(4)]
 path.write_text(json.dumps(first,indent=1))
 # The automatic LOD plan for mixed sets. Prefer reductions on covered
 # surfaces and small fittings. Do not change layer choices, morphs or bones.
 counts={};rate=[];largest=0
 costs={key:[r['tris'] for r in values] for key,values in geometry.items()}
 pref={'02_Lining':0,'Sleeves':1,'Yoke':2,'Drill':3}
 for combo in itertools.product(labels,repeat=7):
  keys=assemble(combo,models);value=sum(costs[k][0] for k in keys);largest=max(largest,value)
  if value>150000:
   switches=plan(keys,geometry,value)
   value=sum(costs[k][int(k in switches)] for k in keys)
   counts[''.join(c[1] for c in combo)]=switches
  rate.append(value)
 data={'order':slots,'combinations':len(rate),'native_max':largest,'planned_max':max(rate),'planned_min':min(rate),'number_with_LOD1_substitutions':len(counts),'slot_costs':{code:{s:[sum(costs[i][j] for i in keys) for j in range(4)] for s,keys in models[code].items()} for code in labels},'lod1_overrides':counts}
 (deck/'Budget.json').write_text(json.dumps(data,indent=1))
 print({k:v for k,v in data.items() if k not in ['slot_costs','lod1_overrides']})
 print([(''.join(v[1] for v in x['choices'].values()),x['tris']) for x in pick()])
if __name__=='__main__':publish()
