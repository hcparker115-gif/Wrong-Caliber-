"""Retain the first drape simulation and cut an integrated armscye. Bake
the displaced dense cloth surface against its own unsculpted tangent frame."""
import numpy as np,cv2,os
from numpy import pi,sin,cos,exp
from pathlib import Path
from scipy.ndimage import gaussian_filter1d
cv2.setNumThreads(2)
tmp=Path(os.environ['TEMP'])/'wc3'
out=Path(__file__).resolve().parents[2]/'ExportHero3'
data=dict(np.load(tmp/'panels.npz'))
def sat(x):return np.clip(x,0,1)
def g(x,a):return exp(-(x/a)**2)
def s(x):x=sat(x);return x*x*(3-2*x)
def curve(q,t=.42):
 return (q+t*(np.roll(q,-1,axis=1)+np.roll(q,1,axis=1)-2*q)*.5)
def smooth(q):
 r=curve(curve(q,.41),.31)
 return gaussian_filter1d(r,.52,axis=0,mode='nearest')
def opening(k):
 # 32 stations on the perimeter of the cut. Rear, inside, front, outside.
 i=np.arange(32)
 x=np.clip(8-abs((i+8)%32-16),-4,4);z=np.clip(abs(i-16)-8,-4,4)
 return 24+np.roll(z,8),24+k*(12-x)
def contour(k):
 # Start at rear. On the left sleeve vertex 8 is under the arm.
 p=np.array([(0,-4),(-4,-4),(-4,0),(-4,4),(0,4),(4,4),(4,0),(4,-4),(0,-4)])
 points=np.rint([np.interp(np.arange(32),np.arange(9)*4,c) for c in p.T]).astype('i')
 return 24+points[0]*k,24+k*(12-points[1])
def shape():
 q=data['0'];z=q[:,:,2];a=(np.arange(48)[None,:]/24-1)*pi
 fullness=17*g(z-1090,52)+6*g(z-1160,112)-8*g(z-1025,26)
 fullness+=g(z-1092,53)*(5*cos(8*a+z*.021)+3*sin(13*a-.012*z)+6*sin(z*.086+3*sin(2*a)))
 fullness-=4*g(a+.87,.18)*g(z-1230,178)
 q[:,:,0]+=cos(a)*fullness;q[:,:,1]+=sin(a)*fullness
 q[:,:,2]-=g(z-1080,36)*(7+6*sin(4*a+.46)+2*cos(12*a))
 q[:3,:,:2]*=.942
 q=smooth(q)
 for k in (-1,1):
  zidx,ids=contour(k);ring=q[zidx,ids].copy()
  # Round the four corners cut from the yoke, drop the pit.
  ring[:,2]-=22*s((1360-ring[:,2])/40)
  ring=gaussian_filter1d(ring,1.08,axis=0,mode='wrap')
  ring[:,1]+=k*(4+5*g(ring[:,2]-1455,22))
  q[zidx,ids]=ring
  a=(np.arange(32)[None,:]/16-1)*pi
  key=str(9+int(k>0));arm=data[key];z=arm[:,:,2]
  ease=4.7*g(z-1275,150)+3.4*g(z-1140,57)*sin(.085*z+1.3*sin(3*a)+k)
  arm[:,:,0]+=cos(a)*ease;arm[:,:,1]+=sin(a)*ease
  arm=smooth(arm)
  # Blend a continuous crown from the grain of the upper sleeve into the yoke.
  base=arm[19].copy();direction=arm[19]-arm[18]
  for j in range(20,30):
   t=(j-19)/10;h=t*t*(3-2*t);b=base*(1-t)+ring*t
   outer=sat((1+sin(a[0])*k)*.5)
   b[:,1]+=k*(27*outer**1.4-4)*sin(pi*t)
   b[:,2]+=sin(pi*t)*(15*outer-6*(1-outer))
   b[:,0]+=cos(a[0])*sin(pi*t)*(5.7+2.7*cos(3*a[0]+k))
   arm[j]=b
  arm[29]=ring;data[key]=arm
  idx=str(12+int(k>0));leg=data[idx];z=leg[:,:,2];outer=sin(a)*k
  dress=(9*g(z-335,212)+16*g(z-690,202)+10*g(z-892,120)+3*g(z-197,62))*s((1030-z)/80)
  leg[:,:,0]+=cos(a)*dress*(1-.23*cos(a))-9*g(z-893,118)*s(-cos(a)*2)
  leg[:,:,1]+=sin(a)*dress*s((outer+.9)/.76)
  leg[:,:,1]+=k*5*g(z-828,132)
  # Stacks over the boot follow the seam, consistently on both silhouettes.
  z=leg[:,:,2];d=(g(z-186,68)*7+g(z-456,91)*4+g(z-807,84)*5)*sin(.094*z+1.65*sin(2*a+.35*k)+.81*cos(3*a))
  leg[:,:,0]+=d*cos(a);leg[:,:,1]+=d*sin(a)*s((outer+.9)/.7)
  leg[:,:,2]+=g(z-188,78)*(6*sin(a*3+.04*z)+3*cos(2*a+k))
  data[idx]=smooth(leg)
 data['0']=q
