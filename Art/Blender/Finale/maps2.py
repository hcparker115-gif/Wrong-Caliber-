"""Run with the project Python after build. Same physical finishes as the installed guns."""
from pathlib import Path
import sys,json,os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2')
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from match_maps import tile,field,palette,cv2,np,clip
from scenery_maps import normal
cv2.setNumThreads(1)
out=here.parents[1]/'ExportFinale'
palette.update(cold='bdfff1 68 0',brick='764636 211 0',con='a69b86 205 0',red='853e30 159 32',cream='d2c6a6 109 9',glass='595e56 79 66',tin='7c4034 157 27',stone='948a7b 221 0',green='374841 159 34')
palette.update(canvas='515849 194 0',webbing='b98736 180 0',patch='864533 202 0',thread='d0b792 193 0',flax='767355 191 0')
def bake(path):
 name=path.stem
 n,layout=json.loads(path.read_text())
 paint=np.zeros((n,n,3),np.uint8)
 maps=np.full((n,n,8),[60,61,59,162,56,128,128,255],np.uint8)
 rng=np.random.default_rng(sum((i+17)*ord(c) for i,c in enumerate(name)))
 for k,kind,group,aspect,x,y,w,h in layout:
  a,m=tile(rng,k,kind,group,aspect,w,h,True)
  if k in ('canvas','webbing','patch','flax','thread'):
   v,u=np.indices((h,w),dtype='f')
   z=.16*np.sin((u+v)*1.6)+.1*np.sin(2.3*v)+.12*field(rng,w,h,2)
   fade=field(rng,w,h,51)*4+field(rng,w,h,12)*3+field(rng,w,h,3)*1.6
   if k in ('patch','webbing'):
    st=(abs(np.minimum(v,h-v)-h*.095)<max(1,h*.007)) & ((u/max(w,1)*20)%1<.64)
    fade+=st*39;z+=.36*st
   if k=='canvas':
    tu=u/w;tv=v/h
    folds=3.1*np.sin(tu*131+tv*12+np.sin(tu*19)*1.5)+1.9*np.sin(191*tu-tv*19)
    stain=clip(.52*field(rng,w,h,28)+.36*field(rng,w,h,11)+.23*field(rng,w,h,2)-.33)
    fade=fade*.64+folds*(1.05+2*np.exp(-tv*5))-stain*11
    z+=folds*.21-stain*.22
   if k=='patch':
    edge=np.minimum(np.minimum(v,h-v),np.minimum(u,w-u))
    needle=(edge<min(w,h)*.11)&(edge>min(w,h)*.068)&(((u-v)/min(w,h)*14)%1<.51)
    fade+=needle*89-np.exp(-edge/6)*29;z+=needle*.8
   if k=='webbing':
    fade+=np.sin(u*2.3)*5+clip(1-np.minimum(v,h-v)/4)*22
    fade-=((abs(abs(v/h-.5)-.41)<.012)|(abs(v/h-.5)<.014))*25
   tone=np.array(list(bytes.fromhex(palette[k].split()[0])))
   a[:,:,:3]=np.clip(tone+(z*13+fade)[:,:,None],0,255)
   a[:,:,3]=188+fade;a[:,:,4]=0;a[:,:,5:]=normal(z*.35)
  if name.endswith('_Ball') and k=='cream':
   # Continuous glazed body. No striping from repeated edge abrasion at each latitude.
   f=field(rng,w,h,28)*2+field(rng,w,h,7)*1.5
   a[:,:,:3]=np.array([184,174,148])+f[:,:,None];a[:,:,3:]=[112,7,128,128,255]
  elif k=='cream':
   a[:,:,:3]=a[:,:,:3]*.34+np.array([212,201,172])*.66
   a[:,:,5:]=a[:,:,5:]*.4+np.array([128,128,255])*.6
  if k=='brass':
   a[:,:,:3]=a[:,:,:3]*.68+np.array([171,144,99])*.32
   a[:,:,3]=a[:,:,3]*.48+64
  if k=='cold':a[:]=[177,251,224,70,0,128,128,255]
  if k=='lamp':a[:]=[255,210,131,100,9,128,128,255]
  if k in ('con','stone','brick','tin','green','red','cream','iron','deck2','deck3','brass','teal'):
   u,v=np.meshgrid(np.arange(w,dtype='f'),np.arange(h,dtype='f'))
   grain=field(rng,w,h,3);g=field(rng,w,h,15);f=field(rng,w,h,40)
   rgb=a[:,:,:3].astype('f')
   if k in ('con','stone','brick','tin','green'):
    z=grain*.15+g*.1+rng.normal(0,.10,(h,w))
    if k=='brick':
     v1=u/(w/23);u1=v/(h/8)+.5*(np.floor(v1)%2)
     mortar=clip((.057-np.minimum(abs((v1+.5)%1-.5),abs((u1+.5)%1-.5)*2))*20+.18*grain)
     rgb*=rng.uniform(.75,1.17,(25,10))[v1.astype(int),u1.astype(int)][:,:,None]
     rgb+=mortar[:,:,None]*[16,32,27];z-=mortar*1.5
    elif k in ('con','stone'):
     z+=grain*.16
     seam=np.minimum(abs((u/w*4+.5)%1-.5)*w/4,abs((v/h*2+.5)%1-.5)*h/2)
     t=clip(1.55-seam+.28*grain)
     hole=clip(2.4-np.hypot(abs((u/w*4+.5)%1-.5)*w/4-7,abs((v/h*2+.5)%1-.5)*h/2-7))
     rgb*=(1-.27*t-.50*hole)[:,:,None];z-=1.3*t+hole*1.7
    elif k in ('tin','green'):
     step=min(w,h)/9
     d=abs((u+.5*step)%step-.5*step)
     z+=clip(2.4-d)*1.45;rgb*=(1-.27*clip(2-d))[:,:,None]
    a[:,:,5:]=normal(z)
   if kind=='plane' and min(w,h)>32:
    height=v/h
    streak=cv2.resize(rng.uniform(0,1,(4,max(3,w//6))).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)
    stain=clip(.30*g+.2*grain+streak-.40)*(.15+.85*np.exp(-height*5)+.4*np.exp((height-1)*7))
    rgb*=1-stain[:,:,None]*[.34,.36,.45]
    if k in ('con','stone'):rgb*=1-clip(f*.54+g*.24+streak-.45)[:,:,None]*[.31,.28,.37]
   a[:,:,:3]=rgb.clip(0,255)
  for dst,src in [(paint,m),(maps,a)]:dst[y-8:y+h+8,x-8:x+w+8]=cv2.copyMakeBorder(src,8,8,8,8,cv2.BORDER_REPLICATE)
 assert paint.sum(axis=2).max()<=255
 for k,data in [('Paint',paint),('BaseColor',maps[:,:,:3]),('Roughness',maps[:,:,3]),('Metallic',maps[:,:,4]),('Normal',maps[:,:,5:])]:
  if k=='Paint' and name.startswith('FS'):continue
  if data.ndim==3:data=cv2.cvtColor(data,cv2.COLOR_RGB2BGR)
  if k!='Paint':
   step=4 if k!='Metallic' else 6
   data=(((data.astype('uint16')+step//2)//step)*step).clip(0,255).astype('uint8')
  assert cv2.imwrite(str(out/name/f'T_{name}_{k}.png'),data,[cv2.IMWRITE_PNG_COMPRESSION,4])
 print('baked',name,n,flush=True)
def scroll(path):
 name=path.stem
 n=512;h=128
 rng=np.random.default_rng(451+ord(name.split('_')[-2]))
 y,x=np.indices((h,n),dtype='f');u=x/n;v=y/h
 edge=np.minimum(v,1-v)
 q=np.minimum(x%64,64-x%64)
 # Eight metal shoes or four fired tiles. Construct the wear periodically across the U seam.
 def fieldloop(l):
  a=rng.standard_normal((max(2,h//l),max(3,n//l))).astype('f')
  return cv2.resize(np.tile(a,(1,3)),(n*3,h),interpolation=cv2.INTER_CUBIC)[:,n:n*2]
 ceramic='Weir' in name
 color=np.array([190,182,148] if ceramic else [64,72,71] if 'Rack' in name else [121,124,110])
 seam=clip(2-np.minimum(x%128,128-x%128)) if ceramic else clip(2.9-q)
 scuff=fieldloop(13)*4+fieldloop(3)*2+fieldloop(1)*2
 line=clip(1.65-abs(edge-.073)*h)
 groove=clip(2.3-abs(v-.5)*h*.44)
 rivet=clip(4-np.hypot(q-9,edge*h-21))
 z=.012*scuff-seam*.69+line*.43-.47*groove+rivet*.32
 base=color+(scuff-22*clip(1-edge*6)-29*seam-22*groove+23*rivet)[:,:,None]+line[:,:,None]*[39,25,1]
 a=np.clip(base,0,255).astype('uint8')
 for tag,data in [('BaseColor',a),('Normal',normal(z).clip(0,255).astype('uint8')),('Paint',np.zeros_like(a)),('Roughness',np.clip(129+scuff+seam*44,0,255).astype('uint8')),('Metallic',np.clip((17 if ceramic else 171)+line*39+rivet*23,0,255).astype('uint8'))]:
  if data.ndim==3:data=cv2.cvtColor(data,cv2.COLOR_RGB2BGR)
  assert cv2.imwrite(str(out/name/f'T_{name}_{tag}.png'),data)
for p in sorted(here.glob('F[LP]_*.layout')):
 if any(p.stem.startswith(a) for a in sys.argv[1:]):
  (scroll if p.stem.endswith('_Surface') else bake)(p)
