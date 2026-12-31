# Dedicated sackcloth dye on the prop charts. Preserve UVs and physical channels.
import cv2,numpy as np
from pathlib import Path
cv2.setNumThreads(1)
d=Path(__file__).resolve().parents[2]/'ExportExtras/Maps/Foundry'
tex=cv2.imread(str(d/'T_Foundry_BaseColor.png'))
rng=np.random.default_rng(237)
x,y=np.mgrid[0:512,0:512].astype('f')
def field(k):return cv2.resize(rng.standard_normal((k,k),dtype='f'),(512,512),interpolation=cv2.INTER_CUBIC)
for i in (4,9):
 q=tex[i//4*512:i//4*512+512,i%4*512:i%4*512+512]
 n=field(10)*8+field(45)*6+field(240)*6+field(512)*5
 dust=np.clip(field(19)+.64*field(49)+field(188)*.41-.4,0,2)
 grain=np.cos(x*2.8+y*.41)*np.sin(y*2.9)
 q[:]=np.clip(q.astype('f')*np.array([.50,.57,.63])+(n+9*grain-8*dust)[:,:,None],8,225)
cv2.imwrite(str(d/'T_Foundry_Sacking.png'),tex,[cv2.IMWRITE_PNG_COMPRESSION,2])
