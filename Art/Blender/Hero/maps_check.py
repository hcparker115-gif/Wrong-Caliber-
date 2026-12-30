from catalog import *
import numpy as np,json
from PIL import Image
report={}
for n,size in SIZES.items():
 for k in ['BaseColor','Normal','Roughness','Metallic','Paint']:
  im=Image.open(OUT/n/f'T_{n}_{k}.png')
  assert im.size==(size,size)
  if k=='Paint':
   assert im.mode=='RGB' and not im.info.get('icc_profile')
   a=np.asarray(im);assert a.sum(axis=2).max()<=255 and not np.any((a>0).sum(axis=2)>1)
   report[n]=dict(resolution=size,maximum=int(a.sum(axis=2).max()),active=[int(np.count_nonzero(a[...,i])) for i in range(3)])
(OUT/'textures.json').write_text(json.dumps(report,indent=1))
