"""Counts enclosed through-pixels in the raw Cycles backface test, with 4-connected outside flood."""
from pathlib import Path
import cv2,numpy as np,json,sys
art=Path(__file__).resolve().parents[2]
root=art/'Concepts'/'Hero';out=art/'ExportHero2'/'Ellis'
im=cv2.imread(str(root/'Hero2_daylight.png'));assert im.shape==(960,2560,3)
report={}
for j in range(24):
 x=j%8*320;y=j//8*320;b,g,r=cv2.split(im[y:y+320,x:x+320])
 mag=np.uint8((r>125)&(g<60)&(b>125))
 assert np.all(mag[0]) and np.all(mag[-1]) and np.all(mag[:,0]) and np.all(mag[:,-1]) and np.sum(mag==0)>15000
 cv2.floodFill(mag,None,(0,0),2,flags=4)
 report[str(j)]={'yaw':45*(j%8),'pitch':[0,-39,37][j//8],'enclosed_magenta':int((mag==1).sum()),'object_pixels':int((mag==0).sum())}
print('24 views',sum(e['enclosed_magenta'] for e in report.values()),'leak pixels',sum(e['object_pixels'] for e in report.values()),'head pixels')
(out/('daylight_%s.json'%sys.argv[1])).write_text(json.dumps(report,indent=1))
