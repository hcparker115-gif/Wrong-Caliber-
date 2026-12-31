"""Registered colour samples, local lighting removal and relief projection for 01."""
from pathlib import Path
import os,sys,cv2,numpy as np
from scipy.spatial import Delaunay
from numpy import sin,cos,pi,exp,sqrt,abs
cv2.setNumThreads(2)
root=Path(__file__).resolve().parents[2];dst=root/'ExportHero3';proof=root/'Concepts/Hero'
tmp=Path(os.environ['TEMP'])/'wc3';tmp.mkdir(exist_ok=True)
ref,paint=[cv2.imread(str(proof/f))[:,:,::-1].astype('f') for f in ['Hero3_reference.png','masks_1.png']]
def sat(x):return np.clip(x,0,1)
def g(x,r):return exp(-(x/r)**2)
def rgb(s):return np.array(list(bytes.fromhex(s)),dtype='f')
def mix(x,y,k):return x+(y-x)*k[...,None]
def blur(x,s):return cv2.GaussianBlur(x,(0,0),s)
def sample(im,x,y):
 a,b=np.broadcast_arrays(x,y);return cv2.remap(im,a.astype('f'),b.astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def remove_light(src,base):
 low=blur(src,16);l=low@np.array([.30,.60,.10],'f')
 # Keep chromatic variation and work marks, suppress large directional highlights.
 return base+(src-low)*.76+(low-l[...,None]-(base-base.mean()))*.31+(l-np.median(l))[...,None]*.19
def perforations():
 circles=[(0,0)]
 for n in range(1,5):
  for k in range(6*n):
   a=k*pi/(3*n)+.18*n;circles.append((cos(a)*6.14*n,sin(a)*6.14*n))
 pts=[(28.4*cos(i*pi/32),28.4*sin(i*pi/32)) for i in range(64)]
 for x,y in circles:
  pts.extend([(x+2.13*cos(i*pi/5),y+2.13*sin(i*pi/5)) for i in range(10)])
 pts=np.array(pts);tri=Delaunay(pts).simplices
 holes=(tri-64)//10;tri=tri[(np.ptp(holes,axis=1)>0)|(holes[:,0]<0)]
 np.savez(tmp/'perforated.npz',points=pts,faces=tri,centers=circles)
def bake(atlas):
 head=atlas=='Head';suit=atlas=='Drill';size=4096 if head or suit else 2048;m=size//4
 rng=np.random.default_rng(731+int(head)+2*int(suit))
 pal=('292422 C28A36 526258 46342B 322E2D 414044 A47E4B 777573 BD8731 211D1B 827B71 403939 161516 C2A076 AE8F63 C08B3B' if head else
 '464D40 BF802D 575746 684630 2A2624 72706A A98048 D9B688 5D5143 474B40 454D40 B1A48B 44493C 454B3E 89583F 927E65' if suit else
 '82684D 594030 473224 704933 29231F 716D64 AF8550 D7AF7B 523624 8A7152 594132 C1A789 4B382E 8C674B 995038 221D1C').split()
 arrays=[np.empty((size,size,k),'uint8') if k else np.empty((size,size),'uint8') for k in [3,3,0,0,3]]
 v,u=np.mgrid[0:m,0:m].astype('f')/(m-1);u=(u-.04)/.92;v=1-(v-.04)/.92
 edge=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))
 def field(n):return cv2.resize(rng.standard_normal((n,n),dtype='f'),(m,m),interpolation=cv2.INTER_CUBIC)
 def weave(scale):return sin(2*pi*scale*u+sin(2*pi*scale*v)*.48)*cos(2*pi*scale*v)+.52*sin(4*pi*scale*v)
 for j,c in enumerate(pal):
  a,b,d,e,f=[field(k) for k in [7,21,68,m//3,m]]
  base=rgb(c);color=base*(1+(.053*a+.04*d+.051*e+.088*f)[...,None]);height=.054*f+.05*e
  rough=.64+.046*b+.049*e+.035*f;metal=np.zeros_like(f);tag=None
  soil=sat(.22*a+.19*d+.12*e-.35);chip=np.zeros_like(f)
  if head and j in (1,2,8,15):
   tag=0 if j==2 else 1
   if j in (1,15):
    # Dome meridians. Map worn enamel from the left and trailing quadrants of the painting.
    src=sample(paint,729+117*u+49*v,223-94*v-57*u)
    color=remove_light(src,base)*.6+color*.4
   stress=g(edge,.054)+.47*g(v-.18,.07)+.32*g(u-.23,.024)
   pits=.52*b+.68*d+.59*e+.26*f
   pits+=.31*g(v-.39,.21)+.18*g(v-.68,.13)
   chip=sat(3.85*(pits+stress*.94-1.08))
   primer=sat(3.1*(pits+stress*.94-.90))
   color=mix(color,rgb('8E7253'),primer);color=mix(color,rgb('615E59')+(18*f+12*d)[...,None],chip)
   shine=sat((1.25*g(edge,.022)+.33*d+.23*f-.60)*1.9)
   color=mix(color,rgb('B0A48C'),shine);metal=sat(.08+.84*chip+.88*shine)
   color*=.84; height+=-1.18*primer-.84*chip+.072*d;rough-=.032+.24*shine
   chip=sat(chip+primer+shine)
  if head and j==0:
   # Raised alternating loops and the valleys between their wales.
   loop=sin(2*pi*(v*149-abs(sin(u*93*pi))*.43))
   nap=.72*loop+.83*cos(186*pi*u)+.22*weave(182)
   color+=((nap*5.1+2*b+3*d+3.9*f)[...,None]);height+=.39*nap;rough+=.18
  if head and j in (4,11):
   src=sample(paint,964+83*u,503+63*v-18*u)
   color=mix(color,remove_light(src,base),.55+f*0)
   color+=sat(.51*d+.73*e+.32*f+.42*b-1.43)[...,None]*rgb("5C4630")
   height+=.085*d+.093*e;rough-=.11
  if (head and j==3) or (not head and j in (1,2,3,4,8,10,12,13) and not suit) or (suit and j in (3,8)):
   crease=np.zeros_like(f)
   for k in range(8):
    p=.08+.117*k+.035*sin(10*u+k)+.04*a+.11*(u-.5)*(-1)**k
    crease+=g(v-p,.0045+.001*(k%3))*g(u-(.15+.1*k),.178)
   rub=sat(.76*g(edge,.037)+.12*b+.17*e+.07*f+.17*crease)
   color=base+(.8*base*(.086*a+.11*e+.11*f-.27*crease)[...,None])+rub[...,None]*rgb('3D3121')
   rough-=.065+.21*rub;height-=.45*crease-.12*rub
   if not head and not suit:
    col=sample(paint,182+69*u,826+53*v)
    color=mix(color,remove_light(col,base),.22+0*f)
  if j in ((5,6,10,13) if head else (5,6)):
   metal[:]=.88;rough-=.29;buff=sat(g(edge,.072)+.1*a+.23*e+.17*f)
   color+=buff[...,None]*rgb('433729');soil+=sat(.24*b+.21*e-.37)
   if j==5 and not head:
    rust=sat(.54*d+.33*e+.22*b-.21);color=mix(color,rgb('774428'),rust*.69);height+=rust*.25
  if head and j==7:
   color[:]=rgb('423B30');scratch=np.zeros_like(f)
   for _ in range(56):
    q,k,r=rng.random(3);scratch+=g((v-q)-(u-k)*(r-.5)*1.3,.00089)*g(u-k,.054)
   scratch+=sat(.52*d+.63*e+.57*f-.96)*.68
   color+=scratch[...,None]*rgb('B3966F')
   rough=.205+.04*b+.024*f+.72*scratch;height=.071*f+.46*scratch;soil*=0
  if head and j==9:
   mesh=(cos(178*pi*u)+cos(178*pi*v))*.5;height+=.37*mesh;color+=mesh[...,None]*16
  if (suit and j in [0,1,2,7,8,9,10,11,12,13,15]) or (atlas=='Leather' and j in [0,7,9,11]):
   canvas=weave(148 if m>600 else 78);height+=.161*canvas
   color+=canvas[...,None]*4.5
   if suit and j in [0,2,9,10,12,13]:
    tag=0;angle=(u-.5)*2*pi
    if j!=2:
     sign=-1 if j in (9,12) else 1
     # Back, profile and front projector coordinates are measured on the turnaround.
     if j==0:z=418-228*v;cx=290;bx=1250;width=79;sy=750;dep=64
     elif j<12:z=394-180*v;cx=290+sign*(157-69*v);bx=1250-sign*(157-69*v);width=26;sy=718;dep=26
     else:z=934-483*v;cx=290+sign*(81-27*v);bx=1250-sign*(81-27*v);width=35+v*13;sy=742;dep=49
     fr=sample(ref,cx+width*sin(angle),z);ba=sample(ref,bx-width*sin(angle),z);profile=sample(ref,sy+dep*cos(angle),z)
     src=mix(mix(ba,fr,sat(cos(angle)*3+.5)),profile,g(cos(angle),.48)*.77)
     # Remove the photographed contents of pockets, stripes and strap shadows.
     # Only local high-frequency pigment survives in areas covered by separate geometry.
     fine=(src-blur(src,1.38))@np.array([.31,.57,.12],'f')
     linen=sample(paint,173+42*u,484+38*v)
     mottled=(linen-blur(linen,8))@np.array([.31,.57,.12],'f')
     clean=np.clip(.40*fine+.61*mottled,-14,18)
     color+=clean[...,None]*.64
     oil=sat(.34*b+.28*a+.14*d+.09*e-.51)*(g(v-.71,.24) if j>=12 else g(v-.21,.24))
     dust=sat(.47*b+.46*d+.57*e+.54*f-1.02)*(.65 if j>=12 else .58)
     color=mix(color,rgb('201D17'),oil*.82);color=mix(color,rgb('B09670'),dust*.74)
     height+=dust*.13-.095*oil;soil+=oil
     if (tmp/'panels.npz').exists():
      with np.load(tmp/'panels.npz') as packed:
       panel=packed[str(j)];q=cv2.remap(panel,(u*panel.shape[1]).astype('f'),(sat(v)*(panel.shape[0]-1)).astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
      h=q[:,:,2];fold=np.zeros_like(h)
      for k,z0 in enumerate(([1077,1096,1128,1190,1390] if j==0 else [1081,1109,1137,1163,1192,1288] if j<12 else [151,174,213,239,468,507,752,813,864])):
       ds=h-z0-17*sin(angle+.9*k)-9*sin(2*angle+k)
       fold+=(g(ds,5.2)-.7*g(ds-7,8.4))*(.58+.37*cos(3*angle+k))
      seam=g(abs(u-.5)-.25,.0027);stitch=seam*(sin(v*316*pi)>.18)
      height+=2.8*fold+.47*seam+.54*stitch
      color*=1+(.14*fold+.12*seam+.17*stitch)[...,None]
   if suit and j==1:tag=None # protected visibility tape
   if suit and j==11:rough-=.23;metal+=.31
   if atlas=='Leather' and j==11:
    color*=1-.53*(g(u-.18,.011)+g(u-.224,.005)+g(u-.83,.009))[...,None];color[:,:,0]+=29*g(u-.18,.012)
  if suit and j==14:
   skin=sample(ref,462+15*u,438+32*v);color=mix(color,remove_light(skin,base),.53+0*a)
   height=.051*f+.022*e;rough-=.08
  if atlas=='Leather' and j in (0,1,2,3,4,8,10,12,13):
   rub=sat(.74*g(edge,.059)+.23*b+.25*e+.32*d-.34)
   color*=rgb('978F9B')/255
   color+=rub[...,None]*rgb('594434')
   height+=.28*rub
  if atlas=='Leather' and j==5:color+=rgb('463D2D')
  if head and j in (0,3,4,5,6,11,12):color*=.73;rough+=.06
  if suit and j in (0,2,9,10,12,13):
   color*=rgb('B59C87')/255
   color+=sat(.75*e+.62*f+.53*d+.4*b-1.75)[...,None]*rgb('54422B')
  if suit and j in (3,8,15):
   color*=.6
   color+=sat(.59*d+.62*e+.42*f+.3*b-.88)[...,None]*rgb('574834')
  if suit and j in (1,11):color*=.78
  if head and j in (5,6,10,13):
   color+=sat(.57*d+.72*e+.33*f-1.24)[...,None]*rgb('726F65')
   color*=1-.28*sat(.42*a+.5*b+.3*d)[...,None]
  if head and j in (1,2,4,5,6,8,11,15):
   wear=sat(.65*e+.47*d+.49*b+.34*f+.85*g(edge,.054)-1.1)
   color+=wear[...,None]*rgb('735735')
   if j==11:color*=rgb('938A87')/255
   if j==2:
    color*=rgb('B1BB7C')/255
    color[:,:,0]+=7
   if j==8:color+=rgb('231400')
   height+=wear*.43
  if atlas=='Leather' and j==0:
   ribbing=cos(96*pi*u+sin(v*21)*.62)*sin(408*pi*v)
   color=rgb('624C36')+(ribbing*17+e*8+d*6+b*4)[...,None];height=.4*ribbing+.13*d
  if suit and j==14:color*=.80;color+=((e*4+d*6+b*5+a*5)+sat(e+.45*f-1.47)*14)[...,None]
  if suit and j==15:color*=.84
  soil=sat(soil)
  color*=1-.47*soil[...,None];metal*=1-.74*soil
  gy,gx=np.gradient(height);n=np.stack([-gx,gy,np.ones_like(gy)],2);n/=np.linalg.norm(n,axis=-1,keepdims=True)
  mask=np.zeros_like(n)
  if tag is not None:mask[:,:,tag]=255*(1-soil)*(1-chip)
  for dest,vals in zip(arrays,(color,127.5+n*127.5,rough*255,metal*255,mask)):
   dest[j//4*m:(j//4+1)*m,j%4*m:(j%4+1)*m]=np.uint8(np.clip(vals,0,255))
 folder=dst/'Maps'/atlas;folder.mkdir(parents=True,exist_ok=True)
 for k,im in zip(['BaseColor','Normal','Roughness','Metallic','Paint'],arrays):
  assert cv2.imwrite(str(folder/('T_'+atlas+'_'+k+'.png')),im[:,:,::-1] if im.ndim==3 else im,[cv2.IMWRITE_PNG_COMPRESSION,2])
 print(atlas,flush=True)
if __name__=='__main__':
 perforations()
 for v in sys.argv[1].split('_')[1:]:bake(v)
