"""Breakwater: raster bake for shared, edge-registered UV0 swatches. System Python."""
import os,sys,numpy as np,cv2
import scenery_maps as sm
# sRGB, perceptual roughness, metal fraction
P={
'iron':('474847',154,142),'black':('222428',177,90),'steel':('95938a',100,218),
'oxide':('79462b',204,37),'yellow':('da941d',148,30),'teal':('347674',148,32),
'cream':('e0cea7',160,26),'orange':('d95b19',153,23),'red':('9d3324',153,29),
'con':('aea899',222,0),'glass':('293c42',44,102),'lamp':('ffbe4c',65,10),
'rubber':('282728',208,0),'deck':('797572',129,147),'slate':('60615d',162,114),
'wood':('89634a',198,0),'white':('ebe3cf',152,4),'brass':('bd8947',121,180),
'blue':('39536a',142,43),'olive':('626446',158,40),'shadow':('100f0f',221,0),
'cloth':('584936',223,0),'belt':('383636',190,0),'patina':('635d55',164,109)}
def patch(k,n):
    col,r,m=P[k]
    base=np.array(list(bytes.fromhex(col)),np.float32)
    f=sm.fractal(n,5);g=sm.fractal(n,26);grain=sm.noise(n,n);run=sm.noise(n,n//6,5)
    v,u=np.indices((n,n),dtype=np.float32)/(n-1)
    border=np.minimum.reduce([v,1-v,u,1-u])
    ed=sm.clip(1-(border-.034)*20)
    drip=sm.clip(.54*run+.3*f+.2*g-.34)
    chip=sm.clip((g*.6+f*.37+grain*.23+ed*1.54-1.77)*4)
    rust=sm.clip((g*.34+f*.65+ed*.92+drip*.48-1.18)*2.4)
    scuff=np.zeros_like(f)
    for _ in range(n//2):
        i,j=sm.rng.integers(0,n,2).tolist(); d=int(sm.rng.integers(2,max(4,n//9)))
        cv2.line(scuff,(i,j),(i+d,j+int(sm.rng.normal(0,d*.34))),float(sm.rng.uniform(.15,.88)),1)
    scuff*=sm.clip(g+.45)
    val=f*.112+g*.082+grain*.072-run*.025-drip*.18-ed*.15
    h=grain*.32+g*.52+f*.7-.9*scuff
    if k in ('glass','lamp','shadow'):
        val=val*.35+(.18-.45*v if k=='glass' else 0)
        h*=.13;rust*=0;chip*=0;scuff*=.1
    elif k in ('rubber','cloth','wood','con','belt'):
        rust*=0;chip*=0
        if k=='con':h*=2;val-=.11*drip
        if k=='wood':val+=.17*sm.noise(n,7,n//3)
        if k=='cloth':h+=.16*np.sin(v*n*2.5)
        if k=='belt':
            phase=(u*18-.6*np.abs(v-.5))%1
            cleat=sm.clip((.12-abs(phase-.5))*32)
            val=.094*f+.08*g+.06*grain+.23*cleat+.14*(abs(v-.5)>.462)
            h=grain*.24+g*.3+5*cleat
    elif k in ('steel','iron','black','deck','slate','patina'):
        rust*=.46;chip*=.63
        if k in ('deck','patina'):
            val+=sm.noise(n,3,5)*.096;h*=.69
    rgb=(1+val[:,:,None])*base
    rgb=sm.mix(rgb,[93,49,27],rust*.83)
    rgb=sm.mix(rgb,[142,132,115],chip*.89)
    rgb=sm.mix(rgb,[185,177,161],scuff*.66)
    rgb+=grain[:,:,None]*3.2
    rough=r+g*12+f*13+rust*45-chip*33+ed*5-scuff*36
    metal=m*(1-rust*.92)*(1-chip)+chip*198
    return np.clip(np.dstack((rgb,rough,metal,sm.normal(h-chip*2-rust*.8)))+.5,0,255).astype(np.uint8)
def build(name,size,keys):
    sm.setseed(137+sum(map(ord,name)));n=size//int(np.ceil(np.sqrt(len(keys))))
    out=np.zeros((size,size,8),np.uint8)
    for i,k in enumerate(keys):
        y,x=divmod(i,size//n);out[y*n:(y+1)*n,x*n:(x+1)*n]=patch(k,n)
    maps=sm.channels(out,out[:,:,5:])
    if size==2048:sm.save(name,maps)
    else:
        d=os.path.join(sm.ROOT,'Export',name);os.makedirs(d,exist_ok=True)
        for k,v in maps.items():
            a=cv2.cvtColor(v,cv2.COLOR_RGB2BGR) if v.ndim==3 else v
            assert cv2.imwrite(os.path.join(d,'T_'+name+'_'+k+'.png'),a,[cv2.IMWRITE_PNG_COMPRESSION,3])
if __name__=='__main__':build(sys.argv[1],int(sys.argv[2]),sys.argv[3:])
