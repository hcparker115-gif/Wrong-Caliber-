"""Project dense sculpt differential normals and hemispherical horizon occlusion to the workwear trims."""
from catalog import *
import hero1_sculpt as hs
import os,cv2, numpy as np,json,shutil
from PIL import Image,ImageDraw
cv2.setNumThreads(2)
temp=Path(os.environ['TEMP'])
raw=dict(np.load(temp/'wc_worker_grid.npz'))
dest=Path(os.environ.get('HERO_MAPS',OUT/'Hero1'))
raw['head']=hs.surface(np.arange(96)[None,:]/96,np.linspace(0,1,57)[:,None]).astype('f')
rng=np.random.default_rng(219)
def rgb(c):return np.array(list(bytes.fromhex(c)),dtype=np.float32)
def byte(a):return np.clip(a,0,255).astype('uint8')
def sat(a):return np.clip(a,0,1)
def g(d,r):return np.exp(-(d/r)**2)
def norm(v):return v/np.maximum(1e-7,np.linalg.norm(v,axis=-1)[...,None])
def dot(a,b):return (a*b).sum(2)
def unit(v):return norm(v.astype('f'))
def field(k):return cv2.resize(rng.standard_normal((k,k),dtype='f'),(m,m),interpolation=cv2.INTER_CUBIC)
def tangent(q):
 du=np.gradient(q,axis=1);dv=-np.gradient(q,axis=0)
 n=unit(np.cross(du,dv));t=unit(du);return t,np.cross(n,t),n
