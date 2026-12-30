"""System Python raster bake. Extend the street kit with local shop lettering and materials."""
import sys
sys.dont_write_bytecode = True
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import world_maps as wm
from bw_kit_maps import sm
wm.np, wm.cv2, wm.sm = np, cv2, sm
cv2.setNumThreads(2)
street = wm.swatch
wm.palette.update({
    'wine':'8c3029 164 6', 'scarlet':'bc4936 162 12', 'walnut':'503527 188 0',
    'indigo':'263852 151 14', 'brass':'bd8b46 120 148', 'honey':'daad5b 166 1',
    'sage':'495446 158 18', 'slate':'54575a 154 120', 'ink':'272427 179 15',
    'earth':'49382c 235 0', 'loam':'2b211e 237 0', 'linen':'dfc9a2 216 0',
    'copper':'ad6444 141 147', 'bulb':'ffda8c 48 0','amber':'efb473 72 2',
    'blind':'9e693c 92 0', 'bottle':'243026 85 7', 'putty':'e9d8ae 167 2',
    'cinder':'74645b 226 0', 'mortar':'977962 226 0'
})
def artwork(k,n):
    # Work in the physical aspect of each enamel, inset to the kit's 4% bleed.
    ivory='#f8e7c0'; gold='#e5b763'; ink='#29251f'; red='#862e22'; blue='#152947'
    width,bg,fg={
        'papers':(1700,red,ivory),'hours':(940,'#e9cc89',ink),
        'arms':(1792,blue,gold),'quiet':(980,'#f2d9a2',blue),
        'box':(1400,'#162c49',ivory),'news':(225,'#e2d4ad',ink),
        'press':(225,'#eaddc1',ink),'poster':(230,'#d9bb76',red),
        'trade':(320,blue,ivory),'dial':(320,ivory,ink),
        'fags':(250,red,ivory),'pack':(250,'#dbb959',ink)
    }[k]
    W,H=width,320
    im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im)
    def label(t,x,y,w,h,c=fg,f='GILB____'):
        font=ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',176)
        a,b,e,g=font.getbbox(t)
        s=Image.new('L',(e-a+4,g-b+4))
        ImageDraw.Draw(s).text((2-a,2-b),t,255,font=font)
        s=s.resize((int(w),int(h)),Image.Resampling.LANCZOS)
        im.paste(c,(int(x-w/2),int(y-h/2),int(x-w/2)+s.width,int(y-h/2)+s.height),s)
    def frame(c=fg):
        d.rounded_rectangle((6,6,W-7,H-7),17,outline=c,width=6)
        d.rounded_rectangle((17,17,W-18,H-18),11,outline=c,width=2)
    def star(x,y,r,c=fg):
        d.polygon([(x+r*np.sin(i*np.pi/4)*(1 if i%2==0 else .31),
                    y+r*np.cos(i*np.pi/4)*(1 if i%2==0 else .31)) for i in range(8)],c)
    if k=='papers':
        frame(gold)
        label('PAPERS',375,161,589,174,ivory,'ROCKB')
        star(765,160,57,gold)
        label('TOBACCO',1247,161,757,174,ivory,'ROCKB')
    elif k=='hours':
        frame();label('OPEN ALL HOURS',470,160,825,153,ink,'GILC____')
    elif k=='arms':
        frame();label('G U N S M I T H',896,152,1360,163,ivory,'BOD_B')
        for x in (110,W-110):
            d.ellipse((x-54,106,x+54,214),outline=gold,width=9)
            d.ellipse((x-18,142,x+18,178),gold)
            d.line((x-76,160,x+76,160),gold,5);d.line((x,84,x,236),gold,5)
        d.line((239,260,W-239,260),gold,4)
    elif k=='quiet':
        frame();label('SILENCERS',490,106,808,112,blue,'ROCKB')
        label('FITTED QUIETLY',490,230,780,74,red,'GILB____')
    elif k=='box':
        frame();label('LITTLE  HOPE',700,158,1190,182,fg,'GILB____')
    elif k=='dial':
        d.ellipse((0,0,319,319),fill=ivory,outline=ink,width=13)
        for j in range(60):
            a=j*np.pi/30
            d.line([(160+r*np.sin(a),160-r*np.cos(a)) for r in (120 if j%5==0 else 138,146)],ink,8 if j%5==0 else 2)
        d.line([(98,89),(160,160),(265,110)],ink,13)
        d.ellipse((147,147,173,173),red)
    elif k in ('news','press'):
        news=k=='news'
        label('The Herald' if news else 'DISPATCH',112,29,206,38,ink if news else red,'georgiab' if news else 'impact')
        d.line((6,55,218,55),ink,3)
        label('LAST EDITION' if news else 'PORT REPORT',112,76,205,28,ink,'impact')
        d.rectangle((8,101,149,200),'#938570' if news else '#817060')
        d.ellipse((27,106,79,158),'#e6d4b0')
        for j in range(9):
            x=9+15*j;z=134+(j*29)%44
            d.rectangle((x,z,x+13,198),ink)
            for t in range(z+5,195,10):d.line((x+4,t,x+8,t),'#cbbc97',2)
        for j in range(3):
            for i in range(18 if j<2 else 36):
                x=8+j*71;y=211+5*i if j<2 else 101+5*i
                d.line((x,y,x+64-(i*27)%11,y),'#675746',2)
    elif k=='poster':
        frame();label('EVENING',115,55,166,47,ink,'impact')
        d.ellipse((41,93,189,241),red)
        for x in (68,112,155):
            d.line((x,165,x,219),gold,5)
            d.polygon([(x,114),(x,167),(x+30,167)],ivory)
        d.line((48,212,182,212),ivory,6)
        label('GAZETTE',115,267,169,43,ink,'impact')
    elif k=='trade':
        frame();label('REPAIRS',160,67,246,54,fg,'GILC____')
        for a in (1,-1):
            d.line((160-106*a,251,160+101*a,114),gold,13)
            d.line((160-112*a,260,160-64*a,230),gold,24)
        d.ellipse((139,163,181,205),fg)
    else:
        frame();d.rectangle((20,33,229,96),fg);star(125,181,70)
        d.rectangle((47,268,203,284),fg)
    out=Image.new('RGB',(n,n),bg)
    a,b=round(n*.04),round(n*.96)
    out.paste(im.resize((b-a,b-a),Image.Resampling.LANCZOS),(a,a))
    return np.array(out,np.float32)

