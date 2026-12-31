from pathlib import Path
import numpy as np,cv2,json
cv2.setNumThreads(1)
folder=Path(__file__).resolve().parents[2]/'ExportHero3'
reports={}
for group in ['Head','Drill','Leather']:
 d=folder/'Maps'/group;p=d/f'T_{group}_Paint.png'
 mask=cv2.imread(str(p),cv2.IMREAD_UNCHANGED)
 w=len(mask)
 if group=='Drill' and mask[:w//4,w//4:w//2].any():
  mask[:w//4,w//4:w//2]=0;cv2.imwrite(str(p),mask,[cv2.IMWRITE_PNG_COMPRESSION,2])
 z=mask.sum(axis=2,dtype=np.uint16)
 assert mask.dtype==np.uint8 and mask.shape==(w,w,3) and z.max()<=255
 reports[group]=dict(width=w,channel_max=int(z.max()),overlap=int((z>255).sum()),channels=[int((mask[:,:,c]>0).sum()) for c in (2,1,0)])
 for file in d.glob('*.png'):
  im=cv2.imread(str(file),cv2.IMREAD_UNCHANGED);assert im.shape[:2]==(w,w) and im.dtype==np.uint8
print(reports)
(folder/'PaintAudit.json').write_text(json.dumps(reports,indent=1))
