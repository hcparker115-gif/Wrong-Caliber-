"""Build contact sheets from Cycles renders without altering the originals."""
from pathlib import Path
from PIL import Image,ImageDraw
import sys,csv
art=Path(__file__).resolve().parents[1];root=art/'Renders'
def sheet(name,rows,cols,w,h):
    page=Image.new('RGB',(cols*w,((len(rows)+cols-1)//cols)*(h+25)),(28,32,34));d=ImageDraw.Draw(page)
    for i,(file,label) in enumerate(rows):
        x=i%cols*w;y=i//cols*(h+25)
        with Image.open(root/(file+'.jpg')) as im:
            page.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        d.text((x+9,y+h+5),label,fill=(242,218,154))
    page.save(root/(name+'.jpg'),quality=96)
sheet('BW3_Comparison',[('BW3_before','10   /   Finders, keepers'),('BW3_bow','11   /   Outriggers')],2,960,540)
sheet('BW3_Review',[('BW3_'+k,v) for k,v in [
    ('before','10   /   Before the refit'),('bow','11   /   Outriggers'),
    ('stern','11   /   Stern and boarding gate'),('side','11   /   Running gear'),
    ('walk','11   /   Outer walk'),('cheek','11   /   Reclaimed quay'),
    ('strip','11   /   Lifted shops'),('plot','11   /   Twist locks'),
    ('yard','11   /   Four deliveries'),('tip','11   /   Salvage crane')]],2,640,360)
