"""System Python texture pass, using the Match Guns semantic trims.
Keep the RGB paint mask unprofiled and lossless. Reduce high-frequency entropy on steel."""
import sys,json,cv2,numpy as np
from pathlib import Path
import match_maps as maps,match_finish as finish
cv2.setNumThreads(1)
name,size,stage=sys.argv[1:];size=int(size)
base=finish.finish
def surface(n,tile,rng,k,kind,group,aspect,w,h):
    a,m=base('Cart_Wheel' if n.startswith('TK_Wheel') else n,tile,rng,k,kind,group,aspect,w,h)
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

