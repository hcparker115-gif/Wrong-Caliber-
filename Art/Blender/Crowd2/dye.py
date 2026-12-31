"""Parameterised trim charts, garment dye and mortuary face paint at the game resolution."""
from spec import *
import sys,cv2,numpy as np
cv2.setNumThreads(1)
k=sys.argv[-1];maps(k).mkdir(exist_ok=True)
rng=np.random.default_rng(93+list(cast).index(k))
Y,X=np.mgrid[:512,:512].astype('f');x=(X/512-.04)/.92;y=(Y/512-.04)/.92
def noise(n):return cv2.resize(rng.standard_normal((n,n),dtype='f'),(512,512),interpolation=cv2.INTER_CUBIC)
def col(h):return np.array(list(bytes.fromhex(h))[::-1],'f')
def sat(x):return np.clip(x,0,1)
def g(x,r):return np.exp(-(x/r)**2)
def lerp(a,b,t):return a+(b-a)*sat(t)[...,None]
def out(i,data):return data[i//4*512:i//4*512+512,i%4*512:i%4*512+512]
bc=np.zeros((2048,2048,3),'uint8');normal=bc.copy();rough=bc[:,:,0].copy();metal=rough.copy()
palette=cast[k][3].split();palette+=[palette[-1],'472F23','BA8E47','242326','98958B','CCC1A7','D6DEB8','151316','842F1C','CAB582','515A57']
for i,h in enumerate(palette):
 a,b,c,d,e,f=[noise(n) for n in (6,19,41,95,237,512)]
 edge=np.minimum.reduce([x,y,1-x,1-y]);wear=g(edge,.026);grime=sat(.35*a+.26*b+.31*c+.28*d+.2*e+.21*f-.42)
 dirt=sat(.49*a+.21*b+.18*c+.11*d+.19*e)
 rgb=col(h)+(5*a+3*b+3*c+3*e+3*f)[...,None];ht=.053*e+.06*d+.066*f;mt=x*0;rf=.73+.042*c+.057*f
 if i in (0,1,2,8,10,13,15):
  weave=np.sin(1.94*X+.47*Y)*np.sin(2.68*Y)+np.cos(2.66*X-1.84*Y)*.45
  ht+=weave*.18;rf+=.11
  seam=g(np.abs(x-.5)-.248,.004)+g(y-.96,.004)
  if i in (0,1):
   knee=g(y-.57,.11)*(g(x-.5,.146)+.42*g(x-.13,.151))
   hem=sat((y-.68)*2+.08*b)
   rgb+=((6+8*dirt)*knee-18*hem-13*seam)[...,None];ht+=.4*seam
  if k in ('Clerk','Baker','Gown') and i in (0,15):
   stripe=g((x*28)%1-.5,.12)
   rgb+=stripe[...,None]*(11 if k!='Gown' else 19)
  if k=='Gown' and i==2:rgb+=(7*np.sin(x*90)+7*np.sin(y*90))[...,None]
  fade=grime*(.17+.5*wear+.44*dirt)
  rgb=lerp(rgb,col('372F27'),dirt*.44)
  rgb+= (6*weave+14*wear+38*fade-23*grime)[...,None]
  if k=='Baker' and i in (0,1,2):rgb=lerp(rgb,col('DACDB5'),sat(a*.43+b*.33+c*.12-.21)*.74)
 if i==3:
  line=np.sin(X*1.55+np.sin(Y*.05+a)*1.1)+.42*np.cos(X*.7+2*a)
  rgb+=(9*line-17*y)[...,None];ht+=line*.12
 if i==13 and k=='Baker':rgb=col('925D39')+(11*b+6*d+4*e+8*c)[...,None]
 if i==15:
  rgb+=col(palette[0])-col(palette[15])
 if i==0 and k in ('Rail','Docker'):
  # Belt to shoulder and side seam to side seam in the same continuous chart.
  u=abs(x-.5);v=y
  if k=='Rail':
   bib=sat((u-.018-.105*sat((.33-v)/.33))*240)
   tape=np.maximum(sat((.047-abs(v-.373))*390),sat((.044-abs(v-.633))*390))
   tape=np.maximum(tape,sat((.017-abs(np.minimum(u,.5-u)-.101))*420)*sat((.41-v)*110))
   vest=col('C65B15')+(9*c+7*a+6*e-37*dirt-46*grime)[...,None]
   vest=lerp(vest,col('BEBBA2')+(10*a+7*c-38*grime-29*dirt)[...,None],tape)
   rgb=lerp(rgb,vest,bib);rf-=.32*tape*bib;mt+=.23*tape*bib
   ht+=.32*bib+.51*tape
  else:
   knit=sat((np.sin(v*12*np.pi)-.34)*8)
   rgb=lerp(rgb,col('A8A190')+(7*c+8*e-34*dirt-34*grime)[...,None],knit)
   belt=sat((.021-abs(np.minimum(u,.5-u)-.101))*380)
   rgb=lerp(rgb,col('4E3122')+(9*c+9*a+7*e-13*grime)[...,None],belt);ht+=belt*.93
   stitches=g(abs(np.minimum(u,.5-u)-.101)-.016,.0015)*sat(np.sin(y*213)*4)
   rgb+=(stitches*55)[...,None]
 if i==6:
  crease=g(a+.25*b+.032*d,.061)
  rgb+=(10*dirt-28*crease+26*wear+24*grime)[...,None];ht+=.23*d-.65*crease;rf-=.16
 if i in (7,9):
  chip=sat(.63*a+.24*b+.25*c+.27*e+.21*d-.25)
  rgb=lerp(rgb,col('372D25'),chip*.74);rgb+=(14*f+34*wear+16*grime)[...,None]
  mt=.88-.4*chip;rf=.34+.26*chip+.071*d;ht=.05*f+.08*grime
 if i in (4,5):
  rgb=lerp(rgb,col('575860'),dirt*.275)
  rgb+=(1.5*e+1.6*f-12*grime)[...,None];rf=.63+.06*b+.06*d+.026*f;ht=.044*f+.035*e
 if i==5:
  # Cylindrical face chart, coordinates in radians and millimetres.
  u=abs((x-.5)*np.pi*2);z=1768-y*247;asym=(x-.5)*23
  def mark(du,dz,r,s):return g(u-du,r)*g(z-dz-asym,s)
  socket=mark(.425,1643,.315,24);cheek=mark(.65,1593,.246,34)
  fold=g(u-.221-(1608-z)*.005,.038)*g(z-1594,27)
  mouth=g(z-1575+8*(u/.5)**2,6)*g(u,.42)
  rgb=lerp(rgb,col('29232C'),socket*.99+.28*cheek+.25*fold+.56*mouth)
  rgb+=(14*mark(.52,1617,.25,9)+14*mark(.12,1624,.16,25)-10*mark(.09,1606,.18,5))[...,None]
  furrow=g(np.sin((z+u*u*14+.86*d)*.417),.34)*g(z-1684,13)*g(u,.8)
  rgb-=(16*furrow+8*g(z-1550,27)+12*grime)[...,None];ht-=.32*furrow+.19*fold
  if k in ('Docker','Rail','Guard','Soldier'):rgb=lerp(rgb,col('302E2F'),(.33+.08*e)*sat((1599-z+u*17)/35)*g(u,1.4))
 if i==5 and k=='Docker':
  edge=1594+22*u+3*e+2*c-34*g(u,.36)
  beard=sat(.07*(edge-z))*g(u,1.23)
  rgb=lerp(rgb,col('392E29')+(7*f+7*e+4*c)[...,None],beard*.9)
  ht+=beard*(.14*f+.12*e)
 if i in (0,1,2,15):
  oil=sat(1.6*(.8*a+.36*b+.42*d+.14*f-1.01))
  rgb=lerp(rgb,col('28231D'),.36*oil)
  rib=g(np.sin(x*np.pi*66+.07*a),.38)
  if k=='Docker' and i==2:rgb+=(12*rib-44)[...,None];ht+=.48*rib
  for t0 in (.246,.75):
   crease=g(abs(x-t0)-.005,.0023)
   rgb+=(crease*12)[...,None]
 if i in (0,1,2,15,4,6,8,13):
  rgb=lerp(rgb,np.mean(rgb,axis=2,keepdims=True),np.full_like(x,.23))
  scuff=sat(.42*c+.47*b+.24*d+.15*f+.37*a-.32)
  patina=sat(.44*a+.34*c+.18*b+.24*d+.24*e-.18)
  dust=sat((y-.64)*2.5+scuff*.36) if i==1 else .12*scuff
  gather=wear+.56*g(abs(x-.5)-.25,.017)+.38*(g(y-.593,.079) if i==1 else g(y-.74,.12))
  rgb=lerp(rgb,col('271F1A'),(.43*patina+.2*scuff+.17*gather))
  rgb=lerp(rgb,col('907252'),dust*(.15+.37*scuff))
  rgb+=((6*e+4*f+5*d)*(.39+gather)+gather*31*scuff-7)[...,None]
  if i==4:rgb=lerp(rgb,col('403935'),sat(.17*b+.22*a+.18*d+.19*e+.14))
  if i in (0,1,15,2):
   line=g(abs(abs(x-.5)-.25)-.007,.0025)
   stitch=line*sat(.5+1.42*np.sin(y*452));rgb+=(stitch*48-line*14)[...,None]
   ht+=.5*stitch-.31*line
  if k=='Docker' and i in (0,15,2,8):
   cord=g(np.sin(X*(.83 if i==0 else .573)+.13*np.sin(Y*1.38)),.58)
   rgb+=(15*cord-9+8*np.cos(X*.27+.17*np.cos(Y*.54)))[...,None];ht+=.51*cord
  if i==0:
   stain=g(y-.099,.132)*g(x-.5,.118)*sat(.82+.24*a+.33*b+.35*d)
   rgb=lerp(rgb,col('291F1D'),stain*.85)
  if i==6:
   rgb=lerp(rgb,col('B89763'),g(edge,.052)*sat(.32*b+.31*c+.34*d+.7)*.48)
  if i==13 and k=='Docker':
   groove=np.sin(2*np.pi*(x*3-y*61))
   rgb=col('594C39')+(13*groove+14*e+10*d+7*b+9*a-23*patina)[...,None];ht+=.38*groove
 if i==2 and k=='Docker':rgb=rgb*.76+9
 if i==1:
  # Keep the tailored seat out of the trouser hem chart.
  rgb=lerp(rgb,col(palette[1])+(4*b+6*c+5*e+4*f-12*patina)[...,None],sat((y-.82)*8)*.31)
 if i==4:rgb=rgb*.89+np.array([6,6,4],'f')
 if i in (0,15,2) and k=='Gown':
  loops=.5*e+.6*f+.4*d
  ht+=.27*loops;rgb+=(loops*10+5*np.sin(X*.31))[...,None]
 if i==2 and k in ('Rail','Hazmat','Soldier'):
  fleck=sat(.34*c+.4*b+.29*d+.33*e+.2*f-.41+wear*.85)
  rgb=lerp(rgb,col('473C2C'),fleck*.8);rf-=.08*fleck;ht-=.35*fleck
 if i==7 and k=='Bloom':
  rgb=lerp(rgb,col('8C7042'),sat(y*2-1.1)*.76);mt=.9-.26*chip;rf=.31+.32*chip
 if i==11:
  # Separate crown chart, without coat creases.
  rgb=col(palette[0])+(5*a+4*b+3*c+5*e+6*f)[...,None];rf=.72+.05*c;ht=.15*e+.08*f+.07*d
  band=g(y-.948,.011)+g(y-.087,.015)
  rgb+=(-18*band+23*wear+9*g(y-.091,.002))[...,None];ht+=band*.38
  if k=='Soldier':
   chip=sat((.47*b+.35*c+.33*d+.25*f+.16*e+.53*wear-.64)*2)
   rgb=lerp(rgb,col('363431')+(11*e+14*b+8*f)[...,None],chip);mt=.36+.5*chip;rf=.62-.21*chip;ht-=.5*chip
  if k=='Clerk':rgb*=np.array([.74,1.06,.64],'f')
 if i==12:rf=x*0+.36;rgb=col(h)+(2*b+2*f)[...,None]
 if i==14:
  rgb=lerp(rgb,col('302B28'),.44*dirt);rf=x*0+.56
  cv2.rectangle(rgb,(33,39),(477,473),(43,40,34),11)
  cv2.rectangle(rgb,(40,44),(472,149),(35,44,89),-1)
  text={'Rail':'07','Shop':'PAT','Guard':'NIGHT','Clerk':'IN','Postman':'24','Ground':'32','Hazmat':'09','Docker':'III'}.get(k,'11')
  sc=11./len(text);w=cv2.getTextSize(text,0,sc,13)[0][0]
  rgb=np.clip(rgb,0,255).astype("uint8")
  cv2.putText(rgb,text,((512-w)//2,347),0,sc,(39,38,33),13,cv2.LINE_AA)
  for j in range(25):cv2.line(rgb,(53+j*16,395),(53+j*16,439),(54,54,47),2+j%5)
  rgb=rgb.astype("f")-(grime*46)[...,None]
 dy,dx=np.gradient(ht);n=np.stack([np.ones_like(dx),dy,-dx],axis=2);n/=np.linalg.norm(n,axis=2,keepdims=True)
 for dst,v in [(bc,rgb),(normal,127.5+127.5*n),(rough,255*rf),(metal,255*mt)]:out(i,dst)[:]=np.clip(v,0,255).astype('uint8')
for suffix,a in zip(('BaseColor','Normal','Roughness','Metallic'),(bc,normal,rough,metal)):
 assert cv2.imwrite(str(texture(k,suffix)),a,[cv2.IMWRITE_PNG_COMPRESSION,2])
