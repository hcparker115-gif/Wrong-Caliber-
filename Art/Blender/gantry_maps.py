"""Gantry finish pass. Generate semantic atlas tiles from original UV charts."""
import sys,json,cv2,numpy as np,zlib
from pathlib import Path
import match_maps as maps,match_finish as finish
from scenery_maps import normal
cv2.setNumThreads(1)
name,size,stage=sys.argv[1:];size=int(size)
maps.palette['teal']='414638 161 27'
base=finish.finish
def enamel(k,kind,w,h,seed):
    rng=np.random.default_rng(seed)
    y,x=np.indices((h,w),dtype='f')+.5
    u=x/w;v=y/h
    wall=k=='shellcoat'
    inner=k=='innercoat'
    lip=k=='lipcoat'
    plate=k=='blankplate'
    rail=k=='railcoat'
    paint=k=='yellow' or rail or lip
    col=np.array((48,49,44) if inner else (65,70,56) if wall else (131,125,108) if plate else (142,109,56) if lip else (161,120,49),dtype='f')
    edge=np.minimum(y,h-y)
    if kind=='upright':edge=np.minimum(x,w-x)
    if kind=='plane' or plate:edge=np.minimum(edge,np.minimum(x,w-x))
    if kind=='cap':edge=np.maximum(0,.5-np.hypot(u-.5,v-.5))*min(w,h)
    def field(length):
        # Periodic low-frequency variation around the circumference.
        z=rng.normal(0,1,(max(3,int(h/length)),max(4,int(w/length)))).astype('f')
        return cv2.resize(np.tile(z,(1,3)),(3*w,h),interpolation=cv2.INTER_CUBIC)[:,w:2*w]
    grain=rng.normal(0,1,(h,w)).astype('f')
    broad=field(36);fine=field(4)
    grime=np.zeros_like(x);relief=grain*.009
    if wall:
        print('WRAP',name,w,h,flush=True)
        assert w>760 and h>36
        # Rivets sit at 15 + 30n degrees, six cm above and below the centre.
        for j in range(12):
            dx=(u-(j+.5)/12+.5)%1-.5
            for z in (.125,.875):
                grime+=rng.uniform(.13,.49)*np.exp(-((dx*w/5.4)**2+((v-z)*h/4.3)**2))
        for j in range(4):
            dx=((u-j/4+.5)%1-.5)*w
            grime+=rng.uniform(.16,.49)*np.exp(-((dx/17)**4+((v-.5)*h/11)**4))
        for j in range(5):
            dx=((u-rng.random()+.5)%1-.5)*w
            dy=(v-rng.uniform(.2,.8))*h
            bump=(dx/rng.uniform(6,15))**2+((dy+dx*rng.uniform(-.3,.3))/rng.uniform(2.4,6.5))**2
            relief-=rng.uniform(.36,.85)*np.exp(-bump)
            grime+=.15*np.exp(-bump)
    scratches=np.zeros((h,w),np.uint8)
    count=13 if wall else 8 if lip else int(w*h/1800)+2
    for i in range(count):
        x0=rng.integers(0,w);y0=rng.integers(0,h)
        l=int(rng.uniform(4,24 if wall else 14))
        slope=rng.uniform(-.55,.55)
        cv2.line(scratches,(int(x0),int(y0)),(int(x0+l),int(y0+slope*l)),int(rng.uniform(55,188)),1,cv2.LINE_AA)
    sc=scratches.astype('f')/255
    wear=np.clip((1.07-edge/(1.46 if wall else 1.9)+.23*fine+.12*grain+.13*broad)*1.3,0,1)
    wear=np.maximum(wear,sc)
    if inner:wear*=.32
    if lip:wear=np.maximum(wear,np.clip((2.0-edge+.6*fine+.65*broad)*.84,0,1))
    if rail:wear*=.45
    if plate:wear*=.5
    if wall:
        # Short clusters of scuffs beside the service flange. No full-height runs.
        for j in range(6):
            sx=rng.uniform(.03,.97);sy=rng.uniform(.12,.88)
            depth=rng.uniform(.45,1.1);length=rng.uniform(6,18)
            dx=(u-sx)*w;dy=(v-sy)*h+dx*rng.uniform(-.42,.42)
            patch=np.exp(-((dx/length)**2+(dy/depth)**2))
            wear=np.maximum(wear,patch*np.clip(.67+.26*grain,0,1))
        wear=np.maximum(wear,np.clip((fine+.42*grain-2.76)*1.5,0,1)*.66)
        assert (wear>.3).mean()<.1
        assert len({zlib.crc32(section.tobytes()) for section in np.array_split(wear,4,axis=1)})==4
    grime=np.clip(grime+.018*np.maximum(0,-fine),0,.8)
    rgb=col[None,None,:]*(1+.036*broad+.022*fine+.022*grain)[:,:,None]
    rgb=rgb*(1-wear[:,:,None])+np.array([134,128,112])*wear[:,:,None]
    rgb*=1-.72*grime[:,:,None]
    rough=(160 if wall else 145)+6*broad+4*fine+3*grain-37*wear+34*grime
    metal=(26 if wall else 103 if plate else 30)+(182 if wall else 126)*wear
    relief-=.14*wear+.08*sc
    a=np.clip(np.dstack([rgb,rough,metal,normal(relief)])+.5,0,255).astype('uint8')
    m=np.zeros((h,w,3),'uint8')
    if wall or paint:m[:,:,int(paint)]=np.rint(255*(1-wear)*(1-grime)).astype('uint8')
    return a,m
