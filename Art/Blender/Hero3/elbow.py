"""Press the three elbow valleys into the right sleeve's normal and wear tile."""
import numpy as np
from numpy import sin,cos,exp,pi
from pathlib import Path
import os,cv2
cv2.setNumThreads(1)
out=Path(__file__).resolve().parents[2]/'ExportHero3/Maps/Drill'
def finish(arrays):
    size=arrays[0].shape[0]//4
    y,x=np.mgrid[0:size,0:size].astype('f')/(size-1)
    angle=2*pi*((x-.04)/.92-.5)
    row=29*(1-(y-.04)/.92)
    h=np.zeros_like(x)
    pressure=np.zeros_like(x)
    for i,(level,slope,width) in enumerate(((7.08,-.37,.57),(10.2,.21,.67),(13.44,-.21,.63))):
        delta=row-level+.53*cos(angle)+.48*sin(2*angle)+slope*sin(2*angle+.62*i)+.16*cos(3*angle+.8*i)
        intensity=(.61+.39*cos(angle+1.05+.29*i))*(.82+.18*cos(3*angle+i))
        valley=exp(-(delta/width)**2)
        peak=exp(-((delta-.99)/(width*1.47))**2)
        h+=intensity*(3.8*peak-4.6*valley)
        pressure+=intensity*(.155*peak-.34*valley)
    gy,gx=np.gradient(h)
    color,nm=[a[size*2:size*3,size:size*2] for a in arrays[:2]]
    # Partial occlusion in the trenches, and bleached yarn at the raised edges.
    color[:]=np.clip(np.rint(color*(1+pressure[...,None])),0,255).astype('uint8')
    n=nm.astype('f')/127.5-1
    n[:,:,0]-=gx*3.25
    n[:,:,1]+=gy*3.5
    n/=np.maximum(1e-6,np.linalg.norm(n,axis=2,keepdims=True))
    m=(row>4.05)&(row<15.96)
    nm[m]=np.clip(np.rint(127.5+127.5*n[m]),0,255).astype('uint8')
if __name__=='__main__':
    tmp=Path(os.environ['TEMP'])/'wc3/elbow'
    tmp.mkdir(exist_ok=True)
    files=['T_Drill_BaseColor.png','T_Drill_Normal.png']
    a=[cv2.imread(str(out/f))[:,:,::-1] for f in files]
    finish(a)
    for f,t in zip(files,a):
        assert cv2.imwrite(str(tmp/f),t[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1])
