from pathlib import Path
import numpy as np,cv2,os,json,subprocess
from scipy.ndimage import binary_fill_holes
cv2.setNumThreads(1)
tmp=Path(os.environ['TEMP'])/'wc3';root=Path(__file__).resolve().parents[2];out=root/'ExportHero3';art=root/'Concepts/Hero'
N=json.loads((tmp/'probe.json').read_text())
subprocess.run([str(tmp/'probe.exe')]+list(map(str,N)),cwd=tmp,check=True)
report=json.loads((out/'Contacts.json').read_text())
def panel(m):
 return np.array([[255,0,255],[0,0,0],[255,0,255]],np.uint8)[np.minimum(m,2)]
sheets=[]
for i,entry in enumerate(report):
 modes=np.fromfile(tmp/f'view{i}.dat',dtype=np.uint8).reshape(24,704,608)
 gaps=(modes>=2).sum((1,2));entry['interior_pixels']=gaps.tolist();entry['exterior_holes']=[]
 for m in modes:
  sky=np.uint8(m==0);cv2.floodFill(sky,None,(0,0),0)
  entry['exterior_holes'].append(int(sky.sum()))
 if i==0:cv2.imwrite(str(art/'Hero3_daylight.png'),np.vstack([np.hstack([panel(m) for m in row]) for row in np.split(modes,4)]))
 if i:
  im=cv2.resize(panel(modes[7]),(212,246),interpolation=cv2.INTER_AREA);im=cv2.copyMakeBorder(im,0,26,0,0,0,value=(23,23,23))
  cv2.putText(im,entry['clip']+'  /  '+str(entry['frame']),(8,264),cv2.FONT_HERSHEY_SIMPLEX,.49,(228,228,228),1,cv2.LINE_AA);sheets.append(im)
 if gaps.sum():print(entry['clip'],entry['frame'],gaps.sum(),np.argmax(gaps),flush=True)
sheets.extend([sheets[-1]*0]*2)
cv2.imwrite(str(art/'Hero3_daylight_poses.png'),np.vstack([np.hstack(sheets[j:j+8]) for j in range(0,len(sheets),8)]))
(out/'Daylight.json').write_text(json.dumps(report,indent=1))
print('interior',sum(sum(r['interior_pixels']) for r in report),'sky',sum(sum(r['exterior_holes']) for r in report),'clearance',{k:max(r['gaps_mm'][k] for r in report) for k in report[0]['gaps_mm']},flush=True)