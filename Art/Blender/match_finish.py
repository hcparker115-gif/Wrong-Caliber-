"""Additional trim materials for batch 2. The first batch keeps its exact raster rules."""
import json,math,sys
from pathlib import Path
import cv2,numpy as np
from functools import lru_cache
here=Path(__file__).resolve().parent
extra={'wood':'71533a 182 0','oak0':'78593f 175 0','oak1':'866448 181 0','oak2':'694932 186 0',
       'walnut':'4e3728 153 0','rope':'89765a 210 0','vinyl':'443e36 165 0','duct':'878275 148 45',
       'cork':'947049 220 0','card':'b2926b 214 0','paper':'cfc5a6 216 0','olive':'535640 163 16',
       'company':'984f40 150 25','ivory':'cec29e 157 22','cone':'bb5c2d 181 0','blue':'394d5b 162 22',
       'grip':'343738 187 4','rung':'83857e 113 219','fixed':'555a57 155 26','fibre':'916949 181 0'}
@lru_cache(None)
def source(name,key):
    a=cv2.imread(str(here.parent/'Export'/name/f'T_{name}_{key}.png'),cv2.IMREAD_UNCHANGED)
    return cv2.cvtColor(a,cv2.COLOR_BGR2RGB) if a.ndim==3 else a
def artwork(name,k,w,h):
    # Reuse the original illustrations, rota, labels and landing stencil from
    # their semantic source tile. Preserve UV orientation and the 4% inset.
    if name.startswith('Dress_'):
        keys=json.loads((here/'dress_inventory.json').read_text())[name[6:]]['tiles']
    else:
        from world_maps import keys as wk
        keys=wk[name]
    n=math.ceil(math.sqrt(len(keys)));i,j=divmod(keys.index(k),n)
    def read(tag):
        a=source(name,tag);step=len(a)/n
        return cv2.resize(a[round((i+.04)*step):round((i+.96)*step),round((j+.04)*step):round((j+.96)*step)],(w,h),interpolation=cv2.INTER_AREA)
    return np.dstack([read(t) for t in ('BaseColor','Roughness','Metallic','Normal')]),np.zeros((h,w,3),np.uint8)
def finish(name,tile,rng,k,kind,group,aspect,w,h):
    k=k.split('#')[0]
    if k.startswith('@') or k in ('landing','bin'):return artwork(name,k,w,h)
    a,m=tile(rng,k,kind,group,aspect,w,h,True)
    if k in ('wood','oak0','oak1','oak2','walnut','fibre'):
        y,x=np.indices((h,w),dtype='f')
        grain=np.sin(.74*y+.9*np.sin(x*.028+y*.14)+.004*x)
        g=cv2.resize(rng.standard_normal((h,max(2,w//47)),dtype='f'),(w,h))
        a[:,:,:3]=np.clip(a[:,:,:3]*(1+.082*g+.038*grain)[:,:,None],0,255)
        a[:,:,4]=0;a[:,:,6]=np.clip(a[:,:,6]+7*grain+4*g,0,255)
    if k in ('cone','rope','vinyl','grip','paper','card','cork','duct'):a[:,:,4]=0
    if k=='rung' and kind in ('roll','upright'):
        y,x=np.indices((h,w),dtype='f')
        t=x/w if kind=='upright' else y/h
        angle=y/h if kind=='upright' else x/w
        cuts=min(84,max(w,h)//4)
        phase=t*math.tau*cuts
        groove=np.cos(phase)*np.cos(angle*math.tau*12)
        a[:,:,:3]=np.clip(a[:,:,:3]*(.96+.042*groove[:,:,None]),0,255)
        axis=5 if kind=='upright' else 6
        a[:,:,axis]=np.clip(a[:,:,axis]+8*np.sin(phase)*np.cos(angle*math.tau*12),0,255)
    if k=='grip':
        y,x=np.indices((h,w),dtype='f')
        ribs=np.sin(x/w*math.tau*min(w//5,54))
        a[:,:,:3]=np.clip(a[:,:,:3]*(.94+.055*ribs[:,:,None]),0,255)
        a[:,:,5]=np.clip(a[:,:,5]+9*ribs,0,255)
    return a,m
