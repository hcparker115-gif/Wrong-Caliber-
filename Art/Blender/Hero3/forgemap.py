"""Cut and dyed oxblood split leather from the burn and edge fields."""
from pathlib import Path
exec(Path(__file__).with_name('loadermap.py').read_text().split('for i in (0,14,15):')[0].replace("base/'Loader'","base/'Forge'"))
rng=np.random.default_rng(7731)
a,b,c,d,e,g=[f(k) for k in (6,17,42,110,320,m)]
for i in (11,14):
 stress=clip(.24*c+.13*e+.31*b+.17*d+.14*a+.85*bell(edge,.034)-.11)
 scar=x*0;coal=x*0;burn=x*0
 for j in range(78 if i==11 else 51):
  h,k=rng.random(2);scale=.002+.019*rng.random()**3
  if j<28:h=.27+.14*rng.normal();k=.55+.19*rng.normal()
  w=np.hypot(u-h,v-k)*(.92+.04*c+.073*d+.038*e)
  burn+=bell(w,scale*1.61)
  coal+=bell(w,scale*.72)
  scar+=bell(w-scale*.88,scale*.18)
 for j in range(85):
  h,k=rng.random(2);t=rng.random()*pi
  w=(u-h)*cos(t)+(v-k)*sin(t)+.009*a+.004*b+.001*c
  scar+=.5*bell(w,.0011+.0018*rng.random())*bell((u-h)*sin(t)-(v-k)*cos(t),.034+.051*rng.random())
 if i==11:rub=bell(v-.52,.25)*(bell(u-.29,.17)+bell(u-.77,.19))+.32*bell(v-.72,.12)
 else:rub=bell(u-.47,.32)*bell(v-.39,.21)
 grain=clip(.38*c+.41*e+.27*d+.34*g-.35)
 wear=clip(.65*stress+.45*rub+.24*grain-.14)
 rgb=col('42211B')+(2*a+2*b+3*c+3*d+3*e+3*g)[...,None]+col('4C372B')*(wear*.54+grain*wear*.17)[...,None]
 rgb=mix(rgb,col('321F1B')+(3*e+3*g)[...,None],clip(.72*burn))
 rgb=mix(rgb,col('120E0B'),clip(coal));rgb+=col('6A4C30')*(.36*scar)[...,None]
 ht=.09*g+.19*e+.23*d+.31*grain-.92*scar-1.57*coal
 r=.762-.13*wear+.09*clip(burn)+.047*g
 dy,dx=np.gradient(ht);n=np.dstack([-dx,dy,np.ones_like(x)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
 for atlas,layer in zip(arr,(rgb,127.5+127.5*n,255*r,0*x,0*rgb)):
  im=np.uint8(np.clip(layer,0,255))
  atlas[i//4*m:(i//4+1)*m,i%4*m:(i%4+1)*m]=im[:,:,::-1] if im.ndim==3 else im
for tag,atlas in zip(tags,arr):
 assert cv2.imwrite(str(dest/('T_Forge_'+tag+'.png')),atlas,[cv2.IMWRITE_PNG_COMPRESSION,2])
