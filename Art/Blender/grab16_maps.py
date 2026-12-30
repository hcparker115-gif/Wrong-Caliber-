"""Run with system Python. Retain the SV16 bake, including linear data maps and UV bleed."""
import sys
sys.dont_write_bytecode=True
import sv16_maps as sv
import grab16_spec as spec
import numpy as np
from PIL import Image,ImageFont,ImageDraw
import cv2

sv.palette=lambda k:spec.palette
sv.labels.update(spec.names)
sv.wm.palette.update(grind='c5bda9 89 225',number16='296660 152 32')
base=sv.tile

def finish(k,label):
    if k not in ('grind','number16'):return base(k,label)
    c,r,m,n=[a.copy() for a in base(k,'')]
    rng=np.random.default_rng(1616)
    if k=='grind':
        # Long scoring in the direction of the cut. Vary the specular response across each gouge.
        scratch=np.zeros((512,512),'f')
        for _ in range(950):
            x,y=rng.integers(0,512,2)
            cv2.line(scratch,(x,y),(x+int(rng.normal()*3),y-int(rng.uniform(10,200))),float(rng.uniform(-1,1)),1)
        c+=scratch[:,:,None]*39
        r+=scratch*47
        n=sv.fk.sm.normal(scratch*.38)
    else:
        im=Image.new('L',(512,512))
        d=ImageDraw.Draw(im)
        def type_line(txt,y,h,w):
            f=ImageFont.truetype('C:/Windows/Fonts/impact.ttf',210)
            a,b,u,v=f.getbbox(txt)
            glyph=Image.new('L',(u-a,v-b))
            ImageDraw.Draw(glyph).text((-a,-b),txt,font=f,fill=255)
            im.paste(glyph.resize((w,h),Image.Resampling.LANCZOS),((512-w)//2,y))
        type_line('16 L' if key.endswith('JawL') else '16',68,278,385 if key.endswith('JawL') else 294)
        d.rectangle((69,362,443,374),255)
        type_line('B R E A K W A T E R',397,47,373)
        for y in (148,281):d.rectangle((0,y,511,y+7),0)
        ink=np.asarray(im,'f')/255
        ink*=np.clip((c[:,:,1]-57)*.045,0,1)*(rng.random(m.shape)>.031)
        c+=(np.array([203,131,88],'f')*ink[:,:,None])
        if key.endswith('JawL'):c+=(1-ink[:,:,None])*[87,-48,-51]
    return c,r,m,n

sv.tile=finish
if __name__=='__main__':
    for key in spec.names:
        sv.generate(key)
