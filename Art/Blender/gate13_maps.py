"""Derive the bascule atlases from the shipped R2 v2 textures, preserving every sign pixel."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import shutil, sys

root=Path(__file__).resolve().parents[1]/'Export'
def enamel(surface):
    # Cell 8 was vacated when the two main faces moved to the wide strip in G12.
    x,y=1229,410
    ink='#142833';ivory='#f5dfac';ochre='#e6a936'
    panel=Image.new('RGB',(409,409),ink)
    pen=ImageDraw.Draw(panel)
    pen.rounded_rectangle((22,22,386,386),radius=19,outline=ivory,width=6)
    for yy in (44,332):
        for i in range(10):
            xx=42+i*32
            pen.polygon([(xx,yy+32),(xx+12,yy),(xx+32,yy),(xx+20,yy+32)],fill=ochre)
    for text,size,at,color in [('THE OTHER',63,(204,122),ivory),('11 m',155,(204,234),ochre)]:
        font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf',size)
        pen.text(at,text,fill=color,font=font,anchor='mm')
    arr=np.array(panel,dtype='f')
    wear=np.asarray(surface.crop((x,y,x+409,y+409)),dtype='f')
    arr*=np.clip(1+(wear-151)/265,.81,1.14)[:,:,None]
    arr[wear>204]=[104,73,47]
    return Image.fromarray(np.clip(arr,0,255).astype('uint8'))

def maps(check):
    original=root/'R2_Gate'
    for n in ('R2_Gate_Piers','R2_Gate_Leaf_L','R2_Gate_Leaf_R'):
        dest=root/n
        if not check:dest.mkdir(exist_ok=True)
        for k in ('BaseColor','Roughness','Metallic','Normal'):
            src=original/f'T_R2_Gate_{k}.png'
            out=dest/f'T_{n}_{k}.png'
            edit=k=='BaseColor' and n.endswith(('_L','_R'))
            if not check:
                if edit:
                    with Image.open(src) as im, Image.open(original/'T_R2_Gate_Roughness.png') as wear:
                        im.paste(enamel(wear),(1229,410));im.save(out,compress_level=2)
                else:shutil.copyfile(src,out)
            with Image.open(out) as im,Image.open(src) as ref:
                assert im.size==(2048,2048) and im.mode==ref.mode==('RGB' if k in ('BaseColor','Normal') else 'L')
                if edit:
                    with Image.open(original/'T_R2_Gate_Roughness.png') as wear:ref.paste(enamel(wear),(1229,410))
                assert np.array_equal(np.asarray(im),np.asarray(ref)),out
        print('MAPS OK',n,flush=True)
if __name__=='__main__':maps('--check' in sys.argv)

