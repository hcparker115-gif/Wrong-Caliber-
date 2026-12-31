"""Ellis II. All measurements are pixels of Hero2_reference at 0.735 mm per pixel.
X points towards the nose, Y viewer right, D down from crown. One periodic surface chart."""
import os,sys
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='1')
from pathlib import Path
import numpy as np,cv2,json
from scipy.interpolate import PchipInterpolator
from numpy import exp,cos,sin,abs,sqrt,pi,maximum,minimum,clip
cv2.setNumThreads(2)
HERE=Path(__file__).resolve().parent
art=HERE.parents[1];out=art/'ExportHero2'/'Ellis';out.mkdir(exist_ok=True)
proof=art/'Concepts'/'Hero'
cache=Path(os.environ['TEMP'])/'wc2_ellis';cache.mkdir(exist_ok=True)
stage=int(sys.argv[1]) if len(sys.argv)>1 else 1
def g(t,r):return exp(-(t/r)**2)
def sat(t):return clip(t,0,1)
def ease(t):
 t=sat(t);return t*t*(3-2*t)
def spline(x,knots,values):
 return PchipInterpolator(knots,values)(x).astype('f')
def unit(x):return x/maximum(1e-8,np.linalg.norm(x,axis=-1,keepdims=True))
def dot(x,y):return np.sum(x*y,axis=-1)
def smax(a,b,k):return maximum(a,b)+maximum(k-abs(a-b),0)**2/(4*k)
def rgb(t):return np.array(t,dtype='f')
# A fused extruded ellipse field describes the ear, with its deep relief on the solid.
def pinna(x,d,y):
 h=(d-209)/42
 w=(x+6-10*h)/31
 r=sqrt(h*h+w*w)
 ridge=6*g(r-.795,.113)*(1-.63*ease((h-.52)*3))
 hollow=-8*g(w-.20,.40)*g(h-.05,.49)-4*g(w+.33,.21)*g(h+.23,.56)
 crus=5.8*g(w+.21+.33*sin((h+.36)*4.5),.158)*g(h,.57)
 crus+=4.1*g(h+.36+w*.8,.133)*g(w-.08,.34)
 tragus=7.1*g(w-.62,.19)*g(h-.095,.23)+4*g(w-.255,.23)*g(h-.38,.147)
 relief=(ridge+hollow+crus+tragus)*ease((1-r)*5)
 # Signed distance along the lateral axis. The union never opens an acoustic canal.
 crest=94.3+25.4*sqrt(maximum(.006,1-r*r))-4*h-6*w+relief-68*maximum(r-.995,0)
 return smax(y,crest,7.5),r
def features(w,d,s):
 # Forehead, supraorbital ridge, zygomatic arch and submalar plane.
 def f(y,z,ry,rz):return g(w-y,ry)*g(d-z,rz)
 dx=6*f(0,107,69,51)+10*f(47,134,35,12)+6*f(11,133,15,17)
 dx+=-13*f(48,157,31,19)-8*f(86,145,20,29)+9*f(69,185,25,19)
 dx+=-9*f(76,223,21,24)+3*f(66,263,16,27)+6.5*f(35,204,24,19)
 dx+=-2.9*f(32+.56*(d-214),231,4.5,25)+4.6*f(43+.51*(d-214),221,10,29)
 # Sculpted continuous upper and lower lids, scleral bed and pressure folds.
 a=(w-48)/22.3;mid=159.5-1.05*a+s*.57
 t=d-mid;r=sqrt(a*a+((t+.55)/(7.1 if np.isscalar(t) else np.where(t<0,7.5,6.25)))**2)
 v=maximum(.0,1-a*a)**.68
 l=t+v*7.55;b=t-v*6.32
 orb=7.4*f(47,158,20,13)+3.4*f(45,166,29,9)
 orb+=g(a,1.04)*(5.3*g(l+1.9,3.15)-2.3*g(l+7.4,1.6)+3.9*g(b-1.5,2.8)-1.7*g(b-6.2,2.25))
 orb+=2.5*f(49,175,18,5)-2.2*f(58,179+.22*(w-55),23,3.3)
 dx+=orb
 # Bridge joins the brow. Paired alae and bulb meet by smooth union, with two scooped blind recesses.
 bridge=21*f(0,177,12.7,33)+10*f(0,189,21,25)
 tip=28.4*f(0,201,19.5,14.6)+9.5*f(0,211,8,8)
 wing=21.2*f(24,205,12.4,12.4)
 nose=bridge+smax(tip,wing,3.6)-.9
 nostril=g(w-19.5,8.4)*g(d-210.3-.12*(w-19),3.6)
 nose-=7.3*nostril+3.2*f(36,209,2.9,10)+2.6*f(23,219,15,2.3)
 dx+=nose
 # Philtrum, bowed upper lip, sealed vermilion line, lower pad, mentalis.
 dx+=7*f(0,235,49,29)+2.5*f(7,229,4,12)-2*f(0,229,4,8)
 line=253.6+2.1*(w/43)**2-1.7*g(w-14,11)+.53*s
 m=d-line
 dx+=(7.3*g(m+6.6,5.85)+8.1*g(m-5.7,6.3)-3.4*g(m,1.6))*g(w,35)
 dx+=-4.2*f(44,255,6,7)-5.2*f(0,274,28,6.4)+9.8*f(0,301,29,22)
 dx+=s*(1.1*f(49,191,26,32)-.55*f(21,237,19,15)+.66*f(22,120,22,24))
 return dx,nostril,line,r
