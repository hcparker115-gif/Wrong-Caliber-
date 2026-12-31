import os,numpy as np,json,subprocess
from pathlib import Path
d=Path(os.environ['TEMP'])/'wc3';N=json.loads((d/'probe.json').read_text())
subprocess.run([str(d/'probe.exe')]+list(map(str,N)),cwd=d,check=True)
pts=['head','throat','waist','chest']+['wrist','sleeve','ankle','shoulder','elbow','knee']*2
for i in range(N[-1]):
 q=np.bincount(np.fromfile(d/f'view{i}.dat','u1'))
 print(i,{str(j)+pts[j]:n.item() for j,n in enumerate(q[2:]) if n})
