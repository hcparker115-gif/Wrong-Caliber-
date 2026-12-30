"""Additional trim materials for batch 2. The first batch keeps its exact raster rules."""
import json,math,sys
from pathlib import Path
import cv2,numpy as np
from functools import lru_cache
here=Path(__file__).resolve().parent
extra={'sprout':'74864a 211 0','leaf':'435746 217 0','petal':'b65c44 205 0','berry':'812619 151 20','knurl':'343b40 115 203','drawn':'985b3b 105 216','number16':'294642 152 32','wood':'71533a 182 0','oak0':'78593f 175 0','oak1':'866448 181 0','oak2':'694932 186 0',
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
    if k.startswith('@3:'):
        _,g,i,label=k.split(':');g=int(g);i=int(i)
        def read3(channel):
            a=source(name,channel);size=len(a);step=size/g
            if label in ('brname','view'):
                height=size-size*(g-1)//g
                y=size-height+(height//2)*(label=='view')
                crop=a[y+6:y+height//2-6,12:-12]
            else:
                row,col=divmod(i,g)
                crop=a[round((row+.04)*step):round((row+.96)*step),round((col+.04)*step):round((col+.96)*step)]
            return cv2.resize(crop,(w,h),interpolation=cv2.INTER_AREA)
        return np.dstack([read3(t) for t in ('BaseColor','Roughness','Metallic','Normal')]),np.zeros((h,w,3),np.uint8)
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
    if k=='number16':
        a=np.dstack([cv2.resize(source(name,t)[1536:,:512],(w,h),interpolation=cv2.INTER_AREA)
                     for t in ('BaseColor','Roughness','Metallic','Normal')])
    if k=='knurl' and kind in ('roll','upright'):
        y,x=np.indices((h,w),dtype='f')
        t=x/w if kind=='roll' else y/h
        angle=t*math.tau*48
        a[:,:,:3]=np.clip(a[:,:,:3]*(.94+.14*np.cos(angle)[:,:,None]),0,255)
        axis=5 if kind=='roll' else 6
        a[:,:,axis]=np.clip(a[:,:,axis]+39*np.sin(angle),0,255)
    if k=='drawn':
        y,x=np.indices((h,w),dtype='f')
        marks=np.sin(y*.79+.22*np.cos(x*.13))
        a[:,:,3]=np.clip(a[:,:,3]+12*marks,0,255)
        a[:,:,6]=np.clip(a[:,:,6]+6*marks,0,255)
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
    if name in ('BW_BigWheel','BW_SmallWheel','Cart_Wheel') and kind in ('cap','quarter','roll','upright'):
        # Turned witness lines on the steel rims, continuous mould lines on the tyre.
        y,x=np.indices((h,w),dtype='f')+.5
        if kind in ('cap','quarter'):
            r=np.hypot(x/w-.5,y/h-.5)*2 if kind=='cap' else np.hypot(x/w,1-y/h)
            groove=np.sin(r*math.tau*min(82,w//6))
            if k=='rubber':
                groove+=3*np.exp(-((r-.984)*340)**2)-2*np.exp(-((r-.979)*320)**2)
            if k in ('rubber','steel','patina','iron'):
                a[:,:,:3]=np.clip(a[:,:,:3]*(1+.036*groove[:,:,None]),0,255)
                a[:,:,3]=np.clip(a[:,:,3]+8*groove,0,255)
        elif k=='rubber':
            t=x/w if kind=='upright' else y/h
            tread=np.abs(t-.5)
            cut=sum(np.exp(-((tread-d)*176)**2) for d in (.126,.31,.464))
            a[:,:,:3]=np.clip(a[:,:,:3]*(1-.32*cut[:,:,None]),0,255)
            ax=5 if kind=='upright' else 6
            a[:,:,ax]=np.clip(a[:,:,ax]+46*np.gradient(cut,axis=1 if ax==5 else 0),0,255)
    return a,m