def project(name,u,v,dt):
 base=raw[name].astype('f')
 l,n,_=base.shape
 def densify(a,k):
  return cv2.remap(a,(u*n).astype('f'),(np.clip(v,0,1)*(l-1)).astype('f'),k,borderMode=cv2.BORDER_WRAP)
 t,b,no=[unit(densify(x[::-1].copy(),cv2.INTER_LINEAR)) for x in tangent(base[::-1])]
 if name=='head':
  sculpt=hs.surface(np.clip(u,0,1),np.clip(v,0,1),True).astype('f')
 else:
  sculpt=densify(base,cv2.INTER_CUBIC)
  # Offset the dense cloth into short, tapering folds under compression.
  z=sculpt[:,:,2];a=(u-.5)*6.283185
  h=0
  if name=='torso':anchors=[(1082,32,2.7),(1111,-31,3.5),(1150,42,2.2),(1390,-35,1.6),(1423,32,2.7)]
  elif name.startswith('leg'):anchors=[(181,26,4.1),(204,-19,3.3),(228,23,4),(282,24,3.2),(415,-24,3),(443,31,2.7),(511,24,2.9),(555,-26,3.5),(775,55,3.4),(821,42,2.7)]
  else:anchors=[(1082,12,3.4),(1110,-21,3.7),(1149,20,4),(1184,-19,3),(1375,43,2.5)]
  for j,(z0,tilt,am) in enumerate(anchors):
   d=z-z0-tilt*np.sin(a*.93+j*1.61+(.62 if '-' in name else -.31))-5*np.sin(3*a+j*.75)
   h+=am*(g(d,6)-.85*g(d+9,7))*(.5+.48*np.cos(2*a+j*2.3))
  h+=1.1*np.sin(12*a+1.9*np.sin(z*.018)+.2*np.cos(5*a))+.7*np.cos(21*a-z*.018)
  sculpt+=no*h[...,None]
 high=tangent(sculpt)[2]
 # Sample occluding horizons in eight directions on the dense surface.
 occlusion=np.zeros((m,m),'f')
 for dx,dy in ((1,0),(0,1),(-1,0),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
  horizon=occlusion*0
  for r in [4,14,46]:
   other=np.roll(sculpt,(r*dx,r*dy),axis=(0,1))
   horizon=np.maximum(horizon,dot(unit(other-sculpt),high)-.045)
  occlusion+=sat(horizon)/8
 print('BAKE',name,'grid',m*m,'max occlusion',float(occlusion.max()),flush=True)
 return np.stack((dot(high,t),dot(high,b),dot(high,no)),2),occlusion
def atlas(name,size):
 global m
 m=size//4;face=name=='Ellis';legs=name=='Drill';shirt=name in ('Boiler','FP_Boiler');work=legs or shirt
 palette='46594F BD8C32 555A57 60402C 272423 41474B AA8042 D2C6A6 423329 813F31 191B1D C3A87E 46594F 46594F 68402D 3D4645'.split()
 if face:palette='72432D 452A20 9D8B75 493423 443932 51595D FCEDD1 958275 271612 913B2C 14100F 7A5238 75452E 221C19 603429 3D4645'.split()
 if work:palette[2]='46594F'
 if legs:palette[3]='4A392E';palette[8]='37312D'
 if name=='Shift':palette[3]='46352B';palette[8]='372B25'
 if name=='Hide':palette[3]='6F543C';palette[10]='594633';palette[8]='412C1C'
 if name=='Mug':palette[11]='AF9472';palette[5]='777269'
 if name=='Beacon':palette[0]='46594F';palette[7]='EBBE76'
 if name=='Rolltop':palette[8]='594333'
 if name=='Tools':palette[8]='523929'
 arrays=[np.zeros((size,size,3) if j in (0,1,4) else (size,size),dtype='uint8') for j in range(5)]
 y,x=np.mgrid[0:m,0:m].astype('f')/(m-1);u=(x-.04)/.92;v=(.96-y)/.92
 for j,c in enumerate(palette):
  tag={0:0,1:1,2:2}.get(j)
  if work and j in (2,12,13):tag=0
  if face or name in ('Mug','Tools','Hide','Shift','Rolltop'):tag=None
  if name=='Beacon' and j==0:tag=1;c='BD8C32'
  rough=[.84,.63,.77,.69,.79,.46,.39,.75,.7,.62,.81,.78,.83,.84,.65,.77][j];metal=0
  if not face and j in (1,5,6,9) and not (j==1 and work):metal={1:.11,5:.83,6:.84,9:.1}[j]
  a,b,d,e,f=[field(k) for k in (5,19,52,173,m)]
  cloud=.46*a+.29*b+.22*d+.105*e+.066*f
  edge=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v));rim=np.exp(-np.maximum(edge,0)*83)
  soil=sat((cloud+.2*e+.1*f-.21)*.78);fade=sat((.42+.5*b+.4*e+.18*f)*rim*1.9)
  nrm=np.zeros((m,m,3),'f');nrm[:,:,2]=1
  height=.048*e+.067*d+.047*f
  color=rgb(c)*(1+(.13*cloud+.056*f)[...,None])
  cloth=(work and j in (0,1,2,3,8,11,12,13)) or (not face and j in (3,8,10,11))
  if cloth:
   weave=np.cos((u+v*.52)*m*2.37)*np.sin((v-u*.13)*m*2.24)
   height+=.074*weave
   stitch=g(edge-.019,.0029)*sat(.28+1.45*np.cos((u+v)*201))
   color=color*(.85+(.19*cloud+.043*weave-.23*soil)[...,None])+(22*fade+63*stitch)[...,None]
   height+=.37*stitch
  if not face and (metal or name=='Beacon' and j==0):
   chips=sat((.5*f+.4*e+.3*b+rim*1.1-1.36)*3)
   fade=np.maximum(fade,chips)
   color=color*(1-fade[...,None])+rgb('A39E91')*fade[...,None]
   height-=.32*fade;metal=metal+(1-metal)*fade;rough=rough-.13*fade
  grid={'Ellis':{12:'head'},'Drill':{0:'leg-1',2:'leg1'},'Boiler':{0:'torso',12:'arm-1',13:'arm1'}}.get(name,{}).get(j)
  if grid:
   nrm,ao=project(grid,u,v,height)
   if grid!='head':
    color*=1-sat(ao*1.51)[...,None]*.8
    # Dirt breaks up under contact. Chalk and salt specks collect on damp edges.
    splash=sat((f*.27+e*.23+d*.18+.18*b-.45)*3)*sat(.42+cloud+.32*e)
    grit=sat((.51-v)*1.92) if legs else (.21+.53*g(v-.12,.15))
    oil=sat((.52+b*.34+d*.14+e*.1)*g(u-(.34 if j==0 else .68),.13)*g(v-(.48 if legs else .35),.21))
    color*=1-.53*oil[...,None]
    salt=sat(splash*(.58+grit)+grit*sat(.2+cloud)*.31+fade*.4)
    color=color*(1-.47*salt[...,None])+rgb('AA9067')*salt[...,None]*.84
    soil=sat(soil*.45+oil+salt*.8)
    height+=.135*splash
  if face:
   rough=.63+.05*b+.045*f
   if j in (3,6,7,8,10):rough=.21
   if j==12:
    sc=hs.surface(u,v);lat=sc[:,:,1];z=sc[:,:,2];w=abs(lat);front=sat((sc[:,:,0]-21)/47)
    def p(q,h,sw,sh):return g(w-q,sw)*g(z-h,sh)*front
    base=rgb('75452F')*(1+(.052*a+.053*b+.034*d+.037*f)[...,None])
    color=base*(1-sat(ao*1.38)[...,None]*.86)
    color*=1+(-.33*p(31,1673,23,13)+.13*p(38,1647,19,13)-.16*p(37,1622,13,17)-.17*p(14,1633,12,6)-.13*p(0,1592,20,5)+.17*p(4,1655,11,25))[...,None]
    color+=p(40,1648,20,13)[...,None]*[9,-1,-1]
    dust=sat((.29+.16*d+.09*e+.06*f)*g(lat+46,13)*g(z-1653+lat*.36,24)*front)
    pores=sat((f-.91)*.74)
    color*=1-(dust*.66+.09*pores)[...,None]
    # Soft stubble follows the actual jaw instead of a stripe around the throat.
    jaw=g(z-1577-.011*w**2,16.4)*front*g(w,63)
    goatee=sat((1598-z+.009*w*w)*.14)*sat((31-w)*.21)*front
    chin=g(z-1576,16)*g(w,25)*front
    moustache=g(z-(1617+.06*w),4.05)*sat((30-w)*.21)*front
    beard=sat(.81*jaw+.48*goatee+.71*chin+.65*p(54,1626,13,32)+1.55*moustache+.51*p(25,1610,4,6)+.71*p(0,1596,11,4))
    hair=sat(beard*(.76+.13*e+.15*d+.23*f))
    color=color*(1-hair[...,None])+rgb('241F1C')*hair[...,None]
    bristle=sat(.57*f+.43*e+.29*d-.43)
    color+=bristle[...,None]*beard[...,None]*(22+chin*59)[...,None]
    color*=1-.19*moustache[...,None]
    crease=(p(33,1659+.009*(w-34)**2,16,1.27)+p(28,1655+.018*(w-26)**2,17,1.3)+p(21+(1632-z)*.46,1618,1.7,18)+p(26,1604,6,2.7))
    color*=1-.28*crease[...,None]
    color*=1+(.047*d+.045*e+.036*f)[...,None]
    # A cropped base follows the hairline under the opaque locks, including on the far side of the crown.
    phi=np.pi*((2*u-1)*.55+.45*(2*u-1)**3)
    line=hs.hairline(phi)
    nap=sat((z-line+1.37*e+1.5*f+4)/7)
    color=color*(1-nap[...,None])+rgb('251F1B')*nap[...,None]*(1+.14*f[...,None])
    rough=.68-.15*p(0,1655,18,28)-.095*p(39,1652,19,13)+.061*d+.08*f
    height=.05*e+.076*f-.16*pores+.21*hair+.23*bristle*beard+.13*nap*e
    rough+=.11*beard+.09*nap
   elif j==13:
    color=rgb('2A231F')*(1+(.21*b+.19*e+.13*f)[...,None])
    rough=.74+.09*d;height=.068*e+.1*f
   elif j==15:
    # Tangled, broken ellipses follow the close crop. Projected lengths compensate for scalp UV aspect.
    curl=np.zeros((m,m),np.uint8);silver=curl.copy();hairrng=np.random.default_rng(911)
    for k in range(28700):
     r=hairrng.integers(2,7);at=tuple(int(i) for i in hairrng.integers(0,m,2))
     bank=silver if hairrng.random()<.035 else curl
     cv2.ellipse(bank,at,(int(r),int(r*2.86)),float(hairrng.uniform(-35,35)),float(hairrng.uniform(-45,90)),float(hairrng.uniform(178,305)),int(hairrng.integers(64,255)),1,cv2.LINE_AA)
    curl=curl.astype('f')/255;silver=silver.astype('f')/255
    tuft=cv2.resize(hairrng.standard_normal((41,159),dtype='f'),(m,m),interpolation=cv2.INTER_CUBIC)
    kink=cv2.resize(hairrng.standard_normal((78,316),dtype='f'),(m,m),interpolation=cv2.INTER_CUBIC)
    hh=.25*b+.41*tuft+.26*kink+.16*e+.09*f
    color=rgb('211C19')*(1+(.94*hh+.16*f)[...,None])+(curl*34+silver*65)[...,None]
    height=.71*curl+.53*silver+1.26*tuft+.57*kink+.24*e+.12*f
    rough=.89+.03*e-.08*curl
   soil=soil*.04
  if name in ('Mug','Tools') and j==11:
   stripe=g(u-.18,.014)+g(u-.22,.006)+g(u-.84,.011)
   color*=1-.4*stripe[...,None];color[:,:,0]+=22*stripe
  if name=='Ellis' and j==0:
   ridge=g(np.abs(u-.5)-(.044+.12*v),.019)*g(v-.55,.28)
   color*=1+(.16*ridge+.038*d+.056*e+.041*f-.24*g(v-.69,.085)*g(u-.5,.1))[...,None]
   color*=1-(g(v-.78,.13)*.19+g(v-.12,.17)*.26)[...,None]
  if work and j in (0,2,12,13):
   color*=np.array([.98,.81,.68])
   color+=sat(.16+d*.2+f*.2)[...,None]*[12,9,4]
  if not face and (name in ('Shift','Tools','Hide','FP_Hide','Beacon') or j in (3,8)):
   grit=sat(.18+.24*b+.32*e+.24*f)
   scratch=sat((np.sin(u*124+v*493+4*a)+.94*d+.87*f-2.32)*1.63)
   worn=sat(.33*grit+.47*scratch+.38*fade)
   color=color*(1-.5*worn[...,None])+rgb('B49B7B')*worn[...,None]*.58
   height+=.08*grit-.24*scratch
   soil=sat(soil+.5*worn)
  if name=='Beacon' and j in (0,1):
   chips=sat((.45*f+.33*d+.44*e+.4*b+.73*rim-1.06)*2.7)
   color=color*(1-chips[...,None])+rgb('5B5143')*chips[...,None]
   color*=1-.22*soil[...,None]
   metal=metal+(1-metal)*chips;fade=np.maximum(fade,chips)
  if name=='Shift':
   salt=sat((.4*e+.34*d+.21*f-.35)*1.36)*(.33+.67*soil)
   color=color*(1-salt[...,None]*.55)+rgb('998264')*salt[...,None]*.54
  if name=='FP_Boiler' and j==0:
   height+=.13*np.sin(17*u+37*v)*g(v-.17,.14)
  dy,dx=np.gradient(height)
  nrm[:,:,0]-=dx;nrm[:,:,1]+=dy;nrm=unit(nrm)
  mask=np.zeros((m,m,3),'uint8')
  if tag is not None:mask[:,:,tag]=byte(255*(1-fade)*(1-soil))
  for dst,data in zip(arrays,(color,128+127*nrm,255*(rough+.063*soil),255*metal,mask)):
   dst[j//4*m:(j//4+1)*m,j%4*m:(j%4+1)*m]=byte(data)
 return arrays
for name in ('Ellis','Boiler','Drill','Hide','Shift','Beacon','Mug','Tools','FP_Boiler','FP_Hide'):
 if os.environ.get("HERO_ONLY") and name!=os.environ["HERO_ONLY"]:continue
 folder=dest/name;folder.mkdir(exist_ok=True,parents=True)
 size=4096 if name in ('Boiler','Ellis') else SIZES[name]
 for a,suffix in zip(atlas(name,size),('BaseColor','Normal','Roughness','Metallic','Paint')):
  Image.fromarray(a).save(folder/f'T_{name}_{suffix}.png',compress_level=2)
 print(name,flush=True)
