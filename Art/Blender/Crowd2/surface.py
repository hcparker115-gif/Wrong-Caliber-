"""Sample densely tessellated sculpt patches in their native UVs. Bake tangent detail, horizon occlusion and signed curvature."""
from carve import *
import cv2,sys,json
cv2.setNumThreads(1)
k=sys.argv[-1];rng=np.random.default_rng(896+list(cast).index(k))
def dot(a,b):return np.sum(a*b,axis=-1)
def unit(a):return a/np.maximum(.00001,np.linalg.norm(a,axis=-1,keepdims=True))
def gray(rgb):return np.mean(rgb,axis=2)
def blend(a,b,m):return a+(b-a)*sat(m)[...,None]
def soft(a,r):return cv2.GaussianBlur(a,(0,0),r)
def noise(n):return cv2.resize(rng.standard_normal((n,n),dtype='f'),(N,N),interpolation=cv2.INTER_CUBIC)
def byte(a):return np.clip(a,0,255).astype('uint8')
def col(h):return np.array(list(bytes.fromhex(h))[::-1],'f')
def getnorm(p):
 dv,du=np.gradient(p,axis=(0,1));n=unit(np.cross(du,dv));return n,unit(du),unit(np.cross(n,du))
def sample(fields,u,v,U,V):
 x=interp(U,u,np.arange(len(u)));y=interp(V,v,np.arange(len(v)))
 return cv2.remap(fields,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def facial(k,u,v):
 theta,z,t,eyes,nose,mouth=landmarks(k,u,v);w=abs(t);e=z-eyes
 wide,jaw,hollow,dev,depth,opening,chin,drop,temple,brow=types[k]
 a,b,c,d,p=[noise(n) for n in [12,43,101,236,N]]
 # Frontal projection with measured eye, nose, lip and chin anchors. Fade to the temples before the ears.
 import registration
 ref,xy=registration.source(k)
 x0,l,r,yl,yr,yn,ym,bot,left,right=xy
 dx=interp(t,[-96,-78,-55,-32,0,32,55,78,96],[left-.017,left+.01,l-(x0-l)*.45,l,x0,r,r+(r-x0)*.45,right-.01,right+.017])
 dx-=(nose-t)*.0028
 dy=interp(z,[1516,1526,1574,1606,1641,1661,1703,1772],[bot+.015,bot,ym,yn,(yl+yr)*.5,(yl+yr)*.5-.078,.145,0])
 dy+=g(e,18)*(np.where(t<0,yl,yr)-(yl+yr)*.5+(eyes-1641)*.0042)
 # Keep corner falloff continuous.
 im=cv2.remap(ref,(dx*ref.shape[1]).astype('f'),(dy*ref.shape[0]).astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f')
 gray0=gray(im);im+=((117-soft(gray0,49))*.31)[...,None]
 im=blend(im,gray(im)[...,None],np.full_like(x0+u,.42))
 im=im*np.array([.978,1.012,.936],'f')+np.array([-3,0,-4],'f')
 luma=gray(im);band=luma-soft(luma,2.3)
 im+=band[...,None]*.64
 # Recede from the frontal sample before the projection becomes grazing.
 weight=sat((w-51)/23)
 im=blend(im,soft(im,12),weight*.9)
 im+=weight[...,None]*(3.7*c+4*d+4*p)[...,None]
 mask=sat((92+4*b-w)/31)*sat((z-1518)/12)*sat((1756-z)/39)
 base=col(cast[k][3].split()[-1])*.87+(6*a+5*b+4*c+2*p)[...,None]
 rgb=blend(base,im,mask)
 socket=g(w-32,21)*g(e,16);buccal=g(w-51,16)*g(z-1597,24)
 eye=g(w-32,11)**1.7*g(e,4.1)
 rot=g(w-26,8)*g(z-1565,13)*sat(.52+b*.37+.24*c+.23*p)
 rgb=blend(rgb,col('29232A'),.29*socket+.16*buccal+.61*rot)
 rgb=blend(rgb,col('B3B7A9'),eye*np.where(t<0,.46,.13))
 glint=g(t+34,.75)*g(e-1.7,.69)+.7*g(t-30,.69)*g(e-1,.51)
 rgb=blend(rgb,col('D8E0DA'),glint)
 rgb=blend(rgb,col('403D37'),g(w-83,26)*g(z-1577,38)*(.43+.19*p+.18*b))
 rgb=blend(rgb,col('3E3832'),sat((1604-z+35*g(w-94,17))/47)*g(w-88,30)*(.3+.21*p))
 rgb=blend(rgb,col('453937'),sat((1565-z+.6*w+2*c)/32)*g(w,62)*(.22+.09*c+.12*b))
 # branching venules following temples and cheek
 vein=np.zeros_like(z)
 for s in (-1,1):
  for j in range(4):
   ax=39+8*j+5*sin(z*.137+j*3.6)+1.9*sin(z*.41+j)+a*.88
   vein+=g(t-s*ax,.33+.11*j)*g(z-1613-17*j,24)
 rgb=blend(rgb,col('352F43'),vein*.32)
 rgb+=((c*1.4+d*1.42+p*2.67)-6*g(w-14,7)*g(z-1606,4))[...,None]
 rf=.655+.06*b+.052*d-.48*eye-.12*socket
 detail=mask*(1-.86*weight)*(np.clip(band,-28,28)*.009+np.clip(luma-soft(luma,11),-30,30)*.012)+.018*p+.013*d-.05*vein
 return rgb,rf,detail
def bake(part):
 global N
 N=1024
 axis=(np.arange(N,dtype='f')/(N-1)-.04)/.92;U,V=np.meshgrid(axis,axis)
 ua,va=grid(k,part,0);uu,vv=np.meshgrid(ua,va)
 func=skull if part==5 else lambda k,u,v:cloth(k,part,u,v)
 low=func(k,uu,vv);ln=unit(sample(getnorm(low)[0],ua,va,U,V))
 high=func(k,U,V)
 hn,tu,tv=getnorm(high)
 if part==5:
  rgb,rf,detail=facial(k,U,V)
 else:
  # 80 mm repeat, finer cords within the repeat. The 2K delivery map is area filtered.
  phase=high[:,:,2]/80;around=(U*{0:1020,1:552,15:372}[part])/80
  rib=sin(2*np.pi*(around*6+.17*sin(phase*2*np.pi*5)))
  twill=sin((3*around+4*phase)*2*np.pi)*cos((3*around-4*phase)*2*np.pi)
  j=1.0 if k=='Docker' and part!=1 else 0
  detail=.095*twill+j*.22*rib+.032*noise(469)+.05*noise(213)
  if part==1:detail+=.36*g(abs(abs(U-.5)-.25)-.006,.004)
  if part==0:detail+=.35*g(abs(U-.5)-.014,.003)
  if part==15 and k in ('Docker','Shop','Baker','Clerk'):detail*=sat((V-.45)*29)
 high+=detail[...,None]*hn
 n,_,_=getnorm(high);tan=unit(tu-dot(tu,ln)[...,None]*ln);bitan=unit(np.cross(ln,tan))
 xy=np.stack([dot(n,tan),dot(n,bitan),dot(n,ln)],axis=2)
 xy[:,:,:2]*=.85 if part==5 else .77;xy[:,:,2]=np.maximum(xy[:,:,2],.47)
 xy=unit(xy);ao=np.zeros_like(U)
 for di in [0,1]:
  for sign in [-1,1]:
   peak=np.zeros_like(U)
   for dist in [4,13,32,64]:
    d=np.roll(high,sign*dist,axis=di)-high
    peak=np.maximum(peak,dot(unit(d),hn))
   ao+=peak*.25
 bend=np.zeros_like(U)
 for dist in [3,13]:
  for di in [0,1]:
   bend+=dot(np.roll(high,dist,axis=di)+np.roll(high,-dist,axis=di)-high*2,hn)/(dist*.53)
 bend=np.tanh(-bend*.83);ambient=np.clip(1-1.03*ao,.43,1)
 if part==5:
  rgb*=((.51+.49*ambient)+.052*bend)[...,None]
  if k=='Bloom':rgb=rgb*1.14+np.array([13,16,13],'f')
  return [rgb,xy,rf,ambient,bend]
 return [cv2.resize(q,(512,512),interpolation=cv2.INTER_AREA) for q in [xy,ambient,bend]]
def tile(a,i):return a[(i//4)*512:(i//4+1)*512,(i%4)*512:(i%4+1)*512]
tags=['BaseColor','Normal','Roughness','Metallic']
maps4=[cv2.imread(str(texture(k,t)),-1) for t in tags]
diff,nm,rough,metal=maps4
folder=here/'Bake'/k;folder.mkdir(parents=True,exist_ok=True)
for i in [0,1,15,5]:
 if i==5:rgb,nn,rf,ao,bend=bake(i)
 else:
  nn,ao,bend=bake(i)
  m=tile(nm,i)[:,:,::-1].astype('f')/127.5-1
  m[:,:,:2]*=.68
  tile(nm,i)[:]=byte(127.5+127.5*unit(np.dstack([m[:,:,:2]+nn[::-1,:,:2],nn[::-1,:,2]]))[:,:,::-1])
  tile(diff,i)[:]=byte(tile(diff,i).astype('f')*(ao[::-1]+.097*bend[::-1])[...,None])
 for field,data in [('AO',ao),('Curve',.5+.5*bend)]:
  cv2.imwrite(str(folder/f'{i}_{field}.png'),byte(data[::-1]*255))
 print('BAKE',k,i,N*N,round(float(ao.min()),4),flush=True)
if k=='Hazmat':
 from visor import glass
 ax=(np.arange(1024,dtype='f')/1023-.04)/.92
 rgb,nn,rf=glass(*np.meshgrid(ax,ax),rng)
for a,values,t in zip(maps4,[rgb,127.5+127.5*nn[:,:,::-1],255*rf,0*rf],tags):
 stamps=[cv2.resize(tile(a,q),(256,256),interpolation=cv2.INTER_AREA) for q in [6,9,10,11]]
 for i,stamp in enumerate(stamps):
  j,h=divmod(i,2);tile(a,11)[256*j:256*(j+1),256*h:256*(h+1)]=stamp
 a[512:1536,512:1536]=byte(values[::-1])
 assert cv2.imwrite(str(texture(k,t)),a,[cv2.IMWRITE_PNG_COMPRESSION,2])
