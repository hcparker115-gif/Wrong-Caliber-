"""Section B. Run python world_maps.py <names> before the corresponding Blender passes.
Swatches match dress.py's local projection with 4% bleed. All noise and marks generated here.
"""
from pathlib import Path
import sys, math, zlib
ROOT=Path(__file__).resolve().parents[1]
keys={}
def spec(names,materials):
    for n in names.split(): keys[n]=materials.split()
spec('Courier_Skiff','iron rubber silver teal cream yellow rust glass red')
spec('Courier_Fan','iron rubber silver cream yellow')
spec('Courier_Skiff_Lens Beacon_Lens Parts_Crate_Lens Fuel_Pump_Lens','lamp')
spec('Courier_Bin','iron silver yellow teal cream rubber bin')
spec('City_Pad','iron rubber silver yellow cream lamp stripe landing')
spec('Fuel_Drum','red iron silver cream rubber fuel')
spec('Beacon','red cream iron silver rubber yellow')
spec('Fuel_Pump','red iron silver cream glass rubber yellow meter diesel')
spec('Parts_Crate','iron silver teal yellow rubber brass red salvage')
spec('Baths','con ash spall brick iron rust silver glass teal cream tile blue baths rubber yellow dark')
spec('Ruin_A Ruin_B Ruin_C','con ash spall brick iron rust silver glass teal cream plaster red dark soot wood buff')
spec('Overpass','con ash spall iron rust silver yellow cream tar')
spec('Bus_Wreck','con iron rust silver glass teal cream red rubber yellow route dark seat ash blue black')
spec('Water_Tower','iron rust silver teal cream red dark white tank')
def size(n):return 4096 if n.startswith(('Baths','Ruin_')) else 2048
palette={
'iron':'444849 146 153','rubber':'1f2021 205 1','silver':'a5a299 104 213','teal':'33736e 151 30',
'cream':'dfd5b9 161 9','yellow':'e4a027 144 14','rust':'804226 210 53','glass':'294049 60 151',
'red':'b93020 138 21','lamp':'ffce70 52 2','brass':'da9d48 100 212','con':'a39b89 221 0',
'ash':'777469 232 0','spall':'b2a897 223 0','brick':'95583b 224 1','tile':'58a3a9 109 4',
'blue':'21445b 162 8','dark':'363331 214 0','soot':'514740 233 0','plaster':'d0bda0 208 0',
'wood':'876443 192 0','buff':'b28459 216 0','tar':'474543 225 0','seat':'735143 175 2',
'white':'ebe4d2 162 12','black':'191917 163 64'}
def graphic(k,n):
    from PIL import Image,ImageDraw,ImageFont
    bg,fg,txt={'bin':('#353731','#eee0b5','BULK   /   02'),'fuel':('#eee1c5','#922919','FUEL'),
    'diesel':('#982d1f','#eedfb9','DIESEL'),'route':('#312f29','#e1c99a','09    MUNICIPAL BATHS'),
    'salvage':('#d1ad62','#302e28','SALVAGE'),'baths':('#225559','#efe4c3','NO. 9  MUNICIPAL BATHS'),
    'tank':('#dbcba9','#3d5650','09'),'meter':('#c8bfa6','#2b2a26','LITRES'),
    'stripe':('#272827','#e9a326',''),'landing':('#525455','#eabd4d','')}[k]
    im=Image.new('RGB',(n,n),bg);d=ImageDraw.Draw(im)
    def text(t,y,h,w,c):
        f=ImageFont.truetype('C:/Windows/Fonts/impact.ttf',256)
        a,b,e,g=f.getbbox(t);m=Image.new('L',(e-a+4,g-b+4));ImageDraw.Draw(m).text((2-a,2-b),t,255,font=f)
        m=m.resize((int(n*w),int(n*h)),Image.Resampling.LANCZOS)
        im.paste(c,((n-m.width)//2,int(n*y-m.height/2),(n+m.width)//2,int(n*y-m.height/2)+m.height),m)
    if k=='stripe':
        for i in range(-2,9):
            x=i*n/6;d.polygon([(x,0),(x+n/12,0),(x-n/32,n),(x-n/32-n/12,n)],fg)
    elif k=='landing':
        for i in range(8):
            d.arc((n*.16,n*.16,n*.84,n*.84),i*45+4,i*45+41,fg,max(2,n//36))
        for i in (-1,1):
            x=n*(.5+i*.117);d.rectangle((x-n*.032,n*.31,x+n*.032,n*.69),'#d9d1b8')
        d.rectangle((n*.38,n*.467,n*.62,n*.533),'#d9d1b8')
    else:
        d.rectangle((n*.062,n*.077,n*.938,n*.923),outline=fg,width=max(2,n//120))
        if k=='meter':
            d.rectangle((n*.115,n*.16,n*.885,n*.59),fg);text('0 3 7 6 1',.38,.27,.65,bg);text(txt,.75,.14,.37,fg)
        else:text(txt,.504,.52 if k!='baths' else .6,.79,fg)
    return np.asarray(im,dtype=np.float32)
def swatch(k,n,seed):
    rng=np.random.default_rng(seed);sm.setseed(seed)
    def F(x,y=None):return sm.noise(n,x,y)
    y,x=np.indices((n,n),np.float32)/n
    broad=F(5);mid=F(23);fine=F(104);grit=F(n);rain=F(84,5)
    edge=np.exp(-np.maximum(0,np.minimum.reduce([x,y,1-x,1-y])-.04)*43)
    stone=k in ('con','spall','ash','plaster','soot','dark','tar','buff','brick')
    soft=k in ('lamp','glass','rubber','black','seat')
    if k in palette:
        col,r,m=palette[k].split();base=np.array(list(bytes.fromhex(col)),np.float32);r=int(r);m=int(m)
    else:base=graphic(k,n);r=162;m=14
    tone=.075*broad+.069*mid+.047*fine+.04*grit+.061*rain-.15*edge-.045
    h=.28*mid+.20*fine+.085*grit
    chips=sm.clip((.51*mid+.49*fine+.28*grit+.29*broad+edge*1.28-1.62)*3.7)
    if stone:
        pits=sm.clip((-grit*.7-fine*.6-1.3)*1.7)
        leak=sm.clip((rain*.9+F(20,3)*.8+broad*.5-1.05)*.52)
        tone+=.045*grit-.29*pits-.29*leak;h+=grit*.21-pits*.56
        if k=='spall' or k=='plaster':
            loss=sm.clip((mid*.42+fine*.32+broad*.7+edge*1.5-.88)*4)
            tone-=loss*.39;h-=loss*2.3
        if k=='brick':
            Y=(y-.04)*16/.92;X=(x-.04)*6/.92+.5*(np.floor(Y)%2)
            joint=sm.clip((.054-np.minimum(np.abs(X-np.rint(X))*2.6,np.abs(Y-np.rint(Y)))+.01*fine)*38)
            tone+=.14*np.sin(np.floor(X)*42+np.floor(Y)*12);base=sm.mix(np.broadcast_to(base,(n,n,3)),(158,142,118),joint)
            h-=joint*1.85
        chips*=.22
    else:
        scratch=np.zeros_like(x)
        for i in range(n//3):
            u,v=map(int,rng.integers(0,n,2));l=int(rng.normal()*n*.073)
            cv2.line(scratch,(u,v),(u+l,v+int(l*.27+rng.normal()*4)),float(rng.uniform(.25,.9)),1)
        chips=np.maximum(chips,scratch)
        if k=='tile':
            U=(x-.04)*20/.92;V=(y-.04)*12/.92
            grout=sm.clip((.046-np.minimum(abs(U-np.rint(U)),abs(V-np.rint(V))))*42)
            base=sm.mix(np.broadcast_to(base,(n,n,3)),(198,190,166),grout)
            tone+=np.sin(np.floor(U)*44+np.floor(V)*12)*.122;h-=grout*1.72
        if k in ('landing','stripe','route'): chips=np.maximum(chips,sm.clip((mid*.42+fine*.49+.47*grit+.3*broad-.64)*3))
        if k=='wood':tone+=F(5,192)*.16
    if soft:tone*=.55;chips*=.07;h*=.25
    if k=='lamp':tone*=.15
    rgb=base*(1+tone[:,:,None])
    if not (stone or soft or k in ('tile','brass')):
        rust=sm.clip((mid*.5+fine*.35+broad*.37+.99*edge-1.14)*2.3)
        rgb=sm.mix(rgb,(93,48,24),rust*.82)
    worn=np.where((fine>.4)[:,:,None],np.array([164,156,136],np.float32),np.array([70,59,48],np.float32))
    rgb=sm.mix(rgb,worn,chips);h-=chips*.63
    rough=r+mid*8+broad*9+fine*6+chips*21
    metal=m+(148-m)*chips if not (stone or soft) else np.full_like(x,m)
    return rgb,rough,metal,sm.normal(h)
def bake(name):
    n=size(name);ks=keys[name];g=math.ceil(math.sqrt(len(ks)));s=math.ceil(n/g)
    arrays=[np.zeros((n,n,3) if i in (0,3) else (n,n),np.uint8) for i in range(4)];arrays[-1][:]=(128,128,255)
    for i,k in enumerate(ks):
        x=i%g*n//g;y=i//g*n//g
        for a,v in zip(arrays,swatch(k,s,zlib.crc32((name+k).encode()))):
            dest=a[y:y+s,x:x+s];dest[:]=np.clip(v[:dest.shape[0],:dest.shape[1]]+.5,0,255)
    path=ROOT/'Export'/name;path.mkdir(exist_ok=True)
    for key,a in zip(('BaseColor','Roughness','Metallic','Normal'),arrays):
        if a.ndim==3:a=cv2.cvtColor(a,cv2.COLOR_RGB2BGR)
        target=str(path/f'T_{name}_{key}.png')
        assert cv2.imwrite(target,a,[cv2.IMWRITE_PNG_COMPRESSION,2])
        assert np.array_equal(cv2.imread(target,cv2.IMREAD_UNCHANGED),a)
    print('BAKED',name,n,flush=True)
if __name__=='__main__':
    import cv2,numpy as np,scenery_maps as sm
    cv2.setNumThreads(2)
    for name in sys.argv[1:]:bake(name)

