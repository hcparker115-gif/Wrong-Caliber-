"""Match atlas with worn enamel, protected dock coding and non-paintable optical glass."""
from pathlib import Path
import sys,json,cv2,numpy as np
import match_maps as m,match_finish as f
cv2.setNumThreads(1)
name,dim,root=sys.argv[1:];size=int(dim)
standard=f.finish
def finish(n,tile,rng,k,kind,group,aspect,w,h):
    coat={'porcelain':(202,189,157),'rescue':(142,55,39)}.get(k)
    a,mask=standard(n,tile,rng,'secondary' if coat else 'lens16' if k.startswith('optic') else k,kind,group,aspect,w,h)
    if coat:
        a[:,:,:3]=np.clip(a[:,:,:3]+mask[:,:,2,None].astype('f')/255*(np.array(coat)-[85,90,87]),0,255)
    if k=='badge16':
        from PIL import Image,ImageDraw,ImageFont
        im=Image.new('L',(256,256));draw=ImageDraw.Draw(im)
        draw.text((128,128),'40',anchor='mm',font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf',170),fill=255)
        draw.rectangle((8,8,247,247),outline=230,width=4)
        t=cv2.resize(np.array(im),(w,h),interpolation=cv2.INTER_AREA)/255
        a,mask=standard(n,tile,rng,'cream',kind,group,aspect,w,h)
        a[:,:,:3]=(a[:,:,:3].astype(float)*(1-.85*t[:,:,None])).astype('uint8');mask[:]=0
    if k in ('lens16','opticBand','opticDark'):
        y,x=np.indices((h,w),dtype='f')+.5
        r=np.hypot(x/w-.5,y/h-.5)*2
        glint=np.exp(-((r-.8)/.078)**2)*np.clip((y/h-.27)*2,0,1)
        a[:,:,:3]=np.clip(np.array({'lens16':[125,124,111],'opticBand':[198,193,168],'opticDark':[60,67,64]}[k])+np.dstack((glint*14,glint*66,glint*60)),0,255)
        a[:,:,3:]=[38,14,128,128,255];mask[:]=0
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
