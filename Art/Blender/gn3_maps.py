"""Match atlas with worn enamel, protected dock coding and non-paintable optical glass."""
from pathlib import Path
import sys,json,cv2,numpy as np
import match_maps as m,match_finish as f
cv2.setNumThreads(1)
name,dim,root=sys.argv[1:];size=int(dim)
standard=f.finish
def finish(n,tile,rng,k,kind,group,aspect,w,h):
    coat={'porcelain':(202,189,157),'rescue':(142,55,39),'ink':(48,57,59)}.get(k)
    if k=='foundry':
        a,mask=standard(n,tile,rng,'copper',kind,group,aspect,w,h)
        grain=cv2.resize(rng.random((max(3,h//18),max(3,w//18))).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)
        y,x=np.indices((h,w),dtype='f')
        rim=np.minimum(y,h-y)/max(1,h)
        tarnish=np.clip((grain-.58)*1.7+.5*np.exp(-rim*11),0,.82)[:,:,None]
        a[:,:,:3]=np.clip(a[:,:,:3]*[.84,.91,.93]*(1-tarnish)+[54,76,66]*tarnish,0,255)
        a[:,:,3]=np.clip(a[:,:,3]+tarnish[:,:,0]*75,0,255)
        mask[:]=0
        return a,mask
    a,mask=standard(n,tile,rng,'brass' if k=='scrap' else 'secondary' if coat else 'lens16' if k.startswith('optic') else k,kind,group,aspect,w,h)
    if coat:
        a[:,:,:3]=np.clip(a[:,:,:3]+mask[:,:,2,None].astype('f')/255*(np.array(coat)-[85,90,87]),0,255)
    if k in ('opticBlue','opticBronze','opticViolet','opticGlass','opticBlack'):
        y,x=np.indices((h,w),dtype='f')+.5
        r=np.hypot(x/w-.5,y/h-.5)*2
        glint=np.exp(-((r-.76)/.057)**2)*np.clip((y/h-.33)*2,0,1)
        color={'opticBlue':[102,224,204],'opticBronze':[238,154,56],'opticViolet':[116,160,213],'opticGlass':[35,54,55],'opticBlack':[21,18,29]}[k]
        a[:,:,:3]=np.clip(np.array(color)+glint[:,:,None]*[45,56,67],0,255)
        a[:,:,3:]=[42,65,128,128,255];mask[:]=0
    if k=='scrap':
        from PIL import Image,ImageDraw
        im=Image.new('RGB',(512,512),(70,43,21));d=ImageDraw.Draw(im)
        for i in range(380):
            x,y=rng.integers(0,512,2);u=rng.uniform(0,6.28);l=rng.uniform(15,85);dx,dy=l*np.cos(u),l*np.sin(u)
            col=np.clip(np.array([164,113,50])+rng.integers(-50,47),12,255)
            for q,c in [(16,(63,43,20)),(13,tuple(col)),(3,tuple(np.clip(col+45,0,255)))]:
                d.line([(x,y+q*.5),(x+dx,y+dy+q*.5)],c,q)
        a[:,:,:3]=cv2.resize(np.array(im),(w,h),interpolation=cv2.INTER_AREA)
        a[:,:,3:5]=[133,192];mask[:]=0
    if k=='fibre':
        y,x=np.indices((h,w),dtype='f')
        a[:,:,:3]=(a[:,:,:3]*(.9+.032*np.cos((y+x)*2.1))[:,:,None]).astype('uint8')
    return a,mask
f.finish=finish
m.bake(name,size,json.load(sys.stdin),root)
folder=Path(root)/name
assert len(list(folder.iterdir()))==6
for p in folder.glob('*.png'):
    a=cv2.imread(str(p),-1)
    assert a.shape[:2]==(size,size) and a.dtype==np.uint8
    if p.stem.endswith('Paint'):
        assert a.shape[2]==3 and (a>0).sum(2).max()<=1 and not any(q in p.read_bytes() for q in (b'iCCP',b'sRGB'))
        if name.endswith('Lens'):assert not a.any()
    if p.stem.endswith('Normal'):assert a[:,:,0].min()>=127
