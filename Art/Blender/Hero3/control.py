"""Always cut the test hole in a separate copy of the bind-pose triangle list."""
from pathlib import Path
import cv2,os,json,subprocess,numpy as np,shutil
cv2.setNumThreads(1)
tmp=Path(os.environ['TEMP'])/'wc3';root=Path(__file__).resolve().parents[2];out=root/'ExportHero3';art=root/'Concepts/Hero'
folder=tmp/'negative_control';folder.mkdir(exist_ok=True)
n,m,total,_=json.loads((tmp/'probe.json').read_text())
pos=np.fromfile(tmp/'p0.dat','f').reshape(-1,3);faces=np.fromfile(tmp/'tris.dat','i').reshape(-1,3)
centers=pos[faces[:m]].mean(1)
x,y,z=centers.T;hole=(x>87)&(y*y+(z-1240)**2<34**2)
shutil.copyfile(tmp/'p0.dat',folder/'p0.dat')
assert hole.sum()>0
def render(bad):
 data=np.concatenate([faces[:m][~hole],faces[m:]]) if bad else faces
 data.tofile(folder/'tris.dat')
 subprocess.run([str(tmp/'probe.exe'),str(n),str(len(data)-(total-m)),str(len(data)),'1'],cwd=folder,check=True)
 return np.fromfile(folder/'view0.dat','uint8').reshape(24,704,608)
good=render(False);bad=render(True)
assert np.array_equal(good,np.fromfile(tmp/'view0.dat','uint8').reshape(good.shape))
counts=[(q>1).sum((1,2)).tolist() for q in [good,bad]]
metrics=dict(test='Copy of bind-pose geometry, front chest, radius 34 mm, triangle centroids',removed=int(hole.sum()),intact=counts[0],cut=counts[1],intact_sum=sum(counts[0]),cut_sum=sum(counts[1]),sensitive_directions=int(np.sum(np.array(counts[1])>np.array(counts[0]))))
print(metrics,flush=True)
(out/'DaylightControl.json').write_text(json.dumps(metrics,indent=2))
def tile(q,c,title):
 raw=np.uint8(np.where((q==1)[:,:,None],np.array([21,22,21]),np.array([255,0,255])))
 raw=cv2.copyMakeBorder(raw,64,16,8,8,cv2.BORDER_CONSTANT,value=(32,30,28))
 cv2.putText(raw,title+'    /    '+str(c)+' exposed px',(22,40),cv2.FONT_HERSHEY_SIMPLEX,.76,(212,226,234),1,cv2.LINE_AA)
 return raw
cols=[0,1,7]
sheet=np.vstack([np.hstack([tile(raw[i],counts[j][i],['INTACT','CUT COPY'][j]+'    '+str((i*45)%360)+' deg') for i in cols]) for j,raw in enumerate((good,bad))])
cv2.imwrite(str(art/'Hero3_DaylightControl.png'),sheet)
assert metrics['cut_sum']>metrics['intact_sum']
