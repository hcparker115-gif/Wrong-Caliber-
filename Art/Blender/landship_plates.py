"""Letter the Blender orthographs. System Python + Pillow, no external artwork.
Use the same LANDSHIP_WORK directory as landship.py. Run without arguments
for all four plates, or pass 1 2 3 and/or 0 for the comparison.
"""
import os, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
out=Path(__file__).resolve().parents[1]/'Concepts'/'LandShip'
work=Path(os.environ.get('LANDSHIP_WORK',str(out/'proofs')))
names=['Breakwater','Keel','Highline','Drumhouse']
ink='#102227';text='#fcf3db';gold='#ffb94c';gray='#a4bebf';teal='#6dddd1'
fontdir=Path(os.environ.get('WINDIR',r'C:\Windows'))/'Fonts'
def font(i,size):
    return ImageFont.truetype(str(fontdir/['ARIALNB.TTF','consolab.ttf','arialbd.ttf'][i]),size)
def title(s,x,y,size,color=text,index=0,anchor='lm'):
    d.text((x,y),s,font=font(index,size),fill=color,anchor=anchor)
def start():
    global im,d
    im=Image.new('RGB',(1920,1080),ink)
    d=ImageDraw.Draw(im)
    for j in range(0,1920,48):d.line((j,0,j,1080),'#172d32')
    for j in range(0,1080,48):d.line((0,j,1920,j),'#172d32')
    for j in range(48,1920,192):
        for k in range(48,1080,192):
            d.line((j-4,k,j+4,k),'#335055');d.line((j,k-4,j,k+4),'#335055')
def paste(obj,x,y,blur=12):
    shade=obj.getchannel('A').filter(ImageFilter.GaussianBlur(blur)).point(lambda v:v*.66)
    im.paste((2,10,13),(x+4,y+12,x+obj.width+4,y+obj.height+12),shade)
    im.paste(obj,(x,y),obj.getchannel('A'))
def stamp():
    d.line((50,1018,1870,1018),'#476269',2)
    title('WRONG CALIBER    /    MOBILE WORKS',50,1048,19,gray,1)
    title('BOW   +X     /     Z UP',1870,1048,19,gray,1,'rm')
def call(tag,c,xy,points,col=gold):
    x,y=xy
    f=font(0,28);w=int(f.getlength(c))+80
    d.line(points,'#0b191d',7,joint='curve');d.line(points,col,3,joint='curve')
    u,v=points[0]
    d.ellipse((u-10,v-10,u+10,v+10),ink,col,3);d.ellipse((u-3,v-3,u+3,v+3),col)
    d.rounded_rectangle((x,y,x+w,y+47),4,'#0a191d',col,2)
    d.rectangle((x+2,y+2,x+47,y+45),col)
    title(tag,x+24,y+24,21,ink,1,'mm');title(c,x+61,y+23,28,text)
def cut(i):
    start();name=f'{i}-{names[i].lower()}-cutaway'
    path=work/(name+'.png');obj=Image.open(path).convert('RGBA')
    assert obj.size==(1920,1080),obj.size
    paste(obj,0,0)
    marks={k:(round(x*1920),round((1-y)*1080)) for k,(x,y) in json.loads(path.with_suffix('.json').read_text()).items()}
    title('0%d    /    MACHINE DECK'%i,49,51,22,gold,1)
    title(names[i].upper(),46,111,68)
    title('TOP DECK REMOVED',51,165,20,gray,1)
    title('AMMUNITION ROUTE',1869,48,21,gray,1,'rm')
    call('01',['','Twin scoops','Three scoops','Twin scoops'][i],(1636,757),[marks['SCOOPS'],(1602,780),(1648,780)])
    call('02','Mixed main belt',(1513,162),[marks['MIXED BELT'],(1321,568),(1442,185),(1535,185)])
    call('03','Caliber picker',(901,43),[marks['PICKER'],(1018,340),(1018,75)])
    call('04',['','Cleated rise','Bucket lift','Pocket wheel'][i],(1095,939),[marks['RISER'],(1059,806),(1059,962),(1108,962)],teal)
    call('05','.50 edge belt',(357,902),[marks['EDGE BELT'],(585,845),(585,925),(514,925)],teal)
    call('06','Feed to gun',(752,944),[marks['GUN'],(855,866),(855,961)],teal)
    call('07','Courier hold',(48,294),[marks['COURIER'],(458,465),(320,317),(235,317)])
    stamp();im.save(out/(name+'.png'))
def overview():
    start()
    title('LAND SHIPS',46,50,53);title('01  —  03     /     SCALE COMPARISON',355,54,23,gold,1)
    title('SAME CAMERA    /    SAME SCALE',1867,50,21,gray,1,'rm')
    d.line((48,92,1872,92),'#476269',2)
    d.line((960,115,960,1005),'#385055',2);d.line((50,545,1870,545),'#385055',2)
    for i,k in enumerate(names):
        x=42+936*(i%2);y=101+452*(i//2)
        obj=Image.open(work/(f'{i}-{k.lower()}-scale.png')).convert('RGBA')
        assert obj.width>=1100
        obj=obj.resize((830,467),Image.Resampling.LANCZOS)
        paste(obj,x+32,y-17,9)
        title('0%d'%i,x+12,y+35,26,gray if not i else gold,1)
        title(k.upper(),x+63,y+32,36)
        title(['24 × 16 m deck','Armored hull  /  inclined belts','Open truss  /  bucket lifts','Silo hull  /  pocket wheels'][i],x+14,y+412,23,gray,0)
        if i:
            title('≈ 48 × 33 m',x+878,y+412,21,gray,1,'rm')
    d.line((50,1018,1870,1018),'#476269',2)
    title('WRONG CALIBER    /    MOBILE WORKS',50,1048,19,gray,1)
    title('OPERATING FOOTPRINT EXCLUDES DEPLOYED STAIRS AND RAMP',1870,1048,18,gray,1,'rm')
    im.save(out/'overview.png')
if __name__=='__main__':
    for n in sys.argv[1:] or ['1','2','3','0']:
        if int(n):cut(int(n))
        else:overview()


