"""Periodic material raster helpers. All input heights are in texels, row zero is north."""
import os, math, numpy as np, cv2
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cv2.setNumThreads(4)
def setseed(seed):
    global rng
    rng=np.random.default_rng(seed)
def clip(t): return np.clip(t,0,1)
def mix(a,b,f): return a+(np.asarray(b,dtype=np.float32)-a)*f[:,:,None]
def noise(n,x,y=None):
    y=y or x
    data=rng.standard_normal((int(y),int(x)),dtype=np.float32)
    ax=np.arange(n,dtype=np.float32)/n
    return cv2.remap(data,np.broadcast_to(ax*x,(n,n)),np.broadcast_to((ax*y)[:,None],(n,n)),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
def fractal(n,start):
    a=0
    for i in range(7):
        freq=start*2**i
        if freq>n: break
        a=a+noise(n,freq)*(.65**i)
    return a/a.std()
def blur(h,r):
    p=int(math.ceil(3*r)); v=np.pad(h,p,mode='wrap')
    return cv2.GaussianBlur(v,(2*p+1,2*p+1),r)[p:-p,p:-p]
def normal(h):
    x=(np.roll(h,1,1)-np.roll(h,-1,1))*.5
    y=(np.roll(h,-1,0)-np.roll(h,1,0))*.5
    k=127.5/np.sqrt(1+x*x+y*y)
    return np.stack((127.5+k*x,127.5+k*y,127.5+k),axis=2)
def channels(c,n):
    return dict(BaseColor=c[:,:,:3],Roughness=c[:,:,3],Metallic=c[:,:,4],Normal=n)
def save(name,maps,tile=False):
    out=os.path.join(ROOT,'Export',name); os.makedirs(out,exist_ok=True)
    for key,v in maps.items():
        assert np.isfinite(v).all() and v.shape[:2]==(2048,2048)
        v=np.clip(v+.5,0,255).astype(np.uint8)
        if v.ndim==3: v=cv2.cvtColor(v,cv2.COLOR_RGB2BGR)
        assert cv2.imwrite(os.path.join(out,'T_'+name+'_'+key+'.png'),v,[cv2.IMWRITE_PNG_COMPRESSION,3])
    print('Raster baked:',name,flush=True)