def form(u,d,fine=False):
 u,d=np.broadcast_arrays(np.asarray(u,dtype='f'),np.asarray(d,dtype='f'))
 a=abs(u);s=np.where(u<0,-1.,1.).astype('f')
 # The transverse skull sections are constrained by both profile and front tracings.
 z=[8,11,19,35,53,74,98,122,144,158,173,188,204,220,237,254,271,284,299,313,322,330,335,342,352,368,388,410,424]
 width=[2,26,48,73,92,101,106,106,104,103,102,102,99,96,93,89,86,84,82,81,80,79,79,79,79,80,85,108,123]
 front=[23,54,80,106,126,139,145,147,148,145,146,149,152,158,165,175,171,171,169,165,156,134,99,93,92,89,78,70,64]
 rear=[20,-11,-48,-84,-105,-120,-128,-133,-134,-133,-130,-125,-117,-109,-99,-91,-84,-79,-76,-74,-73,-73,-74,-75,-77,-79,-84,-99,-113]
 w=spline(d,z,width);xf=spline(d,z,front);xb=spline(d,z,rear)
 th=spline(a,[0,35,70,88,115,150,180,220,280,350,400],[0,.343,.741,.980,1.179,1.371,1.57,1.829,2.196,2.704,pi])
 ca=cos(th);sa=sin(th);c=(xf+xb)*.5
 x=c+(xf-xb)*ca*.5
 y=w*sa
 k=ease((a-75)/60)
 # Shift the lower mandibular angle back and into the neck instead of scaling a tube.
 x-=18*g(d-304,30)*g(a-117,44)
 x+=5.2*g(a-46,32)*g(d-172,53)
 # Corrections measured against the orthographic profile. Round out the hair-bearing occiput.
 x-=ease((a-200)/130)*(17*g(d-209,77)+4*g(d-155,44))
 x-=g(a,75)*(6*g(d-80,61)+4.1*g(d-166,38))
 x+=g(a,41)*(6.5*g(d-218,7.7)+3.7*g(d-246,8.8)+10.7*g(d-275,9.4))
 x+=g(a,38)*(13.4*g(d-324,7.3)+5.9*g(d-380,38))
 # Masked lower jaw blend sweeps up toward the ear rather than forming a horizontal ledge.
 x-=18*g(a-85,40)*g(d-319,16)
 y+=ease((158-d)/89)*g(d-91,65)*sa*5.6 + g(d-137,41)*g(a-166,49)*5.8
 y-=5*g(d-314,16)*g(a-108,45)
 y+=2.7*g(d-363,36)*g(a-93+(d-340)*.8,14)
 x+=4.4*g(d-358,12)*g(a,24)
 x+=9*g(d-312,19)*g(a,24)+4.4*g(d-275,13)*g(a,38)
 # Evaluate only the facial quadrant.
 ix=(a<160)&(d>36)&(d<336)
 xx=x.copy();dd=d.copy()
 dy=ease((d[ix]-36)/47)*ease((335-d[ix])/17)*ease((152-a[ix])/57)
 dz,ns,line,r=features(y[ix],d[ix],s[ix])
 xx[ix]+=dz*dy
 xx[ix]-=4.8*g(d[ix]-201,11)*g(y[ix],12)*dy
 # A strictly sealed globe bed. The exposed spherical sector is part of the same skin
 # surface and the surrounding lids roll over its perimeter before they join the orbit.
 eyeY=y[ix]-48;eyeD=d[ix]-159.5+s[ix]*-.57+eyeY*.046
 # The tangent of the globe meets the canthi below the brow.
 globe=110.8+sqrt(maximum(.1,24.0**2-eyeY**2-eyeD**2))-.36*eyeY
 socket=sqrt((eyeY/21.8)**2+(eyeD/7.0)**2)
 surface=xx[ix];rim=ease((1.29-socket)/.47)*ease((22-abs(eyeY))/11.5)
 xx[ix]=surface+(globe-surface)*rim+g(socket-1.10,.208)*1.32*ease((23-abs(eyeY))/7.5)
 dd[ix]+=dy*(2.8*g(y[ix],18)*g(d[ix]-205,12)-1.4*ns)
 iy=(a>110)&(a<250)&(d>145)&(d<272)
 y[iy],_=pinna(x[iy],d[iy],y[iy])
 return np.stack([xx,y*s,-dd],-1).astype('f')