wm.graphic=artwork
def swatch(k,n,seed):
    if k=='pit':
        sm.setseed(seed)
        y,x=(np.indices((n,n),dtype='f')/n-.5)/.46
        f=sm.fractal(n,6);g=sm.noise(n,n);d=sm.fractal(n,46)
        rut=sm.noise(n,34,4)
        r=np.maximum(abs(x),abs(y))
        edge=sm.clip((r-.66+.038*f)*4)
        wet=sm.clip((-f-.34*d-.87+.35*g)*3)*(1-edge)
        gravel=sm.clip((d+.6*g-1.22)*2)
        val=1+.16*f+.12*d+.082*g-.54*edge+.07*rut
        rgb=sm.mix(np.array([96,71,50])*val[:,:,None],[138,115,91],gravel*.78)
        rgb=sm.mix(rgb,[43,39,35],wet*.84)
        h=(.8*f+.56*g+.66*d+gravel*1.4+rut*.52)*(1-wet)
        return rgb,222-153*wet+g*8,0*g,sm.normal(h)
    if k.startswith('brick'):
        # Constant bond and course height on walls and independent reveals.
        nx,ny=map(int,k[5:].split('x'))
        sm.setseed(seed)
        v,u=np.indices((n,n),dtype=np.float32)/n
        f=sm.fractal(n,8);grain=sm.noise(n,n);cloud=sm.fractal(n,32)
        y=(v-.04)*ny/.92+.012*cloud;x=(u-.04)*nx/.92+.5*(np.floor(y)%2)+.004*cloud
        joint=np.minimum(abs(x-np.rint(x))*2.66,abs(y-np.rint(y)))
        brick=sm.clip((joint-.033+.009*grain)*17)
        val=.09*f+.082*cloud+.063*grain-.065*sm.noise(n,68,4)
        noise=sm.rng.normal(0,1,(ny+8,nx+8)).astype('f')[np.floor(y).astype(int)+3,np.floor(x).astype(int)+3]
        rgb=sm.mix(np.broadcast_to(np.array([168,141,109],np.float32),(n,n,3)),
                   np.array([151,76,48],np.float32)+noise[:,:,None]*[23,19,14],brick)
        return (rgb*(1+val[:,:,None]),219+12*f,grain*0,sm.normal(2.9*brick+.32*grain+.21*cloud))
    if k in ('amber','blind','bulb'):
        sm.setseed(seed)
        v,u=np.indices((n,n),dtype='f')/n
        n1=sm.noise(n,80,6);g=sm.noise(n,n)
        e=np.minimum.reduce([v,u,1-u,1-v])
        light=1-.39*sm.clip((.19-e)*7)+.038*n1+.015*g-.13*v
        col=np.array(list(bytes.fromhex(wm.palette[k].split()[0])),np.float32)
        return (col*light[:,:,None],69+7*g,0*g,sm.normal(.03*n1+.017*g))
    if k not in wm.palette:
        sm.setseed(seed)
        f=sm.fractal(n,6);g=sm.noise(n,n);r=sm.noise(n,90,5)
        chip=sm.clip((.53*f+.56*g+.31*r-1.72)*3.2)
        tone=1+.055*f+.041*g+.033*r
        a=sm.mix(artwork(k,n)*tone[:,:,None],[104,78,53],chip)
        return a,151+g*12+chip*52,12+chip*40,sm.normal(.09*g-chip*.74)
    rgb,rough,metal,normal=street(k,n,seed)
    if k in ('walnut','putty','wine','sage','honey','indigo'):
        grain=sm.noise(n,n//2,5)
        rgb*=1+.079*grain[:,:,None]
    if k in ('earth','loam','cinder','mortar','linen'):
        g=sm.noise(n,n)
        rgb*=1+.116*g[:,:,None];metal*=0;normal=sm.normal(g*.41+sm.fractal(n,15))
    return rgb,rough,metal,normal
if __name__=='__main__':
    name,*keys=sys.argv[1:]
    wm.keys[name]=keys
    wm.swatch=swatch
    wm.bake(name)
