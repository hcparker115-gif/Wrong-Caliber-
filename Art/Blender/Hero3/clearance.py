"""Flag unintended intersections, separately from the deliberate overlapping returns.
Odd/even ray classification along +X, retaining outward orientation across distinct shells.
Only an indicator. Count tested vertices in partner solid, not pixels in the rendered view.
"""
from pathlib import Path
import json,os,numpy as np
out=Path(__file__).resolve().parents[2]/'ExportHero3'
data=json.loads((out/'Geometry.json').read_text())
tmp=Path(os.environ['TEMP'])/'wc3'
faces=np.fromfile(tmp/'tris.dat','i').reshape(-1,3)
items={};i=0
sizes=json.loads((tmp/'parts.json').read_text()) if (tmp/'parts.json').exists() else {k:v[0]['tris'] for k,v in data.items() if not k.startswith('FP_')}
assert sum(sizes.values())==json.loads((tmp/'probe.json').read_text())[1], 'Rerun the current probe to refresh triangle ranges'
for k,n in sizes.items():
 ix=faces[i:i+n];items[k]=(ix,np.unique(ix));i+=n
def test(points,tri):
 mx=tri.max(axis=1);mn=tri.min(axis=1);t=points[np.all((points>=mn.min(axis=0))&(points<=mx.max(axis=0)),axis=1)]
 if not len(t):return 0
 a,b,c=tri.transpose(1,0,2)
 u=b-a;v=c-a;d=u[:,1]*v[:,2]-v[:,1]*u[:,2]
 count=0
 for j in range(0,len(t),128):
  p=t[j:j+128]
  y,z=p[:,1:2],p[:,2:3];l,r=np.where((y>=mn[:,1])&(y<=mx[:,1])&(z>=mn[:,2])&(z<=mx[:,2])&(abs(d)>1.e-9))
  dy=p[l,1]-a[r,1];dz=p[l,2]-a[r,2]
  s=(dy*v[r,2]-dz*v[r,1])/d[r];w=(dz*u[r,1]-dy*u[r,2])/d[r]
  h=(s>=0)&(w>=0)&(s+w<=1)&(p[l,0]<a[r,0]+s*u[r,0]+w*v[r,0])
  count+=int((np.bincount(l[h],weights=np.sign(d[r[h]]))>0).sum())
 return count
results=[]
for j,e in enumerate(json.loads((out/'Contacts.json').read_text())):
 pos=np.fromfile(tmp/f'p{j}.dat','f').reshape(-1,3).astype('d')
 tests={}
 for a,b in [('Glove_r','Pouch'),('Glove_r','Cup'),('Glove_r','Chain'),('Glove_r','Rag'),('Glove_l','Belt'),('Glove_r','Belt'),('Glove_r','Drill'),('Glove_l','Drill'),('Chain','Drill'),('Rag','Cup'),('Rag','Pouch'),('Cup','Drill'),('Pouch','Drill'),('Drill','Pouch'),('Rag','Drill'),('Boot_l','Boot_r'),('Glove_l','Glove_r')]:
  hit=test(pos[items[a][1]],pos[items[b][0]])
  if hit:tests[a+' in '+b]=hit
 results.append([e['clip'],e['frame'],tests])
print('screened',len(results))
(out/'Clearance.json').write_text(json.dumps(results,indent=1))