def topology():
 # Retopologize through the inverse chart of the fused surface. Replace grid rectangles
 # with concentric orbital and orbicularis oris loops, sharing each boundary vertex.
 xs=np.r_[np.arange(0,121,5),np.arange(126,155,7),np.arange(157,229,2.5),np.arange(231,251,6),np.arange(256,400,12)]
 xs=np.unique(np.r_[-400,-xs[:0:-1],xs])
 ds=np.unique(np.r_[8,10,14,20,29,40,54,70,85,100,112,120,np.arange(125,200,5),np.arange(200,221,2),225,np.arange(230,276,5),281,287,293,299,305,311,317,321,325,329,332,335,338,343,350,361,375,390,404,416,424])
 points=[];ids={};faces=[]
 def pt(u,d):
  t=(float(u),float(d));t=(-400.,t[1]) if u==400 else t
  if t not in ids:ids[t]=len(points);points.append(t)
  return ids[t]
 features=[(-80,-15,140,180), (15,80,140,180),(-60,60,230,275)]
 for i,u in enumerate(xs):
  for j,d in enumerate(ds[:-1]):
   if any(l<=u<r and top<=d<bot for l,r,top,bot in features):continue
   v=xs[i+1] if i+1<len(xs) else 400;e=ds[j+1]
   faces.append([pt(u,d),pt(u,e),pt(v,e),pt(v,d)])
 for l,r,top,bot in features:
  u=xs[(xs>=l)&(xs<=r)];d=ds[(ds>=top)&(ds<=bot)]
  rect=[(x,top) for x in u[:-1]]+[(r,y) for y in d[:-1]]+[(x,bot) for x in u[:0:-1]]+[(l,y) for y in d[:0:-1]]
  oral=l==-60;cy=254 if oral else 159.5;cx=0 if oral else np.sign(l)*48
  a=np.array([np.arctan2((y-(top+bot)*.5)/(bot-top),(x-(l+r)*.5)/(r-l)) for x,y in rect])
  prev=[pt(*p) for p in rect];rr=np.array(rect)
  for f in ([1.35,1.19,1.02,.89,.73,.54,.36,.18] if oral else [1.38,1.2,1.05,.94,.8,.59,.36,.17]):
   x=cx+(40 if oral else 21.7)*cos(a)*f
   if oral:y=cy+14.1*sin(a)*f+1.55*cos(a)**2*f-1.42*g(abs(x)-14,11)
   else:y=cy+7.0*np.sign(sin(a))*abs(sin(a))**1.33*f-1.05*cos(a)*np.sign(l)
   coord=np.stack([x,y],-1)
   if f>1.1:coord+=(rr-coord)*(.44 if f>1.3 else .16)
   cur=[pt(*p) for p in coord]
   for k in range(len(prev)):faces.append([prev[k-1],cur[k-1],cur[k],prev[k]])
   prev=cur
  center=pt(cx,cy)
  for k in range(len(prev)):faces.append([prev[k-1],center,prev[k]])
 for d in [8,424]:
  ring=[pt(x,d) for x in xs]
  faces.append(ring if d==8 else ring[::-1])
 uv=np.array(points,'f')
 return uv,faces