def surface(n,tile,rng,k,kind,group,aspect,w,h):
    if k in ('shellcoat','innercoat','lipcoat','blankplate','railcoat') or n in ('DR_Duct','DR_BigDuct','DR_DuctArmour') and k in ('safety','yellow'):
        seed=zlib.crc32(f'{n}.{k}.{kind}.{group}.{aspect}'.encode())
        a,m=enamel(k,kind,w,h,seed)
    else:a,m=base(n,tile,rng,k,kind,group,aspect,w,h)

    if k in ('grip','rung','vinyl','rope'):
        y,x=np.indices((h,w),dtype='f');edge=np.minimum(y,h-y)
        rubbed=(np.exp(-((x/w-.51)*3.8)**2)*np.exp(-((y/h-.5)*2.1)**2))
        a[:,:,:3]=np.clip(a[:,:,:3]+rubbed[:,:,None]*(18 if k=='rung' else 10),0,255)
        a[:,:,3]=np.clip(a[:,:,3]-rubbed*42,0,255)
        if k!='rung':a[:,:,4]=0
    if k=='lens16':
        a[:,:,:3]=[49,71,74];a[:,:,3:]=[38,0,128,128,255]
    if k=='lamp':a[:,:,3:]=[66,0,128,128,255]
    if k=='dial' and kind=='cap':a=cv2.resize(cv2.rotate(a,cv2.ROTATE_90_CLOCKWISE),(w,h))
    # Preserve 8-bit coverage. Restrict high entropy micro-grain to visible levels.
    for j,step in enumerate((4,4,4,4,5,4,4,2)):
        t=a[:,:,j].astype(np.int16)
        a[:,:,j]=np.minimum(255,((t+step//2)//step)*step)
    return a,m
finish.finish=surface
maps.bake(name,size,json.load(sys.stdin),stage)
for path in (Path(stage)/name).glob('*.png'):
    im=cv2.imread(str(path),-1)
    assert im.shape[:2]==(size,size) and im.dtype==np.uint8
    if path.stem.endswith('Paint'):
        assert im.shape[2]==3 and im.sum(2).max()<=255
        if name.endswith(('_Glass','_Lens')):assert im.max()==0
    assert cv2.imwrite(str(path),im,[cv2.IMWRITE_PNG_COMPRESSION,5])