def up(panel,size):
 h,w=panel.shape[:2];u,v=np.meshgrid(np.arange(size,dtype='f')/size,np.arange(size,dtype='f')/(size-1))
 return cv2.remap(np.pad(panel,((2,2),(2,2),(0,0)),mode='wrap'),u*w+2,2+v*(h-1),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=2,keepdims=True),1.e-6)
def deriv(x,axis):return cv2.Sobel(x,cv2.CV_32F,int(axis==1),int(axis==0),ksize=3,scale=.125)
def bake(k,panel):
 size=1024
 p=up(panel,size);x,y,z=p.transpose(2,0,1)
 a=((np.arange(size,dtype='f')/size-.5)*2*pi)[None,:]
 t=unit(deriv(p,1));n=unit(np.cross(t,deriv(p,0)));b=unit(np.cross(n,t))
 lift=z*0
 def crease(dist,w,reach,amount):
  lift[:]+=amount*reach*(g(dist,w)-.66*g(dist+1.5*w,w*1.13)-.26*g(dist-1.9*w,w*1.6))
 if k==0:
  for i,z0 in enumerate((1068,1089,1117,1153)):
   crease(z-z0+17*sin(3*a+.75*i)+9*sin(5*a+i),6+i*.9,.67+.33*cos(3*a+i),3.9-i*.34)
  for i in (-1,1):
   crease(y+138+i*(11+.15*(z-1190)),6.8,g(z-1265,182)*s(x/60),2.3)
  for i in range(5):crease(170*sin(a+i*.4)+.22*(z-1104),6,g(z-1104,75),2.2)
 elif k in (9,10):
  side=-1 if k==9 else 1
  for i,z0 in enumerate((1060,1084,1114,1142,1160,1179,1218,1260,1319)):
   crease(z-z0-18*sin(a*2+i*.87+side)-8*cos(3*a-side*i),5+i*.55,(.69+.28*cos(3*a+i*2))*(.72+.4*cos(a)),3.3 if i<6 else 2.1)
  for i in (-1,1):crease(60*sin(a-.32*i)-.3*(z-1340),6,g(z-1370,95),2.8)
 else:
  side=-1 if k==12 else 1
  for i,z0 in enumerate((137,161,186,212,249,278)):
   crease(z-z0+20*sin(2*a+i*.83+side)+8*cos(3*a+i),5.5+.61*i,.54+.43*cos(2*a+i),4.5)
  for i,z0 in enumerate((417,447,471,492,523)):
   crease(z-z0+25*sin(a+.98*i+side)+8*cos(3*a+i),5.5+i*.43,.62-.47*cos(a),4.0)
  for i,z0 in enumerate((738,787,809,845,867,921)):
   crease(z-z0+(-1)**i*(abs(y)*.39-29)+6*sin(4*a+i),7.4,g(y,143)*(.75+.23*cos(a+1.7*i)),4.4)
  crease(z-780+.32*abs(y),14,s(-x/45),4.8)
 # True dense displaced reference and its signed normal transfer in the game tangent frame.
 hp=p+n*lift[...,None];hn=unit(np.cross(deriv(hp,1),deriv(hp,0)))
 tangent=np.stack([(hn*t).sum(2),(hn*b).sum(2),(hn*n).sum(2)],2)
 tangent[:3]=tangent[3];tangent[-3:]=tangent[-4];tangent[:,:3]=tangent[:,3:4];tangent[:,-3:]=tangent[:,-4:-3]
 np.savez_compressed(tmp/f'sculpt{k}.npz',height=lift.astype('f2'),normal=tangent.astype('f2'))
 print(k,hp.shape,round(float(np.max(abs(lift))),2),flush=True)
if __name__=='__main__':
 shape()
 np.savez_compressed(tmp/'cut.npz',**data)
 for k,q in data.items():bake(int(k),q)
