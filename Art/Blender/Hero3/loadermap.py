"""Formed loader plate, chipped hazard lip, stove enamel and oxidised mild steel."""
from pathlib import Path
src=Path(__file__).with_name('yardmap.py').read_text()
exec(src[:src.index('for i,h in enumerate')].replace("base/'Yard'","base/'Loader'"))
arr=[cv2.imread(str(base/'Yard'/('T_Yard_'+tag+'.png')),-1) for tag in tags]
for i in (0,14,15):
 rng=np.random.default_rng(5119+i)
 a,b,c,d,e,g=[f(k) for k in (5,13,39,106,347,m)]
 p=.34*a+.46*b+.35*c+.27*d+.18*e+.11*g
 rust=clip((p+.26*e-.31+.34*bell(edge,.04))*1.8)
 pit=clip((d*.4+e*.68+g*.53-.93)*1.79)*rust
 steel=col('504942')+(6*a+6*c+7*e+7*g+5*d)[...,None]
 steel=mix(steel,col('3D2E23')+(6*e+6*g)[...,None],rust)
 scratch=x*0
 for j in range(247):
  h,k,t=rng.random(3);t*=pi
  scratch+=bell((u-h)*cos(t)+(v-k)*sin(t)+.0015*c,.00125)*bell((u-h)*sin(t)-(v-k)*cos(t),.012+.014*(j%5))
 rim=clip(1.72*bell(edge,.016)+.36*p-.29)
 steel+=col('604B35')*(.56*scratch+.68*rim)[...,None]
 ht=.104*g+.18*e-.55*pit-.8*scratch+.12*d-.2*rust
 rgb=steel*(1-.32*pit[...,None]);paint=rgb*0
 r=.614+.062*d+.18*rust-.16*rim;metal=.56-.28*rust
 if i==0:
  # Last quarter of each shoulder blank was brush-dipped before pressing.
  hazard=clip((v-.641+.021*b+.027*c+.019*d)*67)*clip((.22-p-.21*e-.75*rim)*5)
  rgb=mix(rgb,col('C28829')+(5*b+9*d+8*g)[...,None],hazard)
  r+=.16*hazard;metal*=1-.93*hazard;ht+=.9*hazard;paint[:,:,1]=255*hazard
 # Through-wear exposes silver steel and a narrow ferrous red primer.
 cut=.68*p+.13*g+.20*e+.12*d+.48*rim+.49*scratch
 bright=col('898779')+(6*d+8*e+9*g)[...,None]
 if i==15:
  cover=clip((.68-cut)*9)
  rgb=mix(steel, col('414636')+(3*a+5*c+4*d+4*e+5*g)[...,None],cover)
  ht+=.64*cover;metal*=1-.93*cover;paint[:,:,0]=255*cover
 bare=clip((cut-(.795 if i==15 else .751))*6)
 rgb=mix(rgb,col('583D29')+(6*e+4*g)[...,None],clip((cut-.66)*9)*(1-bare))
 rgb=mix(rgb,bright+.13*bright*scratch[...,None],bare)
 metal=metal*(1-bare)+.84*bare;r+=.05-.19*bare;ht-=.62*bare
 paint*=1-bare[...,None]
 dy,dx=np.gradient(ht);n=np.dstack([-dx,dy,np.ones_like(x)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
 for atlas,layer in zip(arr,(rgb,127.5+127.5*n,255*r,255*metal,paint)):
  img=np.uint8(np.clip(layer,0,255))
  atlas[i//4*m:(i//4+1)*m,i%4*m:(i%4+1)*m]=img[:,:,::-1] if img.ndim==3 else img
for tag,atlas in zip(tags,arr):
 assert cv2.imwrite(str(dest/('T_Loader_'+tag+'.png')),atlas,[cv2.IMWRITE_PNG_COMPRESSION,2])
