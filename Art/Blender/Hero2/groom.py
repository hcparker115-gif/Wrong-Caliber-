"""Generate alpha textures and root individual cards on the current high sculpt."""
from build import *
def groom():
 rng=np.random.default_rng(71955);R=rng.uniform
 data=np.load(cache/'hair.npz');p=np.load(cache/'sculpt3.npz')['hi']
 root=data['field'];tone=data['tone'];nm=data['normal']
 # Measure one coiled lock in card-local coordinates and irregularly interleave its filaments.
 size=256;sheet=np.zeros((size*4,size*4,4),'uint8')
 for j in range(4):
  for k in range(4):
   base=rgb([36,31,29]);img=np.zeros((size,size,4),'uint8')
   img[:,:,:3]=base[::-1];t=np.linspace(0,1,43)
   for h in range([82,38,30,28][j]):
    if j==0:
     a=R(0,6.28)+R(3.5,11)*t;rad=R(.047,.198)
     x=R(.265,.74)+rad*np.cos(a)*(.57+.43*t);y=R(.12,.39)+t*R(.3,.55)+rad*np.sin(a)
    else:
     x0=R(.1,.9);slant=R(-.18,.18)
     x=x0+slant*t+.055*np.sin(t*3+R(0,6.28))
     y=R(.045,.34)+R(.38,.7)*t
    pts=(np.stack([x,1-y],1)*size).astype('i')
    shade=base+R(-13,17)
    if rng.random()<[.055,.13,.07,.42][j]:shade+=R(33,106)
    cv2.polylines(img,[pts],False,tuple(int(c) for c in [*shade[::-1],R(165,255)]),[3,3,3,4][j],cv2.LINE_AA)
   y,x=np.mgrid[:size,:size]/size
   fade=sat((.48**2-(x-.5)**2-(y-.5)**2)*16)
   img[:,:,3]=np.uint8(img[:,:,3]*fade)
   sheet[j*size:(j+1)*size,k*size:(k+1)*size]=img
 folder=out.parent/'Groom';folder.mkdir(exist_ok=True)
 cv2.imwrite(str(folder/'T_Groom_Fibres.png'),sheet)
 points=[];coords=[];faces=[]
 def card(o,n,dir,sz,kind):
  origin=len(points);across=unit(np.cross(n,dir));tan=unit(np.cross(across,n))
  length=sz;w=sz*R(.73,1.19)
  tilt=R(.13,.9) if not kind else R(.13,.28)
  up=unit(tan+n*tilt)
  col=int(rng.integers(4))
  for i,j in [(0,0),(1,0),(1,1),(0,1)]:
   points.append(o+across*w*(i-.5)+up*length*(j-.25)+n*(.12 if kind else R(-.25,1.3)))
   coords.append(((col+.02+.96*i)*.25,1-(kind+.98-.96*j)*.25))
  faces.append([origin,origin+1,origin+2,origin+3])
 area=np.linalg.norm(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)),axis=-1)
 wgt=area*root**2
 for i in rng.choice(root.size,2050,p=wgt.flatten()/wgt.sum(),replace=False):
  r,c=np.unravel_index(i,root.shape);n=nm[r,c];o=p[r,c]
  direction=unit(rng.normal(0,1,3)*.68+rgb([-.6,0,-.5]))
  card(o,n,direction,R(12,21)*(.69+.31*root[r,c]),0)
 for kind,count in [(1,172),(2,132),(3,380)]:
  for k in range(count):
   sign=rng.choice([-1,1])
   if kind==1:
    y=R(1,49);d=224+13*(y/49)**2+R(-1.7,4.9);direc=[0,sign*R(.25,.81),-1];sz=R(6,11)
   elif kind==2:
    y=R(17,79);d=135-7*g(y-48,25)+R(-1.4,3.3);direc=[0,sign,-.25+(55-y)*.024];sz=R(6,10)
   else:
    y=R(0,50);d=R(297,326)-.007*y*y;direc=[0,R(-.45,.45),-1];sz=R(5,10)
   r=int((d-8)*1151/832);q=p[r,512:669,1];c=512+sign*int(np.argmin(abs(q-y)))
   n=nm[r,c];card(p[r,c],n,rgb(direc),sz,kind)
 np.savez(cache/'groom.npz',points=np.array(points),coords=np.array(coords),faces=np.array(faces))
 print(len(faces),'cards')
if __name__=='__main__':groom()
