"""Run in system Python. Reuse the 14/15 enamel and worn metal bake, one 2k atlas per FBX."""
from up15_maps import *
from sv16_spec import *
from functools import lru_cache
import zlib
wm.palette.update(olive16='868655 146 29',works16='23817a 149 33',oxide16='b84b2e 147 21',lens16='3ab7c3 51 120')
r.boards['badge16']=('7.62','#98d9f3','#152b36','impact')
@lru_cache(None)
def stamp(k):
    # Bright and dark fields retain their value contrast when desaturated. Height is in the normal map.
    a=Image.new('L',(512,512));p=ImageDraw.Draw(a)
    if k=='Queue':
        for i in (-1,0,1):
            x=256+120*i;p.polygon([(x-80,421),(x-8,421),(x+80,91),(x+8,91)],255)
    elif k=='Punch':p.polygon([(87,66),(437,256),(87,446)],255)
    else:p.ellipse((64,64,448,448),outline=255,width=86)
    fg=(12,20,20) if k=='Signal' else (255,251,228)
    bg=dict(Queue=(180,37,13),Punch=(18,56,147),Signal=(255,245,207))[k]
    height=np.asarray(a,'f')/255
    col=np.where(height[:,:,None]>0,fg,bg).astype('f')
    if k=='Signal':cv2.rectangle(col,(18,18),(493,493),(0,136,131),30)
    rough=np.full_like(height,145);metal=rough*.06
    return col,rough,metal,fk.sm.normal(cv2.GaussianBlur(height,(9,9),2)*5)
@lru_cache(None)
def tile(k,label):
    if k in marks.values():return stamp(k)
    if k=='name16':r.boards[k]=(label,navy,ivory,'impact')
    return wm.swatch(k,512,zlib.crc32(('sv16'+k+label).encode()))
def generate(k):
    name='SV_'+k
    path=wm.ROOT/'Export'/name;path.mkdir(exist_ok=True)
    ks=palette(k)
    label=titles[cell(k)].upper() if k.startswith('762_') else labels.get(k,'B.W.')
    cells=[tile(t,label if t=='name16' else '') for t in ks]
    for idx,channel in enumerate(('BaseColor','Roughness','Metallic','Normal')):
        a=np.vstack([np.hstack([np.clip(u[idx]+.5,0,255).astype('uint8') for u in cells[j:j+4]]) for j in range(0,16,4)])
        if a.ndim==3:a=cv2.cvtColor(a,cv2.COLOR_RGB2BGR)
        assert cv2.imwrite(str(path/f'T_{name}_{channel}.png'),a,[cv2.IMWRITE_PNG_COMPRESSION,1])
    scenery_audit.maps(name)
if __name__=='__main__':
    for k in models if 'all' in sys.argv else sys.argv[1:]:generate(k)
