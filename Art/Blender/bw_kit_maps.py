"""System Python. Swatch raster bake and seamless, metric 25 cm rubber pockets."""
import sys,os
sys.dont_write_bytecode=True
from city_maps import sm,np,cv2,build
def tread(name,n):
    sm.setseed(742)
    v,u=np.indices((n,n),dtype=np.float32)/n
    d=abs(v-.5); f=sm.fractal(n,8);g=sm.noise(n,n)
    pitch=(u*4-.18*d+.5)%1-.5
    cleat=sm.clip((.057-abs(pitch))*90)
    side=sm.clip((d-.447)*180)
    seam=sm.clip((.009-abs(d-.422))*170)
    val=1+.1*f+.055*g+.46*cleat+.25*side-.5*seam+.05*np.cos(v*2*np.pi*132)
    rgb=val[:,:,None]*np.array([48,46,44],np.float32)
    tab=(abs(pitch)<.095)&(d>.464)
    rgb[tab]=np.array([232,154,42])*val[tab,None]*.71
    h=f*.3+g*.19+cleat*9+side*3-seam*2+.19*np.sin(v*2*np.pi*132)
    maps=dict(BaseColor=rgb,Roughness=188+f*12+g*5-cleat*29,Metallic=side*17,Normal=sm.normal(h))
    folder=os.path.join(sm.ROOT,'Export',name);os.makedirs(folder,exist_ok=True)
    for key,a in maps.items():
        a=np.clip(a+.5,0,255).astype(np.uint8)
        if a.ndim==3:a=cv2.cvtColor(a,cv2.COLOR_RGB2BGR)
        assert cv2.imwrite(os.path.join(folder,'T_'+name+'_'+key+'.png'),a,[cv2.IMWRITE_PNG_COMPRESSION,3])
if __name__=='__main__':
    name,n,*keys=sys.argv[1:]
    if name.endswith('_Surface'):tread(name,int(n))
    else:build(name,int(n),keys)
