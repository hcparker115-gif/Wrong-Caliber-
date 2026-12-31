import json
from pathlib import Path
d=Path(__file__).resolve().parents[2]/'ExportHero3'
def read(k):return json.loads((d/(k+'.json')).read_text())
g=read('Geometry')
lods=[sum(lst[j]['tris'] for k,lst in g.items() if not k.startswith('FP_')) for j in range(4)]
groups=[r for a in g.values() for r in a];issued={k:sum(i[k] for i in groups) for k in ['flipped','boundary','inconsistent','nonmanifold','badverts','zero','unnormalized']}
body=[a[0] for k,a in g.items() if not k.startswith('FP_')]
e=read('Daylight');clips=read('Clips')
imported=read('RoundTrip') if (d/'RoundTrip.json').exists() else {}
r=dict(lods=lods,maxweights=max(row['weights'] for row in groups),shells=sum(row['components'] for row in body),issues=issued,mesh_count=len(groups),fp=sum(a[0]['tris'] for k,a in g.items() if k.startswith('FP_')),imports=len(imported),fbxissues=[n for n,row in imported.items() if row['flipped']+row['nonmanifold']+row['inconsistent'] or row['bones']!=53 or row['weights']>4 or row['uv']!=2],rays=len(e)*24,bindsky=sum(e[0]['exterior_holes']),sky=sum(sum(r['exterior_holes']) for r in e),leaks=sum(sum(r['interior_pixels']) for r in e),contacts=sum(len(r['gaps_mm']) for r in e),gaps=sum(sum(1 for q in r['gaps_mm'].values() if q>0) for r in e))
r['clips']='\n'.join('| '+n+' | '+format(v[0]/30,'.2f')+' | '+str(v[1])+' | '+', '.join(str(q['frame']) for q in e if q['clip']==n)+' |' for n,v in clips.items())
print(json.dumps(r))
