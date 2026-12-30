"""Check Hero1 delivery maps without loading Blender."""
from catalog import *
from PIL import Image
import numpy as np, json
dest=OUT/'Hero1'
report={}
for n in json.loads((dest/'triangles.json').read_text()):
 size=4096 if n in ('Ellis','Boiler') else SIZES[n]
 stats={'size':size}
 for key,mode in zip(['BaseColor','Normal','Roughness','Metallic','Paint'],['RGB','RGB','L','L','RGB']):
  with Image.open(dest/n/f'T_{n}_{key}.png') as im:
   assert im.size==(size,size) and im.mode==mode
   if key=='Paint':
    assert not any(k in im.info for k in ('gamma','icc_profile','srgb'))
    mask=np.asarray(im)
    assert int(mask.sum(2).max())<=255 and int((mask>0).sum(2).max())<=1
    stats['channels']=[int(q) for q in mask.max((0,1))]
   if key=='Normal':
    data=np.asarray(im)
    stats['meanBlue']=float(data[:,:,2].mean())
    assert stats['meanBlue']>=200
 report[n]=stats
(dest/'textures.json').write_text(json.dumps(report,indent=1))
print(len(report)*5,'textures validated')
