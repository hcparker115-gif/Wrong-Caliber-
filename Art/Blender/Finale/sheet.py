"""Lay out the nine unretouched Blender renders. Use the same three letter columns as F1/F2."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json
root=Path(__file__).resolve().parents[2]
proof=root/'Concepts'/'FinaleKit';out=root/'ExportFinale'
ink='#18302e';paper='#f1e8d9';rust='#874328';gold='#e6a830';calm='#9cb3a9'
w=1120;h=920;margin=45;gap=21
width=2*margin+3*w+2*gap
sheet=Image.new('RGB',(width,3392),paper);d=ImageDraw.Draw(sheet)
def label(x,y,s,size,c=ink,face='bahnschrift',anchor='lm'):
 f=ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',size)
 d.text((x,y),s,font=f,fill=c,anchor=anchor)
def banner(top,n,tag,note):
 d.rectangle([0,top,width,top+105],fill=ink)
 label(43,top+55,n,61,gold);label(161,top+55,tag,54,paper)
 label(width-45,top+55,note,34,calm,'consola','rm')
def group(y,items,kind):
 for i,(part,title,number) in enumerate(items):
  x=margin+i*(w+gap)
  if kind!='foot':
   d.rectangle([x,y,x+56,y+56],fill=gold)
   label(x+28,y+31,'ABC'[i],43,ink,'bahnschrift','mm')
   label(x+77,y+30,title.upper(),43)
   label(x+w-2,y+32,number,30,ink,'consola','rm')
   y0=y+73
  else:y0=y
  tile=Image.open(proof/f'{part}_{kind}.png').convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
  sheet.paste(tile,(x,y0))
power=[('FN_TideClock','Tide Clock','5.46 m sweep'),('FN_LongDraw','Long Draw','8.24 m bed'),('FN_DeadWeight','Dead Weight','5.59 m davit')]
source=[('FS_Wheel','The Endless Shift','112 m'),('FS_Hall','Issue Hall','184 × 46 m'),('FS_Plumb','The Plumb','138 m')]
banner(0,'01','WRONG CALIBER    /    OPEN CRADLE','F2     +     PHASE 16     /     1.80 m CREW')
group(128,power,'deck')
banner(1154,'02','THE SOURCE    /    WEST APPROACH','F1     +     1 km     /     LONG LENS')
group(1283,source,'km')
for i,title in enumerate(['BRICKED SERVICE DOOR','LOCKED TURNSTILE','SHORE WINCH']):
 x=margin+i*(w+gap);label(x,2326,'AT THE FOOT     /     '+title,33,rust)
group(2360,source,'foot')
d.rectangle([0,3312,width,3392],fill=ink)
label(45,3353,'BATCH 01     /     FBX BUILD     •     DECK + GROUND DATUM',29,paper,'consola')
label(width-45,3353,'Crew, falling brass and heaps are scale and FX previews.',31,paper,'bahnschrift','rm')
sheet.save(proof/'batch1.png')
