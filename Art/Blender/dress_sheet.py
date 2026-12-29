"""Typeset the Blender inspection tiles. Keep only the contact sheet by default."""
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
here=Path(__file__).resolve().parent
folder=here.parent/'Renders'
book=json.loads((here/'dress_inventory.json').read_text())
names=['Bench','Chest','Generator','Jack','Crates','Broken','Cans','Tarp','Board','Sign','Tea','Chair','Sweep','Bin','Cone','Coil','Brass','Drain','Spill','Paint']
def font(f,n):return ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',n)
black='#202a29';paper='#e5e0d3';accent='#e5a745'
im=Image.new('RGB',(2240,2330),black);d=ImageDraw.Draw(im)
d.rectangle((35,32,52,98),fill=accent);d.text((76,24),'DEPOT 9    /    YARD STORES',font=font('impact',62),fill=paper)
d.text((2200,62),'WRONG CALIBER     /     20 PARTS     /     LOCAL SCALE PER VIEW',anchor='rm',font=font('consolab',25),fill=paper)
for i,k in enumerate(names):
    x=35+(i%4)*545;y=138+(i//4)*435
    f=folder/('dress_tile_'+k+'.jpg')
    tile=Image.open(f).convert('RGB').resize((532,372),Image.Resampling.LANCZOS);im.paste(tile,(x,y))
    d.text((x+3,y+395),f'{i+1:02}',fill=accent,font=font('consolab',22),anchor='lm')
    d.text((x+44,y+394),'Dress_'+k,fill=paper,font=font('arialbd',23),anchor='lm')
    a=book[k];d.text((x+526,y+395),f"{a['tris']:,} TRI   /   {a['size']}",font=font('consola',19),anchor='rm',fill='#cbcfc5')
im.save(folder/'dress_parts.jpg',quality=94,subsampling=0)
if '--clean' in sys.argv:
    for k in names:(folder/('dress_tile_'+k+'.jpg')).unlink()

