from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'Concepts'/'FinaleKit'
paper='#f1e8d9';dark='#17302d';gold='#e6a830';copper='#87442d';fog='#bdd0c6'
W=1100;H=891;gap=18;pad=40;w=W*3+gap*2+pad*2
out=Image.new('RGB',(w,4348),paper);d=ImageDraw.Draw(out)
def text(x,y,msg,size=36,fill=dark,anchor='lm',face='bahnschrift'):
 f=ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',size)
 d.text((x,y),msg,font=f,fill=fill,anchor=anchor)
def head(y,ref,title,note):
 d.rectangle((0,y,w,y+107),fill=dark)
 text(pad,y+56,ref,60,gold);text(pad+117,y+56,title,54,paper)
 text(w-pad,y+55,note,32,fog,'rm','consola')
def row(y,i,stem,a,b,title,num,cap):
 x=pad+i*(W+gap)
 d.rectangle((x,y,x+55,y+55),fill=gold)
 text(x+27,y+30,'ABC'[i],41,dark,'mm');text(x+74,y+32,title,44)
 text(x+W-3,y+32,num,28,dark,'rm','consola')
 for j,v in enumerate((a,b)):
  img=Image.open(p/(stem+'_'+v+'.png')).convert('RGB')
  out.paste(img.resize((W,H),Image.Resampling.LANCZOS),(x,y+72+j*(H+77)))
 text(x,y+72+H+38,cap,32,copper)
head(0,'F3','WRONG CALIBER     /     THE EDGE LANE','PHASE 17   +   100 cm PITCH   /   1.80 m CREW')
for i,(stem,title,cap) in enumerate([('Weir','THE WEIR','CERAMIC CHANNELS    /    SIDE PICKUP'),('Rack','THE HAT RACK','SUSPENDED BASES    /    DROP SHOE'),('Board','THE SWITCHBOARD','SHELF TRANSFER    /    RECEIVER TRAY')]):
 row(137,i,'FL_'+stem,'run','pick',title,'3 LINES   •   RIGHT TURN',cap)
head(2114,'F5','LIFT PODS     /     BETWEEN THE TRACKS','PHASE 19   +   FULL LIFT ABOVE   /   SEATED BELOW')
for i,(stem,title,travel,cap) in enumerate([('Churn','MILK CHURN','65 cm','THREE SKIRTS    /    20, 40 AND 65 cm'),('Jack','THE JACK','45 cm','CROSSED ARMS    /    SLIDING TRUNNIONS'),('Bag','POST BAG','49.5 cm','SEWN BLADDER    /    AXIAL COMPRESSION')]):
 row(2250,i,'FP_'+stem,'lift','rest',title,travel+'   •   HEAVE',cap)
d.rectangle((0,4228,w,4348),fill=dark)
text(pad,4288,'BATCH 02    /    REIMPORTED FBX    •    HULL 03',32,paper)
text(w-pad,4288,'Crew, ammunition, flexible lines, light pools and test beam are display only.',30,paper,'rm')
out.save(p/'batch2.png')
