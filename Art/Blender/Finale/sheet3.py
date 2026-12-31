from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'Concepts'/'FinaleKit'
paper='#f1e8d9';dark='#17302d';gold='#e6a830';copper='#87442d';fog='#bdd0c6'
W=1190;H=931;K=684;gap=19;pad=42;w=W*3+gap*2+pad*2
pitch=2668
out=Image.new('RGB',(w,2*pitch+102),paper);d=ImageDraw.Draw(out)
def text(x,y,msg,size=36,fill=dark,anchor='lm',face='bahnschrift'):
 f=ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',size)
 d.text((x,y),msg,font=f,fill=fill,anchor=anchor)
def head(y,ref,title,note):
 d.rectangle((0,y,w,y+107),fill=dark)
 text(pad,y+56,ref,60,gold);text(pad+117,y+56,title,54,paper)
 text(w-pad,y+55,note,31,fog,'rm','consola')
def row(y,i,stem,title,num,cap,act):
 x=pad+i*(W+gap)
 d.rectangle((x,y,x+55,y+55),fill=gold)
 text(x+27,y+30,'ABC'[i],41,dark,'mm');text(x+74,y+32,title,44)
 text(x+W-3,y+32,num,30,dark,'rm','consola')
 for j,(tag,h,off) in enumerate([('open',H,72),('foot',K,72+H+69),('stow',K,72+H+69+K+69)]):
  img=Image.open(p/(stem+'_'+tag+'.png')).convert('RGB')
  assert img.width==1240,(stem,tag)
  out.paste(img.resize((W,h),Image.Resampling.LANCZOS),(x,y+off))
  if j==2:
   d.rectangle((x,y+off,x+186,y+off+47),fill=dark)
   text(x+14,y+off+25,'AT REST',28,paper,face='consola')
 text(x,y+72+H+35,cap,33,copper)
 text(x,y+72+H+69+K+35,act,31,dark,face='consola')
head(0,'F4','WRONG CALIBER     /     THE ARGUMENT','PHASE 18     +     JACKS AT 4 m     /     1.80 m CREW')
for i,s in enumerate([
 ('FG_Viaduct','THE VIADUCT','9 HOOPS','Through service only.','FIRED CERAMIC    /    6 cm SETTLING STROKE'),
 ('FG_Concertina','CONCERTINA','5 CASES','Quiet carriage at the rear.','NESTED CASES    /    FOUR 4.14 m STROKES'),
 ('FG_Needle','THE NEEDLE','16 STAYS','Alterations while you wait.','SHEER LEGS    /    56 cm DRAW + 16 cm LIFT')]):row(136,i,*s)
head(pitch,'F6','BREAKWATER 01     /     WALL & CROWN','PHASE 20     +     HULL 03     /     48 × 32 m DECK')
for i,s in enumerate([
 ('FW_Shutters','STORM SHUTTERS','47 SPANS','Close windows before departure.','CORNER RETURN    /    TWIN MOUNT'),
 ('FW_Bandstand','THE BANDSTAND','71 SPANS','Standing room on the upper deck.','UPPER END STATION    /    5.93 m LIFT'),
 ('FW_Harbour','THE HARBOUR','4 ISLANDS','Visitors use the stern entrance.','GATE ISLAND    /    5.60 m SIDESHIFT')]):row(pitch+136,i,*s)
d.rectangle((0,2*pitch,w,2*pitch+102),fill=dark)
text(pad,2*pitch+50,'BATCH 03    /    REIMPORTED FBX    +    HULL 03',31,paper)
text(w-pad,2*pitch+50,'Crew and earlier fittings show scale. The light fields, beam, service loops and stays are drawn separately.',29,paper,'rm')
out.save(p/'batch3.png',compress_level=4)

