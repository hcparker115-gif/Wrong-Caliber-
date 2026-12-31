"""Scavenged linen. Warm sienna cross-dye with a dark breath patch under the glass."""
from pathlib import Path
exec(Path(__file__).with_name('loadermap.py').read_text().split('for i in (0,14,15):')[0].replace("base/'Loader'","base/'Watch'"))
rng=np.random.default_rng(1193);i=1
a,b,c,d,e,g=[f(k) for k in (6,17,49,106,320,m)]
seam=u-.47-.045*v-.002*sin(12*v)
tape=clip(1.4*bell(seam,.0049)+1.6*bell(seam-.013,.0026)+.8*bell(seam+.01,.002))
warp=sin(2*pi*(u*292+.073*sin(v*1071)+.056*d))
weft=cos(2*pi*v*132+.22*d)
ply=warp*weft+.54*warp+.42*weft
mouth=bell(u-.5,.156)*bell(v-.683,.226)
grime=clip(.61*mouth+.14*a+.12*b+.12*c+.42*bell(edge,.055))
rub=clip(.37*c+.14*d+.25*e+.15*b-.355)
rgb=col('4C2916')+(2*a+3*b+2*c+3*d+5*e+5*g+12*ply)[...,None]
rgb=mix(rgb,col('231E19')+(6*ply+4*g)[...,None],.88*tape)
rgb+=col('423125')*(.44*rub)[...,None];rgb*=1-(.51*grime)[...,None]
ht=.256*ply+.115*e+.054*g-.17*tape;r=.886+.038*g+.037*ply
dy,dx=np.gradient(ht);n=np.dstack([-dx,dy,np.ones_like(x)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
for tag,atlas,layer in zip(tags,arr,(rgb,127.5+127.5*n,255*r,0*x,0*rgb)):
 im=np.uint8(np.clip(layer,0,255))
 atlas[:m,m:2*m]=im[:,:,::-1] if im.ndim==3 else im
 assert cv2.imwrite(str(dest/('T_Watch_'+tag+'.png')),atlas,[cv2.IMWRITE_PNG_COMPRESSION,2])
