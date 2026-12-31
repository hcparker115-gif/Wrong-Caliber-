"""01 material pass. Localised contact wear and tangent-space drape transfer."""
from maps import *
def save(name,layers):
 d=dst/'Maps'/name;d.mkdir(parents=True,exist_ok=True)
 for suffix,img in zip(['BaseColor','Normal','Roughness','Metallic','Paint'],layers):
  assert cv2.imwrite(str(d/f'T_{name}_{suffix}.png'),img[:,:,::-1] if img.ndim==3 else img,[cv2.IMWRITE_PNG_COMPRESSION,1])
def unit(n):return n/np.maximum(1.e-5,np.linalg.norm(n,axis=-1,keepdims=True))
def tex(h):
 gy,gx=np.gradient(h);return unit(np.stack([-gx,gy,np.ones_like(gy)],-1))
def detail():
 m=1024;y,x=np.mgrid[0:m,0:m].astype('f')/m
 r=np.random.default_rng(318)
 h=np.zeros((m*2,m*2,3),'uint8')
 for k in range(4):
  if k==0:
   a=pi*2*x*124;b=pi*2*y*124
   twill=.5+.49*cos((a-b)/4)
   z=.38*(twill*cos(a)+(1-twill)*cos(b))+.097*cos((a-b)/4)
  if k==1:
   a=2*pi*x*74;b=2*pi*y*146
   z=.66*cos(a+.51*sin(b))*(.70+.3*cos(b*.5))+.26*cos(b)+.13*cos(a*.25)
  if k==2:
   a=x*2*pi*63;b=y*2*pi*81
   z=.71*cos(b-2.34*abs(sin(a*.5)))+.48*cos(a)+.12*cos(2*a-b)
  if k==3:
   z=blur(r.normal(size=(m,m)).astype('f'),1.15)*.56+blur(r.normal(size=(m,m)).astype('f'),2.8)*1.06
  z+=.029*r.normal(size=z.shape);h[k//2*m:(k//2+1)*m,k%2*m:(k%2+1)*m]=np.uint8(127.5+tex(z)*127.5)
 d=dst/'Maps'/'Detail';d.mkdir(exist_ok=True)
 cv2.imwrite(str(d/'T_Fibre_Normal.png'),h[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,2])
def atlas(name):
 head=name=='Head';suit=name=='Drill';hide=name=='Leather';m=1536 if suit else 1024
 size=m*4
 arrays=[np.empty((size,size,k),'uint8') if k else np.empty((size,size),'uint8') for k in [3,3,0,0,3]]
 v,u=np.mgrid[0:m,0:m].astype('f')/(m-1);u=(u-.04)/.92;v=1-(v-.04)/.92
 angle=2*pi*(u-.5);edge=np.minimum.reduce([u,v,1-u,1-v])
 rng=np.random.default_rng(9273+int(suit)+2*int(hide))
 def field(n):return cv2.resize(rng.standard_normal((n,n),dtype='f'),(m,m),interpolation=cv2.INTER_CUBIC)
 def read(a):return cv2.remap(a.astype('f'),sat(u)*1023,sat(v)*1023,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
 palette=('221F1D C5841B 4B523C 352621 302E2D 4B4946 926739 302D27 CB8721 141414 666966 312F2E 141415 928471 6F644F C88C30' if head else
 '44493D B27424 505042 48362F 292623 514D43 906737 B39B77 49423A 43483D 42483C 958D7B 45483D 484B3F 704834 796851' if suit else
 '685139 443127 392720 54392C 252220 716F67 946B3C BCA47E 49342A 877253 34251C B9A38A 33241F 75533B 8D4330 281E18').split()
 for j,pal in enumerate(palette):
  a,b,d,e,f=[field(x) for x in (6,21,69,226,m)]
  base=rgb(pal);c=base+(.92*a+1.4*b+1.3*d+1.9*e+1.4*f)[...,None]
  rough=.69+.011*d+.024*b+.016*e;metal=np.zeros_like(u);relief=.019*e+.011*f;mask=np.zeros_like(c)
  trim=sat(.98*g(edge,.024)+.23*d+.17*b-.34)
  dirt=sat(.36*b+.2*d+.22*a-.38)
  if suit and j in (0,2,9,10,12,13,1,11,8,15):
   # Local pigment, no projection of the drawn straps or lighting.
   if j in (0,9,10,12,13):
    sign=-1 if j in (9,12) else 1
    if j==0:z=418-228*v;cx=290;bx=1250;w=79;sy=750;dep=64
    elif j<12:z=394-180*v;cx=290+sign*(157-69*v);bx=1250-sign*(157-69*v);w=26;sy=718;dep=26
    else:z=934-483*v;cx=290+sign*(81-27*v);bx=1250-sign*(81-27*v);w=35+v*13;sy=742;dep=49
    fr=sample(ref,cx+w*sin(angle),z);ba=sample(ref,bx-w*sin(angle),z)
    src=mix(mix(ba,fr,sat(cos(angle)*3+.5)),sample(ref,sy+dep*cos(angle),z),g(cos(angle),.48)*.77)
    c+=np.clip((src-blur(src,2.1))*.39,-9,10)
    with np.load(tmp/f'sculpt{j}.npz') as high:
     clay=read(high['height'][::-1]);nm=read(high['normal'][::-1])
    spot=(g(v-.51,.14)*(.68+.31*cos(angle))+g(v-.878,.105)*sat(-cos(angle))*1.24+g(v-.133,.164)*1.24) if j>=12 else g(v-.12,.15)
    stain=sat(.33*a+.19*b+.104*d+.06*e+.62*spot-.30)
    oil=sat(.48*a+.21*b+.081*d-.13)*(g(v-.716,.139) if j>=12 else g(v-.225,.17))
    c=mix(c,rgb('342B22'),stain*.84);c=mix(c,rgb('211F1B'),oil*.78)
    c+=(np.clip(clay,-3,3)*3.15+2.4*a+1.7*b)[...,None]
    c+=sat(spot*.42+.14*e+.18*b+.19*d-.47)[...,None]*rgb('261E14')
    rough-=.17*oil;rough+=.06*stain
    mask[:,:,0]=255*(1-.84*stain)*(1-.78*oil)
   if j==2:mask[:,:,0]=255*(1-.68*dirt)
   c+=(3.7*a+1.4*b+1.87*e+1.1*f)[...,None]
   c+=trim[...,None]*rgb('15150F')
   if j in (1,11):c*=1-(.071*dirt+.08*trim)[...,None]
   if j==11:rough-=.22;metal+=.18
   if j==8:c*=1-(.14*a+.09*dirt)[...,None]
  if (hide and j in (1,2,3,4,8,10,12,13)) or (suit and j==3) or (head and j==3):
   # Fine irregular hide creases and polished returns, with no straight grain.
   creases=np.zeros_like(u)
   for k in range(17):
    x,y,ang=rng.random(3);ang*=6.28
    dist=(u-x)*cos(ang)+(v-y)*sin(ang)+.0043*b+.002*d
    creases+=g(dist,.0025+.002*(k%2))*g((u-x)*sin(ang)-(v-y)*cos(ang),.075+.07*(k%3))
   rub=sat(.6*g(edge,.052)+.21*b+.117*e+.24*d-.34)
   c=base+(3.9*a+2.3*b+2.2*d+1.5*e+1.54*f-11*creases)[...,None]+rub[...,None]*rgb('201C17')
   c*=1-(.21*dirt+.098*sat(.55*b+.22*d-.4))[...,None]
   rough=.545+.039*b-.154*rub+.057*creases;relief+=.172*rub-.69*creases
   if suit:c=mix(c,rgb('5D5144'),sat(.57*g(v-.52,.36)+.19*b+.14*d)*.68)
   if hide and j==10:
    mud=sat((.56-v)*2.35+.21*b+.14*d+.1*e)
    c=mix(c,rgb('574333')+(6*d+4*e+5*f)[...,None],mud);rough+=.24*mud;relief+=mud*(.21*d+.26*f)
  if hide and j==11:
   stripe=g(v-.173,.013)+.79*g(v-.21,.004)+.64*g(v-.283,.006)
   c=mix(c,rgb('844537'),stripe*.86);c*=1-(.18*dirt+.055*b+.034*d)[...,None]
   relief+=.12*stripe
  if hide and j==0:c+=((5*a+4*b+2.3*d)+7*cos(2*pi*u*25))[...,None];rough+=.05
  if (head and j in (5,6,10,13)) or (not head and j in (5,6)):
   # Fittings use a restrained, isotropic alloy finish. Recesses get oxide.
   rough=.348+.036*b+.023*d+.011*f-.091*trim;metal[:]=.89
   c=base+(1.34*a+1.18*d+.96*e+.8*f)[...,None]+trim[...,None]*rgb('1B1811')
   c*=1-(.13*dirt)[...,None];relief=.004*f+.003*e
   if hide and j==5:
    c=mix(c,rgb('6F4227'),sat(.52*d+.28*e+.23*a-.5)*.57)
  if head and j in (1,2,8,15):
   if j in (1,15):
    src=sample(paint,729+117*u+49*v,223-94*v-57*u);c+=(src-blur(src,7))*.26
   stress=g(edge,.051)+.34*g(v-.23,.06)+.24*g(u-.18,.073)
   pits=.62*b+.41*d+.24*e+.108*f+1.34*stress+.25*a
   steel=sat(7.6*(pits-1.27));under=sat(8*(pits-1.01));edgecoat=sat(7*(pits-.93))-under
   c=mix(c,rgb('7B6141'),under);c=mix(c,rgb('393936')+(4*e+7*d)[...,None],steel)
   c+=edgecoat[...,None]*rgb('493A22')
   c*=1-(.14*dirt)[...,None];metal=.025+.864*steel
   rough=.48+.04*b-.155*steel;relief+=.51*edgecoat-1.21*under-.51*steel
   mask[:,:,0 if j==2 else 1]=255*(1-under)*(1-.74*dirt)
  if head and j in (4,11):c+=((1.6*d+.58*e+2*b)+trim*5)[...,None];rough-=.13
  if head and j==7:
   scratch=np.zeros_like(u)
   for k in range(17):
    x,y,z=rng.random(3);scratch+=g((v-y)-(u-x)*(z-.5)*2,.00068)*g(u-x,.054)
   c=rgb('241F19')+scratch[...,None]*rgb('977855')+(.58*f+.68*b)[...,None]
   rough=.064+.009*b+.46*scratch;relief=.008*f+.23*scratch
  if suit and j==14:
   src=sample(ref,462+16*u,438+33*v);c+=np.clip(src-blur(src,8),-15,15)*.63+(3*a+4*d+2*e)[...,None];rough-=.07
  if hide and j==14:
   # Mottled old grey enamel with nicks running down to the steel at the lip.
   chips=sat(3.8*(.54*b+.37*d+.23*e+.17*f+.91*g(edge,.055)-1.02))
   c=mix(rgb('857D6C')+(5*a+4*b+3*d+2*e)[...,None],rgb('46392D')+(7*b+7*e)[...,None],chips)
   rough=.34+.071*b+.18*chips;metal=.46+.41*chips;relief-=.6*chips
  if suit and j in (0,2,9,10,12,13,15):
   c*=rgb('B3A19A')/255
   # Irregular faded stress spots, with sparse chalk transfers on raised fibres.
   fade=sat(.49*a+.34*b+.49*d+.32*e+.26*f-1.04)
   c+=fade[...,None]*rgb('382E20')
  if suit and j in (1,11,8):c*=.83
  if head and j==13:c=rgb('CFBFA3')+(.9*e+1.1*d)[...,None];rough=.131+.015*d;metal[:]=.975
  if head and j in (1,8,15,2):
   pit=sat(6*(.41*d+.4*e+.12*f+.14*b+.48*g(edge,.056)-1.13))
   c=mix(c,rgb('413B31')+(5*d+6*f)[...,None],pit)
   relief-=pit*.64;mask*=1-pit[...,None];metal=np.maximum(metal,pit*.96)
   if j!=2:c*=rgb('E3CB9F')/255
  if head and j in (4,11):
   c*=.73;c+=sat(.46*d+.32*b+.37*e+.2*f-.98)[...,None]*rgb('554639')
  if head and j==0:
   c*=.73;c+=((3*b+2.3*d+2.7*e)+3*cos(2*pi*u*93))[...,None]
   relief+=.23*cos(2*pi*u*93)*sin(2*pi*v*80)
  if hide and j in (1,2,3,8,10,12,13):
   c*=.82;c+=sat(.65*g(edge,.045)+.26*b+.39*d+.25*e+.14*f-.76)[...,None]*rgb('483424')
  normal=tex(relief)
  if suit and j in (0,9,10,12,13):
   normal=unit(np.dstack([normal[:,:,:2]+nm[:,:,:2]*.8,np.maximum(.26,nm[:,:,2])]))
  for arr,img in zip(arrays,(c,127.5+127.5*normal,rough*255,metal*255,mask)):
   arr[j//4*m:(j//4+1)*m,j%4*m:(j%4+1)*m]=np.uint8(np.clip(img,0,255))
 save(name,arrays);print(name,size,flush=True)
if __name__=='__main__':
 detail()
 for name in sys.argv[-1].split('_')[1:]:atlas(name)
