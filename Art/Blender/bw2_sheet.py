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
if 'inventory' in sys.argv:
    meshes=list(csv.DictReader((art/'Concepts'/'Breakwater20'/'Hull02-kit-inventory.csv').open()))
    for suf in ('','_close'):
        sheet('BW2_Inventory'+suf,[(row['Mesh']+suf,row['Mesh']) for row in meshes],5,260,195)
else:
    sheet('BW2_Review',[('BW2_'+s,v) for s,v in [
        ('E-before','05   /   Corner office'),('E-bow','06   /   The splice'),
        ('E-splice','06   /   Weld and cable trays'),('E-yard','06   /   Delivery'),
        ('F-mouth','07   /   Bigger mouth'),('F-throat','07   /   Centre intake'),
        ('G-edge','08   /   Second lane'),('G-lift','08   /   Bucket return'),
        ('H-silo','09   /   Savings account'),('H-pad','09   /   Courier pad'),
        ('I-crane','10   /   Finders, keepers'),('I-hook','10   /   Suspended block'),
        ('I-bow','10   /   Bow'),('I-stern','10   /   Stern')]],2,640,360)
