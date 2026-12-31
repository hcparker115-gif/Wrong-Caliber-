"""Small repeat and hero panel material library for the modular rig."""
import os,sys
from pathlib import Path
import numpy as np,cv2
from numpy import sin,cos,pi
cv2.setNumThreads(1)
base=Path(__file__).resolve().parents[2]/'ExportHero3/Maps'
m=1024;dest=base/'Yard';dest.mkdir(exist_ok=True)
y,x=np.mgrid[0:m,0:m].astype('f')/(m-1);u=(x-.04)/.92;v=1-(y-.04)/.92
edge=np.minimum.reduce([u,1-u,v,1-v])
def clip(x):return np.clip(x,0,1)
def col(h):return np.array(list(bytes.fromhex(h)),dtype='f')
def mix(a,b,t):return a+(b-a)*t[...,None]
def bell(x,r):return np.exp(-(x/r)**2)
def f(n):return cv2.resize(rng.standard_normal((n,n),dtype='f'),(m,m),interpolation=cv2.INTER_CUBIC)
tags=['BaseColor','Normal','Roughness','Metallic','Paint']
arr=[np.zeros((4096,4096,k) if k else (4096,4096),'uint8') for k in [3,3,0,0,3]]
for i,h in enumerate('424638 693F2E 492E23 3D302A 2F2B28 57544D 907D4D 211821 302B27 AE946E B17C26 432A22 141316 7A746A 2F302B 51513D'.split()):
 rng=np.random.default_rng(502+i)
 a,b,c,d,e,g=[f(k) for k in (5,14,43,133,381,m)]
 stress=bell(edge,.057)
 chip=.48*b+.42*c+.31*d+.19*e+.092*g+.24*a
 wear=clip(.37*c+.21*d+.24*b+.09*e+.9*stress-.35)
 dirt=clip(.56*a+.38*b+.23*c+.12*d-.19)
 rgb=col(h)+(3*a+2*b+2*c+3*d+3*e+2*g)[...,None]
 ht=.065*d+.061*e+.037*g
 r=.76+.033*b+.041*e;metal=x*0;paint=rgb*0
 if i in (0,10,14):
  # Chipped enamel, warm undercoat, rust-darkened steel and weld freckles.
  char=bell(u-.63,.24)*bell(v-.16,.162)
  cut=chip+1.65*stress+.64*char+.32*bell(v-.041,.08)-1.29
  primer=clip(9*(cut+.31));steel=clip(8*cut)
  rgb=mix(rgb,col('B48031')+(6*c+5*d+7*e)[...,None],primer)
  rgb=mix(rgb,col('574E43')+(5*b+9*c+8*e+7*g)[...,None],steel)
  rgb+=(4*e+4*g)[...,None]
  ht+=.77*primer-1.83*steel;metal=.056+.79*steel;r-=.18*steel+.086
  rgb*=1-(.23*dirt+.39*char)[...,None]
  paint[:,:,1 if i==10 else 0]=255*(1-primer)*(1-.48*dirt)
  pits=clip((e+.47*g-1.7+char*.6)*3)*char
  rgb=mix(rgb,col('201A15'),pits);ht-=2.9*pits
 if i in (1,2,3,11):
  crease=x*0
  for j in range(50):
   p,q,t=rng.random(3);t*=pi
   w=(u-p)*cos(t)+(v-q)*sin(t)+.011*a+.004*b+.0014*c
   crease+=bell(w,.0018+.002*(j%2))*bell((u-p)*sin(t)-(v-q)*cos(t),.035+.034*(j%4))
  grain=clip(.54*c+.46*e+.42*d+.31*g-.87)
  rgb+=(4*b+4*c+2*g-23*crease)[...,None]
  rgb+=col('412916')*(wear*.8+grain*(.14+.51*wear))[...,None]
  rgb*=1-(.26*dirt+.12*bell(edge-.024,.011))[...,None]
  ht+=.52*wear-.9*crease+.22*grain;r-=.105+.17*wear
  if i in (1,11):
   rgb=rgb*col('998475')/255*.66+col('281C16')*.39
   rgb+=(2*c+4*g+3*d+3*e)[...,None]
   rgb+=col('412E18')*(clip(.56*e+.24*d+.52*g-.80)*(.11+.51*wear))[...,None]
   r+=.15
 if i in (4,8,9,15):
  rgb+=(.9*c+1.9*g+1.6*cos(2*pi*(x*270+54*y)))[...,None]
  rgb+=col('261C13')*(wear*.61)[...,None];rgb*=1-.21*dirt[...,None]
  if i==15:
   rgb=(rgb*.59+col('0C0804')+(5*d+3*g+3*e)[...,None])*(1-.22*dirt[...,None]);paint[:,:,0]=255*(1-.54*dirt)
 if i in (5,6,7,12,13):
  scratch=x*0
  for j in range(75 if i!=7 else 20):
   p,q,t=rng.random(3);t*=pi
   w=(u-p)*cos(t)+(v-q)*sin(t)+.0015*c
   scratch+=bell(w,.00089+.0007*(j%2))*bell((u-p)*sin(t)-(v-q)*cos(t),.022+.018*(j%4))
  if i in (5,6,13):
   patina=clip(.4*b+.45*c+.22*d+.13*g+.14*a-.23+.49*stress)
   polish=clip(.41+.28*a-.27*b+.25*e-patina)
   rgb=mix(col(h)+(3*a+4*e+2*g)[...,None],col('393328'),patina*.92)
   rgb+=col('514431')*(.64*scratch+.56*polish+.34*wear)[...,None]
   ht=.039*g-.14*patina-.62*scratch;r=.444+.21*patina-.093*polish-.13*scratch+.023*g;metal=.88-.41*patina
  else:
   rgb=col(h)+(1.1*c+.8*g)[...,None]+col('37231F')*scratch[...,None]
   r=.142+.29*scratch+.018*d;ht=.009*g-.23*scratch
 if i==1:
  # Ochre drill cut on the bias. Double dark selvedge runs off centre.
  seam=u-.5-.037*v-.002*sin(12*v)
  tape=clip(1.4*bell(seam,.0049)+1.6*bell(seam-.013,.0026)+.8*bell(seam+.01,.002))
  weft=sin(2*pi*(u*363+.12*sin(v*1256)))*cos(2*pi*v*155)+.65*sin(v*2110)
  rgb=col('633913')+(4*a+3*b+2*c+3*d+6*e+6*g+14*weft)[...,None]
  rgb=mix(rgb,col('392B24')+(8*weft+6*g)[...,None],.91*tape)
  rgb+=col('513820')*(.32*wear)[...,None];rgb*=1-(.25*dirt+.10*stress)[...,None]
  ht=.145*weft+.16*e+.08*g-.17*tape;r=.89+.044*g+.04*weft
 dy,dx=np.gradient(ht)
 n=np.dstack([-dx,dy,np.ones_like(x)]);n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-7)
 for atlas,layer in zip(arr,(rgb,127.5+127.5*n,255*r,255*metal,paint)):
  atlas[i//4*m:(i//4+1)*m,i%4*m:(i%4+1)*m]=np.uint8(np.clip(layer,0,255))
for tag,atlas in zip(tags,arr):
 assert cv2.imwrite(str(dest/('T_Yard_'+tag+'.png')),atlas[:,:,::-1] if atlas.ndim==3 else atlas,[cv2.IMWRITE_PNG_COMPRESSION,2])
print('Yard tiles written')
