"""System Python. Deterministic trim rasterizer, RGB tangent normals (+Y), linear R and M.
Inputs are the chart classes emitted by match_build. No source textures are edited."""
import sys,json,zlib
from pathlib import Path
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from scenery_maps import normal,clip,mix
cv2.setNumThreads(2)
palette={
 'teal':'46594f 151 32','guard':'46594f 154 29','works16':'46594f 143 30',
 'secondary':'555a57 154 26','safety':'bd8c32 147 23',
 'iron':'393e40 126 193','blued':'30373d 116 204','slate':'555a57 149 26',
 'steel':'91918a 97 240','silver':'94948e 92 244','patina':'686b67 124 196',
 'black':'212425 167 68','rubber':'252526 202 0','yellow':'bd8c32 147 23',
 'walk':'d0a048 157 16','stripe':'c8973b 154 19','cream':'d2c6a6 157 14',
 'red':'963c27 146 32','oxide':'76472f 198 16','copper':'985b3b 105 216',
 'brass':'aa8042 93 227','lens16':'1f4046 43 136','shadow':'17191a 208 5',
 'floor':'666962 151 98','deck':'676962 155 95','deck2':'606461 157 99',
 'deck3':'696a66 148 112','con':'89877e 220 0','lamp':'e2bb70 76 9','weld':'777772 122 183',
 'name16':'262d2f 136 108','serial':'2f3535 145 82','notice':'313531 151 46',
 'badge16':'98d9f3 132 24','capacity':'282a28 149 61','dial':'d6caa8 173 9'}