def write(name,a):
 if a.ndim==3:a=a[:,:,::-1]
 assert cv2.imwrite(str(out/('T_Ellis_'+name+'.png')),np.uint8(clip(a,0,255)),[cv2.IMWRITE_PNG_COMPRESSION,2])
def build():
 uv,faces=topology()
 print('retopo',len(uv),len(faces),flush=True)
 ref=cv2.imread(str(proof/'Hero2_reference.png'))[:,:,::-1].astype('f')
 assert ref.shape==(1024,1536,3)
 # Dense, fused relief sampled in its intrinsic chart, independent of the retopology.
 h=1152;w=2048
 u,d=np.meshgrid(np.linspace(-400,400,w,endpoint=False,dtype='f'),np.linspace(8,424,h,dtype='f'))
 surface=form(u,d)
 x,y,nd=surface.transpose(2,0,1)
 def sample(xx,yy):
  return cv2.remap(ref,xx.astype('f'),yy.astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
 def blur(v,s):return cv2.GaussianBlur(v,(0,0),s)
 def mix(a,b,k):return a+(b-a)*k[...,None]
 def texSample(a,uv):
  return cv2.remap(a,((uv[:,0]+400)*w/800).astype('f'),((uv[:,1]-8)*(h-1)/416).astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).reshape(-1,3)
 # Reproject reference photographs from their fitted camera frames. Suppress illumination
 # with a low spatial frequency log-ratio and preserve local freckles and beard values.
 aw=abs(u);yy=abs(y)
 fx=210.5+y+3*g(d-201,95)+.6*g(d-162,18)*np.sign(y)
 fy=d+1.4*g(d-202,22)*g(yy,32)
 front=sample(fx,fy)
 sx=936+x;sy=d+4.6*g(d-222,125)
 sx=minimum(sx,1033+4*g(d-171,35))
 side=sample(sx,sy);back=sample(1342-y,d)
 fw=ease((aw-76)/52)
 # Lock the back view to the nape, excluding the studio field beneath the hair.
 back=sample(1342-clip(y,-75,75),minimum(d,411))
 col=mix(mix(front,side,fw),back,ease((aw-241)/70))
 # The detailed ear inset drives a posed, local orthographic projection on both ears.
 ew=(x+6-(d-209)*.238)/31
 eh=(d-209)/42
 er=sqrt(ew**2+eh**2)
 ear=sample(915+ew*126+eh*28,718+eh*189)
 eweight=ease((1.14-er)*4.8)*ease((aw-118)/29)*ease((267-aw)/20)
 col=mix(col,ear,eweight*.96)
 hairline=spline(aw,[0,32,53,72,88,106,132,147,170,205,220,238,278,330,400],[51,48,57,74,104,137,181,166,156,175,208,242,275,293,303])
 hairline+=2*sin(u*.24)+1.3*sin(u*.65)+.69*cos(u*1.23)
 nap=ease((hairline-d+3)/7)*(1-ease((1.28-er)*4)*ease((aw-110)/23)*ease((255-aw)/24))
 face=ease((125-aw)/45)
 eyes=g(yy-48,24)*g(d-159,10)*face
 beard=sat(g(yy,53)*g(d-309,19)+g(yy,43)*g(d-234+5*g(yy,22),9))*face
 lips=g(yy,38)*g(d-253,12)*face
 # Keep the fine colour texture but eliminate any spill of the reference backdrop.
 light=col@rgb([.27,.62,.11])
 env=blur(light,25)
 correction=clip(95/(env+1),.73,1.45)
 strength=.62*(1-.89*nap)*(1-.81*beard)*(1-.7*eyes)
 col*=1+(correction-1)[:,:,None]*strength[:,:,None]
 clean=rgb([117,81,65])+(light-95)[:,:,None]*.15
 col=mix(col,clean,sat((.099-(col[:,:,0]-col[:,:,2])/maximum(30,light))/.092)*.84*(1-nap)*(1-beard)*(1-eyes))
 col=mix(col,clean,.11*(1-nap)*(1-eyes)*(1-beard))
 col=mix(col,rgb([37,31,30])+(light-48)[:,:,None]*.52,nap*.77)
 # Filter stretched cheek-edge colour and give the jaw the same albedo range as the neck.
 sideMask=g(aw-101,28)*g(d-187,115)
 col=mix(col,blur(col,7),sideMask*.57)
 col*=rgb([.936,.975,1.006])
 col=mix(col,rgb([35,31,29])+(light-60)[:,:,None]*.29,nap*.41)
 col=mix(col,ear*rgb([.9,.94,.96]),eweight*.56)
 col=mix(col,rgb([103,72,58])+(light-78)[:,:,None]*.34, .4*ease((d-329)/12))
 # Surface crease and pore relief. Dark pigment deep in blind nostril pockets.
 ns=g(yy-19.5,8.4)*g(d-210.3-.12*(yy-19),3.6)*face
 col*=1-.50*sat(ns*1.50)[:,:,None]
 rng=np.random.default_rng(112)
 fine=rng.standard_normal((h,w),dtype='f')
 pores=blur(fine,.56)
 relief=.067*pores+.075*blur(fine,1.4)
 for lev in (97,107,115):
  relief-=face*.54*g(d-lev-1.86*sin(.056*y)-.017*yy,1.02)*g(yy,58)
 for q in (-1,0,1):relief-=face*.58*g(yy-75,12)*g(d-164-4*q-(yy-70)*(.17+.21*q),1.1)
 relief-=.85*face*g(yy-(34+.55*(d-212)),1.6)*g(d-233,22)
 relief-=.68*face*g(yy-7.2,1.44)*g(d-128,10)
 relief+=.0045*(light-blur(light,2.2))+.32*nap*blur(fine,1.24)
 # High-resolution relief is carved into the union before sampling the low cage.
 sx0=np.gradient(surface,axis=1);sy0=-np.gradient(surface,axis=0)
 baseN=unit(np.cross(sx0,sy0));surface+=baseN*relief[:,:,None]
 pos=texSample(surface,uv)
 np.savez_compressed(cache/"hair.npz",field=nap[::2,::2],tone=col[::2,::2],normal=baseN[::2,::2])
 np.savez_compressed(cache/('sculpt%d.npz'%stage),hi=surface[::2,::2],uv=uv,points=pos)
 (cache/('faces%d.json'%stage)).write_text(json.dumps(faces))
 # Shape differential against a band-limited low surface, in tangent space.
 smooth=blur(surface,3.25);tu=unit(np.gradient(smooth,axis=1));n=unit(np.cross(tu,-np.gradient(smooth,axis=0)));tv=np.cross(n,tu)
 hn=unit(np.cross(np.gradient(surface,axis=1),-np.gradient(surface,axis=0)))
 normal=np.stack([dot(hn,tu),dot(hn,tv),dot(hn,n)],2)
 cvt=dot(blur(surface,2.2)-surface,hn)
 occ=np.zeros_like(d)
 for k in [3,9,23]:
  occ+=maximum(0,dot(blur(surface,k)-surface,hn))/(k*.34)
 ao=exp(-.54*occ)
 rough=sat(.62+.055*pores+.19*nap-.128*g(yy,22)*g(d-202,28)*face-.27*eyes-.095*lips)
 write('BaseColor',col*(.78+.22*ao[:,:,None]));write('Normal',127.5+127.5*unit(normal))
 write('Roughness',255*rough);write('Metallic',np.zeros_like(ao));write('Paint',np.zeros_like(normal))
 write('AO',ao*255);write('Curvature',127.5-cvt*235)
 print('maps complete',flush=True)
if __name__=='__main__':build()
