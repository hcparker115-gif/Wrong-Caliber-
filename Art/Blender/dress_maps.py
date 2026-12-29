"""Offline atlas baker. Uses the Windows fonts on the build machine, no external artwork."""
import cv2, numpy as np, math, zlib, sys, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
here=Path(__file__).resolve().parent
out=here.parent/'Export'
book=json.loads((here/'dress_inventory.json').read_text())
palette={
'green':'405b55 161 19','olive':'626440 168 16','steel':'646563 135 190','black':'232422 182 10',
'silver':'a8a6a0 102 232','red':'872f22 153 19','scarlet':'af432e 148 17','grey':'727878 157 118',
'blue':'366578 133 14','gun':'313739 121 208','brass':'cf994b 118 231','ochre':'d39a29 156 16',
'orange':'d95c22 163 0','cream':'e3dac0 133 1','rust':'79452a 201 69','walnut':'724629 160 0',
'oak0':'aa855a 190 0','oak1':'927049 203 0','oak2':'b69a6c 196 0','rope':'ac8955 199 0',
'canvas':'466e68 200 0','vinyl':'57573f 137 0','duct':'878776 128 9','paper':'d7ccac 213 0',
'cork':'8d5c37 231 0','card':'a78051 225 0','ivory':'d0c6a8 215 0','oil':'36332c 58 5','stain':'4d4334 126 0'}
ink='#22251f';paper='#e0d8ba';verm='#a23824';dark='#273c35';gold='#eab443'
def graphics(k):
    # Work in physical proportions, then resample to the UV swatch.
    aspect={'safe':1.30,'memo':.73,'rota':.71,'lost':.88,'official':7.11,'power':6.88,'repair':6.71,'break':14.5,'jack':3.75,'crate':5,'lot':6.57,'waste':1.64,'tag':2.1,'dial':2.33,'tab':3.46,'empty':2.71}[k]
    h=650;w=round(h*aspect)
    bg,fg={'safe':(gold,ink),'official':(dark,paper),'repair':(ink,paper),'empty':('#626440','#dcc581'),'power':(ink,gold),'jack':('#a23824',paper),'break':(dark,paper),'waste':(paper,dark),'tag':(paper,verm),'crate':('#927049',ink),'lot':('#b69a6c',ink),'dial':(ink,gold)}.get(k,(paper,ink))
    im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
    def label(s,y,sz,width=.85,col=fg,font='ARIALNB.TTF'):
        ft=ImageFont.truetype('C:/Windows/Fonts/'+font,round(h*sz))
        x0,y0,x1,y1=d.textbbox((0,0),s,font=ft);sp=Image.new('L',(x1-x0+6,y1-y0+6));ImageDraw.Draw(sp).text((3-x0,3-y0),s,255,font=ft)
        sp=sp.resize((round(w*width),sp.height),Image.Resampling.LANCZOS)
        im.paste(col,((w-sp.width)//2,round(y*h-sp.height/2),(w-sp.width)//2+sp.width,round(y*h-sp.height/2)+sp.height),sp)
    def line(y,c=fg,t=6):d.line((w*.07,h*y,w*.93,h*y),fill=c,width=t)
    if k=='safe':
        d.rounded_rectangle((12,12,w-12,h-12),22,outline=ink,width=13)
        d.rectangle((34,34,w-34,172),fill=ink)
        label('YARD SAFETY',.16,.18,.77,gold,'impact.ttf')
        label('REPORT ALL',.39,.195,.69);label('NEAR MISSES',.595,.19,.8)
        line(.73);label('HITS ARE LOGGED AUTOMATICALLY',.835,.087,.84)
    elif k in ['memo','rota','lost']:
        title,rows,serial={'memo':('INDUCTION',['A SECOND','EMPLOYEE','IS REQUIRED'],'09  /  PERSONNEL'),'rota':('SHIFT ENDS',['WHEN YOUR','RELIEF','ARRIVES'],'09  /  ROSTER'),'lost':('MISSING',['ONE','RELIEF','OFFICER'],'09  /  STAFFING')}[k]
        label(serial,.083,.045,.76,dark,'consolab.ttf');line(.13,dark,4)
        label(title,.222,.109,.81,verm,'impact.ttf');line(.30)
        for j,s in enumerate(rows):label(s,.407+j*.158,.119,min(.84,len(s)*.091))
        line(.813);label('DEPOT 9    /    FILE COPY',.878,.046,.77,dark,'consolab.ttf')
    elif k=='dial':
        for i in range(24):
            x=w*(.06+.038*i);d.line((x,78,x,260 if i%5 else 354),gold,13)
        label('  88    96    104    FM',.76,.22)
        d.line((w*.62,51,w*.62,509),verm,29)
    else:
        text={'official':'DEPOT 9    /    STAFF NOTICES','repair':'09     /     REPAIRS PENDING','power':'AUXILIARY    •    3.0 kVA','break':'BREAKS    SUBJECT TO STAFFING','jack':'SWL   2  000   kg','crate':'RETURN   •   EMPTY     ↑↑','lot':'D9    /    SALVAGE    037','waste':'FILES','empty':'EMPTY','tab':'09  /  B','tag':'ON HOLD'}[k]
        label(text,.5,.73 if k in ('crate','lot','empty','waste') else .66,.85,fg,'impact.ttf' if k in ['official','empty','waste','crate','lot'] else 'arialbd.ttf')
        if k not in ('crate','lot','empty'):d.rectangle((w*.023,27,w*.977,h-28),outline=fg,width=12)
        elif k=='crate':
            for i in range(6):d.line((0,78+i*95,w,69+i*95),bg,width=9)
    return np.asarray(im).astype('float32')
def bake(k,n,seed,name):
    rng=np.random.default_rng(seed)
    text=k.startswith('@');wood=k.startswith('oak') or k=='walnut'
    s=min(n,640 if text else 512 if wood or k in ('canvas','oil','vinyl') else 448)
    def field(x,y=None):
        return cv2.resize(rng.standard_normal((y or x,x)).astype('float32'),(s,s),interpolation=cv2.INTER_CUBIC)
    y,x=np.mgrid[:s,:s].astype('float32')/s
    big=field(5);mid=field(18);fine=field(83);grain=field(s)
    edge=np.minimum.reduce([x,y,1-x,1-y])-.04
    edge=np.exp(-np.maximum(edge,0)*33)
    if text:
        base=cv2.resize(graphics(k[1:]),(s,s),interpolation=cv2.INTER_AREA)
        rough=186;metal=0
    else:
        h,r,m=palette[k].split();rough=int(r);metal=int(m)
        base=np.array(list(bytes.fromhex(h)),np.float32)
    soft=wood or k in ['canvas','vinyl','card','paper','rope','cork']
    streak=field(57,4)
    shade=big*.066+mid*.054+fine*.045+grain*.026+streak*.042-edge*.18-.056
    bump=mid*.2+fine*.15+grain*.065
    if wood or k in ['@crate','@lot']:
        ring=np.sin(y*328+big*2+np.sin(x*13)*1.5+np.sin(y*57)*4)
        fiber=field(6,195)+.43*field(15,99)
        shade+=fiber*.14+ring*.091-.07
        bump+=fiber*.44+ring*.19
    if k=='canvas' or k=='vinyl':
        weave=np.sin(x*602)*np.sin(y*602);shade+=weave*.055;bump+=weave*.14
    if k=='cork':shade+=grain*.18
    if k=='oil':shade+=mid*.08+big*.09
    if text:shade*=.48
    if k in ['@lot','@crate']:shade-=.15
    chips=np.clip((.58*mid+.55*fine+.28*grain+edge*1.31+big*.26-1.81)*3,0,1)
    scrape=np.zeros_like(x)
    for i in range(144):
        u,v=rng.integers(0,s,2);dx=int(rng.normal()*s*.055)
        cv2.line(scrape,(int(u),int(v)),(int(u+dx),int(v+dx*.4+rng.normal()*2)),float(rng.uniform(.14,.86)),1)
    chips=np.maximum(chips,scrape)
    if soft or text or k in ('oil','stain','black','brass'):chips*=.29
    rgb=base*(1+shade[:,:,None]);loss=np.array([135,111,86],np.float32) if soft else np.array([120,108,92],np.float32)
    if not text and not soft and k not in ('oil','stain','black','brass','ivory','orange','cream'):
        rust=np.clip((.65*mid+.35*fine+edge*.84+big*.36-1.34)*1.9,0,1)
        rgb+=(np.array([91,48,22],np.float32)-rgb)*rust[:,:,None]*.8
        loss=np.where((fine>.29)[:,:,None],np.array([158,147,128],np.float32),np.array([73,57,43],np.float32))
    if name=='Paint':
        chips=np.maximum(chips,np.clip((mid*.53+grain*.6+big*.4-.8)*4,0,1))
        loss=np.array([120,112,97]);rough=219;metal=0
    rgb=rgb+(loss-rgb)*chips[:,:,None]
    rgb=np.round(rgb/5)*5
    r=np.round((rough+big*9+mid*6+chips*21)/8)*8
    m=metal+(150-metal)*chips if not soft and not text and metal>8 else np.zeros_like(x)+metal
    bump-=chips*.6
    if text:bump*=.38
    if name=='Paint':bump+=grain*.23
    dy,dx=np.gradient(bump);nx=np.round(-dx*4)*4;ny=np.round(dy*4)*4
    norm=np.stack([128+nx,128+ny,128+np.sqrt(np.maximum(0,127**2-nx**2-ny**2))],axis=2)
    return [cv2.resize(np.clip(a,0,255).astype(np.uint8),(n,n),interpolation=cv2.INTER_NEAREST) for a in (rgb,r,m,norm)]
def run(name):
    data=book[name];n=data['size'];tiles=data['tiles'];g=math.ceil(math.sqrt(len(tiles)))
    maps=[np.zeros((n,n,3) if j in (0,3) else (n,n),np.uint8) for j in range(4)]
    maps[-1][:]=[128,128,255]
    for i,k in enumerate(tiles):
        x=i%g*n//g;y=i//g*n//g;t=math.ceil(n/g)
        for buf,tile in zip(maps,bake(k,t,zlib.crc32((name+k).encode()),name)):
            area=buf[y:y+t,x:x+t];area[:]=tile[:area.shape[0],:area.shape[1]]
    a='Dress_'+name
    for suf,buf in zip(['BaseColor','Roughness','Metallic','Normal'],maps):
        path=out/a/('T_'+a+'_'+suf+'.png')
        if buf.ndim==3:buf=buf[:,:,::-1]
        assert cv2.imwrite(str(path),buf,[cv2.IMWRITE_PNG_COMPRESSION,6])
        assert np.array_equal(cv2.imread(str(path),cv2.IMREAD_UNCHANGED),buf)
    print(a,round(sum(x.stat().st_size for x in (out/a).glob('*.png'))/1e6,2),flush=True)
if __name__=='__main__':
    for k in sys.argv[1:] or book:run(k)
    total=sum(x.stat().st_size for x in out.glob('Dress_*/*.png'))
    print('Compressed maps MB',total/1e6);assert total<90000000