def label(k,w,h):
    from sv16_spec import labels,titles
    from grab16_spec import names
    code=sys.argv[1][3:] if len(sys.argv)>1 else ''
    label16=titles[code[4:6]].upper() if code.startswith('762_') else names.get(code,labels.get(code,'CISTERN'))
    a=Image.new('L',(w,h));p=ImageDraw.Draw(a)
    if k=='dial':
        for i in range(31):
            v=np.pi*(.75+1.5*i/30)
            def q(r):return (w*(.5+r*np.cos(v)),h*(.5+r*np.sin(v)))
            p.line([q(.31 if i%5==0 else .36),q(.41)],255,max(1,w//90))
        p.arc((.06*w,.06*h,.94*w,.94*h),-38,0,230,max(1,w//26))
        if code=='Cool_Loop':
            for j in range(7):
                v=np.pi*(.75+1.5*j/6)
                p.text(q(.254),str(j*10),font=ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf',max(7,w//15)),anchor='mm',fill=255)
            p.text((w*.5,h*.7),'PSI',font=ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf',max(7,w//14)),anchor='mm',fill=240)
            p.ellipse((.034*w,.034*h,.966*w,.966*h),outline=185,width=max(1,w//125))
        p.ellipse((.455*w,.455*h,.545*w,.545*h),fill=255)
        return np.asarray(a,'f')/255
    words={'notice':'NO STEP','name16':label16,'serial':'B.W.   01 / 17','badge16':'7.62','capacity':'24'}[k]
    font=ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf',125)
    b=font.getbbox(words)
    t=Image.new('L',(b[2]-b[0]+4,b[3]-b[1]+4))
    ImageDraw.Draw(t).text((2-b[0],2-b[1]),words,255,font=font,stroke_width=2)
    dw=int(w*.78);dh=int(h*(.72 if k in ('badge16','capacity') else .54))
    a.paste(t.resize((dw,dh),Image.Resampling.LANCZOS),((w-dw)//2,(h-dh)//2))
    if k!='badge16':p.rectangle((.04*w,.07*h,.96*w,.93*h),outline=215,width=max(1,int(h*.025)))
    return np.asarray(a,'f')/255
def field(rng,w,h,s):
    return cv2.resize(rng.standard_normal((max(2,round(h/s)),max(2,round(w/s))),dtype='f'),(w,h),interpolation=cv2.INTER_CUBIC)
def tile(rng,k,kind,group,aspect,w,h,refit=False):
    hexcol,r,m=palette[k].split();base=np.array(list(bytes.fromhex(hexcol)),'f')
    y,x=np.indices((h,w),dtype='f')+.5;u=x/w;v=y/h
    dx=np.minimum(x,w-x);dy=np.minimum(y,h-y)
    edge=np.minimum(dx,dy)
    if kind=='cap':edge=np.maximum(0,.5-np.hypot(u-.5,v-.5))*min(w,h)
    if kind=='quarter':edge=np.maximum(0,1-np.hypot(u,1-v))*min(w,h)
    if kind=='roll':edge=dy
    if kind=='upright':edge=dx
    a=field(rng,w,h,49);b=field(rng,w,h,12);g=field(rng,w,h,3)
    grain=rng.standard_normal((h,w),dtype='f')
    f=.54*a+.33*b+.21*g+.12*grain
    width=max(1.05,min(4.5,max(w,h)*.0058))
    border=clip(1-edge/(width*2.8))
    chip=clip((border*1.22+.26*b+.24*g+.145*grain+.12*a-1.04)*4.6)
    ox=clip((.54*f+.12*g+border*.45-.75)*3)
    if refit:
        # Scatter wear in clumps at two scales. The wide field interrupts long
        # contact lines. Keep intact stretches between islands of broken enamel.
        broad=field(rng,w,h,121)
        islands=field(rng,w,h,26)
        f=.77*f+.105*broad
        gate=clip(.54+.64*islands+.34*broad+.24*g)
        chip=clip((border*(.85+.59*gate)+.19*b+.23*g+.15*grain-.995)*4.2)*clip(1.6*gate)
        ox=clip((.39*f+.16*g+border*.52+.18*islands-.79)*3)*gate
    sc=np.zeros_like(a)
    for _ in range(w*h//470):
        i,j=int(rng.uniform(0,w)),int(rng.uniform(0,h))
        t=rng.uniform(0,6.283);l=rng.exponential(8)+2
        cv2.line(sc,(i,j),(int(i+l*np.cos(t)),int(j+l*np.sin(t))),float(rng.uniform(.15,.78)),1)
    sc*=clip(f+.48)
    col=(1+.132*f[:,:,None]+.031*grain[:,:,None])*base
    relief=grain*.064+g*.088+b*.063
    if k=='stripe':
        col=mix(col,[38,39,36],((x+y*.8)%(min(w,h)*1.25)<min(w,h)*.625).astype('f'))
    if k in ('notice','name16','serial','badge16','capacity','dial'):
        mark=label(k,w,h)
        col=mix(col,[22,34,40] if k in ('badge16','dial') else [226,211,177],mark)
        relief+=.36*mark;ox*=.1;chip*=.29
    if k.startswith('deck') or k=='floor':
        # Rolled sheet, interrupted shot-peen texture, foot traffic and a shallow weld toe.
        relief+=.05*grain
        col*=1-.19*clip(1-edge/11)[:,:,None]
        sc*=1.35
        if k=='floor' and kind in ('cap','quarter'):
            for t in ((.19,.58,.95) if kind=='quarter' else (.21,.405,.595,.79)):
                line=abs(u-t)*w;seam=clip(1.65-line)
                col*=1-.48*seam[:,:,None];relief-=.92*seam
        if k.startswith('deck') and kind=='plane' and group==2 and aspect<=1:
            seam=clip(1-abs(edge-4)/2.7)
            relief+=seam*(.68+.18*np.cos((x+y)*1.6))
    if k in ('walk','cream','yellow','safety'):
        chip=np.maximum(chip,clip((.37*a+.24*g+.29*grain-.59)*3))
    if k in ('lens16','dial','lamp','rubber','con','shadow'):
        ox*=0;sc*=.1;chip*=0
        if k!='con':relief*=.26
        else:relief*=2.1
    if k in ('steel','silver','patina','brass','copper'):ox*=.42
    if k in ('teal','guard','works16','slate','secondary','yellow'):ox=clip(ox*1.2)
    if k in ('iron','blued','black','steel','silver','patina'):chip*=.79
    wear=clip(chip+sc)
    col=mix(col,[91,55,34],ox*.68)
    col=mix(col,[154,151,138] if k not in ('walk','cream','yellow','safety') else [96,94,84],wear)
    grime=clip(-.53*f+.28*border-.28)
    col=mix(col,[44,37,29],grime*.35)
    rough=float(r)+11*b+8*a+6*g+ox*41+grime*25
    rough+=wear*(88-rough);metal=(float(m)*(1-wear)+wear*234)*(1-ox*.82)*(1-grime*.34)
    relief-=.35*wear+.16*ox+.58*clip(1-edge/2.6)
    # Mutually exclusive material assignments. Derive coverage before quantizing, in linear space.
    mask=np.zeros((h,w,3),np.uint8)
    channel={'teal':0,'guard':0,'works16':0,'yellow':1,'slate':2,'secondary':2}.get(k)
    if channel is not None:
        cover=(1-wear)*(1-ox)*clip(1-np.maximum(0,grime-.1)/.77)
        mask[:,:,channel]=np.rint(255*cover).astype(np.uint8)
    return np.clip(np.dstack([col,rough,metal,normal(relief)])+.5,0,255).astype('uint8'),mask
def tread(n):
    import scenery_maps as sm
    sm.setseed(1948)
    v,u=np.indices((n,n),dtype='f')/n
    d=abs(v-.5);pitch=abs((u*4-.18*d+.5)%1-.5)
    rib=clip((.045-pitch)*120);side=clip((d-.452)*200);cut=clip((.006-abs(d-.421))*240)
    f=sm.fractal(n,11);g=sm.noise(n,n)
    val=1+.058*f+.047*g+.31*rib+.16*side-.45*cut+.019*np.sin(v*tau*138)
    col=val[:,:,None]*np.array([46,46,44],'f')
    tab=(pitch<.065)&(d>.463)
    col[tab]=np.array([158,120,55])*val[tab,None]*.78
    height=g*.13+f*.13+rib*4+side*1.6-cut*1.35+.072*np.sin(v*tau*138)
    return np.clip(np.dstack([col,192+f*8+g*5-rib*29,side*7,normal(height)])+.5,0,255).astype('uint8')
def bake(name,size,layout,stage=None):
    rng=np.random.default_rng(zlib.crc32(name.encode()))
    paint=np.zeros((size,size,3),np.uint8)
    if layout:
        if stage:
            from match_finish import finish,extra
            palette.update(extra)
        a=np.empty((size,size,8),np.uint8);a[:]=[62,63,61,151,68,128,128,255]
        for k,kind,group,aspect,x,y,w,h in layout:
            if stage:
                patch,mask=finish(name,tile,rng,k,kind,group,aspect,w,h)
            else:patch,mask=tile(rng,k,kind,group,aspect,w,h)
            paint[y-8:y+h+8,x-8:x+w+8]=cv2.copyMakeBorder(mask,8,8,8,8,cv2.BORDER_REPLICATE)
            a[y-8:y+h+8,x-8:x+w+8]=cv2.copyMakeBorder(patch,8,8,8,8,cv2.BORDER_REPLICATE)
    else:
        assert name.endswith('_Surface')
        a=tread(size)
    root=Path(__file__).resolve().parents[1]/'ExportMatch'/name
    if stage:root=Path(stage)/name
    if name in ('SV_HandJig','SV_DieHead'):
        from match_finish import source
        for tag,c in [('BaseColor',slice(0,3)),('Roughness',3),('Metallic',4),('Normal',slice(5,8))]:
            orig=source(name,tag)
            assert len(orig)==size
            a[:size//2,:,c]=orig[:size//2]
        paint[:size//2]=0
    assert not np.any(paint.sum(2,dtype=np.uint16)>255)
    if name.startswith('SV_'):assert paint[:,:,0].max()==255,name
    for key,data in [('Paint',paint),('BaseColor',a[:,:,:3]),('Roughness',a[:,:,3]),('Metallic',a[:,:,4]),('Normal',a[:,:,5:])]:
        if stage and key=='Paint' and name.startswith('Courier_'):continue
        if data.ndim==3:data=cv2.cvtColor(data,cv2.COLOR_RGB2BGR)
        assert cv2.imwrite(str(root/f'T_{name}_{key}.png'),data,[cv2.IMWRITE_PNG_COMPRESSION,2])
    print('MAPS',name,size,len(layout),flush=True)
from math import tau
if __name__=='__main__':bake(sys.argv[1],int(sys.argv[2]),json.load(sys.stdin),*sys.argv[3:])
