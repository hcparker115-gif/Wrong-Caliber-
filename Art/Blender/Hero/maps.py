"""Build trim libraries. Local UV 0..1 maps to the 92% inset of each cell."""
from catalog import *
import numpy as np, shutil, itertools
from PIL import Image,ImageFont,ImageDraw
from scipy.ndimage import gaussian_filter
def rgb(h):return np.array(list(bytes.fromhex(h)),dtype='f')
def byte(a):return np.clip(a,0,255).astype('uint8')
def make(n,size):
 face=n in SLOTS['Face']
 fi=SLOTS['Face'].index(n) if face else 0
 quilt='Quilt' in n
 oil='Oilskin' in n
 colors='46594F BD8C32 555A57 795039 292927 51595D AA8042 D2C6A6 433126 913B2C 222629 567677 885339 261F1E 663C30 3D4645'.split()
 colors[12],colors[13],colors[14]=[('90583F','252123','61342C'),('D6A081','853F25','A55B4D'),('AE7051','332622','773E32'),('C68B67','201F21','964D41')][fi]
 m=size//4
 y,x=np.mgrid[0:m,0:m].astype('f')/(m-1)
 u=(x-.04)/.92;v=(.96-y)/.92
 arrays=[np.zeros((size,size,3) if i in (0,1,4) else (size,size),dtype=np.uint8) for i in range(5)]
 rng=np.random.default_rng(420+size+fi)
 def field(k):
  a=rng.standard_normal((k,k)).astype('f')
  return np.asarray(Image.fromarray(a).resize((m,m),Image.Resampling.BICUBIC))
 for i,c in enumerate(colors):
  rough=[.79,.59,.81,.67,.81,.46,.39,.74,.68,.6,.78,.22,.66,.81,.54,.75][i]
  metal=[0,.10,0,0,0,.81,.86,0,0,.11,0,.32,0,0,0,0][i]
  if oil and i==0:rough=.51
  a,b,d,e,f=[field(k) for k in (5,16,52,115,m)]
  cloud=.45*a+.34*b+.26*d+.18*e+.16*f
  dist=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))
  rim=np.exp(-np.maximum(dist,0)*70)
  dirt=np.clip((cloud-.34)*.48,0,.58)
  fray=np.clip((.52+cloud+.18*f)*rim*1.7,0,1)
  cloth=i in (0,2,3,8,10)
  weave=np.sin((x*m+y*m*.5)*2.5)*np.cos(2.7*m*y)
  col=rgb(c)*(1+(.22*cloud+.075*f+.055*weave if cloth else .07*cloud+.026*f)[...,None])
  h=.03*e+.09*d+.055*f
  if cloth:
   h+=.095*weave
   stitch=np.exp(-((dist-.024)/.0045)**2)*((np.cos((u+v)*205)>.0)*.9+.1)
   col+=stitch[...,None]*42;h+=.19*stitch
  if quilt and i==0:
   seam=np.minimum(abs(np.sin((u*9+v*6)*np.pi)),abs(np.sin((u*9-v*6)*np.pi)))
   col*=1-.38*np.exp(-seam[...,None]*5);h+=1.1*(1-np.exp(-seam*3))
  if i in (1,5,6,9):
   scratch=Image.new('L',(m,m));draw=ImageDraw.Draw(scratch)
   for j in range(95):
    sx,sy=rng.uniform(0,m,2);dx,dy=rng.normal(0,m*.022,2)
    draw.line((sx,sy,sx+dx,sy+dy),fill=int(rng.uniform(35,150)),width=1)
   wear=np.maximum(fray,np.array(scratch)/255)
   col=col*(1-wear[...,None])+rgb('A39F93')*wear[...,None]
   metal=metal+(1-metal)*wear;rough=rough-.11*wear;h-=.32*wear
   fray=wear
  else:col+=fray[...,None]*22
  col=col*(1-dirt[...,None])+rgb('302820')*dirt[...,None]
  if i==12:
   z=1555+v*245;w=(u-.5)*np.pi*2;lat=76*np.sin(w)
   def patch(y0,z0,sw,sh):return np.exp(-((abs(lat)-y0)/sw)**2-((z-z0)/sh)**2)*(abs(w)<1.6)
   col=rgb(c)*(1+(.09*cloud+.053*f-.28*patch(33,1673,21,13)+.1*patch(40,1649,20,14)-.14*patch(18,1623,5,13)-.17*patch(0,1590,19,6))[...,None])
   col+=patch(42,1647,20,17)[...,None]*[12,-4,-4]
   if fi in (0,2):
    beard=np.clip((1614-z+abs(lat)*.5+5*e)/22,0,1)*(1-.95*patch(0,1607,29,10))
    col*=1-(beard*((.34 if fi==0 else .64)+.19*f))[...,None]
   col*=1-(.15*patch(15,1635,6,4)+.11*patch(0,1663,12,6)+.15*patch(30,1664,11,3))[...,None]
   h*=.38
  if i==13:
   hair=np.sin(186*u+7*v+1.8*b)+.5*f
   h+=hair*.12;col+=hair[...,None]*8
  if i==15:
   text={'Crossing':'STOP','Relay':'36','Aid':'+','Pass':'TEMP','Scanner':'08','Hopper':'7.62','Boiler':'CREW','Quilt':'STAFF','Oilskin':'DRY'}.get(n.replace('Wide',''),'III')
   bg='913B2C' if text in ('STOP','+') else '98D9F3' if text=='7.62' else '30373D'
   im=Image.new('RGB',(m,m),'#'+bg);draw=ImageDraw.Draw(im)
   ink='#191D1F' if text=='7.62' else '#DECFAF'
   draw.rounded_rectangle((.066*m,.07*m,.934*m,.93*m),radius=.03*m,outline=ink,width=max(2,m//48))
   font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',int(m*.83/max(1,len(text))**.84))
   draw.text((m*.5,m*.5),text,font=font,fill=ink,anchor='mm')
   col=np.array(im)*(1+.11*cloud[...,None])*(1-dirt[...,None]*.6)
  mask=np.zeros((m,m,3),dtype='uint8')
  if i<3:mask[...,i]=byte(255*(1-fray)*(1-dirt))
  dy,dx=np.gradient(h)
  normal=np.stack((-dx,dy,np.ones_like(dx)),2)
  normal/=np.linalg.norm(normal,axis=2)[...,None]
  for dst,src in zip(arrays,(col,128+127*normal,(rough+.052*cloud+.14*dirt)*255,metal*(1-dirt)*255,mask)):
   dst[(i//4)*m:(i//4+1)*m,(i%4)*m:(i%4+1)*m]=byte(src)
 return arrays
cache={}
for n,size in SIZES.items():
 folder=OUT/n;folder.mkdir(parents=True,exist_ok=True)
 key=(size,n.replace('Wide','') if n in SLOTS['Face']+SLOTS['Body']+SLOTS['BodyWide']+['Relay','Hopper','Aid','Pass','Scanner'] or n in ('FP_Quilt','FP_Oilskin') else 'general')
 paths=[folder/f'T_{n}_{suffix}.png' for suffix in ('BaseColor','Normal','Roughness','Metallic','Paint')]
 if key in cache:
  for a,b in zip(cache[key],paths):shutil.copyfile(a,b)
 else:
  for a,b in zip(make(n,size),paths):Image.fromarray(a).save(b,compress_level=2)
  cache[key]=paths
 print(n,flush=True)

import mask
import maps_check
