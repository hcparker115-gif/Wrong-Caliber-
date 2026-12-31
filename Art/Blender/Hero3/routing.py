import os,numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
tmp=Path(os.environ['TEMP'])/'wc3';a=np.load(tmp/'barriers.npy')
x,y=np.mgrid[8:358:8,-272:224:8];p=np.stack([x,y],axis=2).reshape(-1,2)
nodes=[];cost=np.sum((p-[19,-242])**2,axis=1)*4.
for z in range(980,1501,20):
 k=cKDTree(a[np.abs(a[:,2]-z)<46])
 d=k.query(np.c_[p,np.full(len(p),z)],distance_upper_bound=45,workers=1)[0];d=np.minimum(d,45)
 med=15 if z<1060 or z>1370 else 11
 target=np.array([min(172,20+(z-961)*1.04),min(5,-240+(z-986)*1.07)])
 pen=1300*np.maximum(0,med+5-d)**2+np.sum((p-target)**2,axis=1)*.010
 pen+=np.maximum(0,164-np.hypot(p[:,0],p[:,1]*.78))**2*80
 pen+=np.maximum(0,146-p[:,0])**2*(z>1130)*5
 pen+=np.maximum(0,122-p[:,1])**2*4.0*(1170<z<1290)
 w=np.full(len(p),np.inf);i0=np.zeros(len(p),int)
 c=cost.reshape(x.shape)
 for u in range(-6,7):
  for v in range(-6,7):
   r=np.roll(c,(u,v),axis=(0,1))
   if u<0:r[u:]=np.inf
   if u>0:r[:u]=np.inf
   if v<0:r[:,v:]=np.inf
   if v>0:r[:,:v]=np.inf
   b=r.ravel()+64*(u*u+v*v)
   mask=b<w;i0[mask]=np.flatnonzero(mask)-(u*x.shape[1]+v);w[mask]=b[mask]
 cost=w+pen
 nodes.append((z,i0,d))
j=np.argmin(cost+np.sum((p-[190,0])**2,axis=1)*5)
path=[]
for z,ix,d in reversed(nodes):
 path.append((*map(int,p[j]),z,round(d[j])));j=ix[j]
path=np.round(gaussian_filter1d(np.array(path,dtype=float),1,axis=0)).astype(int).tolist()
print(path)
