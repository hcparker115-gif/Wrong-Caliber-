"""Pack original workwear UV quadrants plus a bespoke 16-swatch 2K prop atlas."""
from pathlib import Path
import cv2,numpy as np,sys
cv2.setNumThreads(1)
art=Path(__file__).resolve().parents[2];source=art/'ExportHero3/Maps';dst=art/'ExportExtras/Maps'
def read(m,tag,size):
 a=cv2.imread(str(source/m/('T_'+m+'_'+tag+'.png')),-1)
 return cv2.resize(a,(size,size),interpolation=cv2.INTER_AREA)
def write(name,tag,data):
 d=dst/name;d.mkdir(exist_ok=True,parents=True)
 assert cv2.imwrite(str(d/('T_'+name+'_'+tag+'.png')),data,[cv2.IMWRITE_PNG_COMPRESSION,2])
tags=['BaseColor','Normal','Roughness','Metallic','Paint']
for tag in tags:
 if sys.argv[-1]=='maps_props':break
 rows=[read(k,tag,2048) for k in ('Drill','Leather','Head','Yard')]
 body=np.vstack([np.hstack(rows[:2]),np.hstack(rows[2:])])
 if tag=='Paint':body[:]=0
 write('Overalls',tag,body)
 if tag=='BaseColor':
  for key,col in [('Peat',[.54,.54,.62]),('Ink',[.39,.43,.57]),('Khaki',[1.38,1.13,.89]),('Wine',[1.37,.73,.85]),('Ocean',[.62,.89,1.3])]:
   copy=body.copy()
   for n in range(16):
    if n in (4,5,6):continue
    roi=copy[n//4*512:n//4*512+512,n%4*512:n%4*512+512]
    roi[:]=np.clip(roi.astype('f')*np.array(col[::-1])+2,0,255)
   write('Overalls',key,copy)
 print(tag,flush=True)
M=512
y,x=np.mgrid[:M,:M].astype('f')/M
def col(h):return np.array(list(bytes.fromhex(h))[::-1],dtype='f')
def clip(x):return np.clip(x,0,1)
def bell(x,r):return np.exp(-(x/r)**2)
def mix(a,b,w):return a+(b-a)*w[...,None]
def f(n):return cv2.resize(rng.standard_normal((n,n),dtype='f'),(M,M),interpolation=cv2.INTER_CUBIC)
for i,m in enumerate(['Yard','Loader']):
 src={k:read(m,k,2048) for k in tags}
 if not i:out={k:j.copy() for k,j in src.items()}
 else:steel=src
edge=np.minimum.reduce([x-.04,.96-x,y-.04,.96-y])
for i,h in enumerate('64251D 252326 623828 473024 BBA68A 514941 B78C51 221F20 652E25 C3AB82 C78B28 462D22 121212 888079 315175 322E27'.split()):
 rng=np.random.default_rng(3717+i)
 a,b,c,d,e,g=[f(q) for q in (6,18,46,91,255,512)]
 wear=bell(edge,.022);dirt=clip(.42*a+.24*b+.16*e-.15)
 rgb=col(h)+(4*a+3*b+3*c+3*d+3*e+3*g)[...,None]
 ht=.086*c+.099*e+.07*g;metal=x*0;r=.77+.038*c+.034*g
 if i in (0,10,14):
  chip=.34*a+.39*b+.29*c+.21*d+.16*e+.11*g+wear*1.34-(.77 if i==0 else 1.02)
  primer=clip(12*(chip+.15));cut=clip(16*chip)
  rgb=mix(rgb,col('40271A')+(9*e)[...,None],primer)
  rgb=mix(rgb,col('847974')+(12*b+7*d+9*g)[...,None],cut)
  rgb+=(7*e+5*g)[...,None];ht+=.45*primer-1.45*cut;metal=.075+.71*cut;r-=.161+.1*cut
 if i in (2,3,11):
  region=np.s_[i//4*M:i//4*M+M,i%4*M:i%4*M+M]
  grain=out['BaseColor'][region].astype('f')
  rgb+=.83*(grain-grain.mean(axis=(0,1)))+col('492914')*(wear*.68)[...,None]
  r=out['Roughness'][region]/255.;ht+=.1*d
 if i in (1,4,8,9,15):
  weave=np.sin(2*np.pi*(x*194+y*32))*np.cos(2*np.pi*y*143)+np.sin(2*np.pi*y*238)*.4
  ht+=weave*.18;rgb+=(7*weave+8*e+4*g+12*wear)[...,None];r+=.105
 if i in (5,6,7,12,13):
  scratch=0
  for _ in range(57):
   u,v,t=rng.random(3);t*=np.pi
   scratch+=bell((x-u)*np.cos(t)+(y-v)*np.sin(t)+.0006*c,.0013)*bell((x-u)*np.sin(t)-(y-v)*np.cos(t),.041)
  if i in (5,6,13):
   patina=clip(.33*b+.28*c+.18*d+.17*a-.09)
   rgb=mix(rgb,col('3D3222'),patina*.82)+col('533F25')*(.73*scratch+.54*wear)[...,None]
   metal=.91-.41*patina;r=.377+.26*patina-.14*scratch+.035*e;ht=.04*g-.32*scratch
  else:
   rgb=col(h)+(2*b+1.6*e+30*scratch)[...,None];ht=.006*e-.11*scratch;r=(.128 if i==7 else .72)+.31*scratch
 rgb*=1-(.19*dirt)[...,None]
 dy,dx=np.gradient(ht);n=np.dstack((np.ones_like(x),dy,-dx));n/=np.linalg.norm(n,axis=2,keepdims=True)
 for tag,layer in zip(tags,(rgb,127.5+127.5*n,255*r,255*metal,np.zeros_like(rgb))):
  out[tag][i//4*M:i//4*M+M,i%4*M:i%4*M+M]=np.uint8(np.clip(layer,0,255))
for k,v in out.items():write('Foundry',k,v)
