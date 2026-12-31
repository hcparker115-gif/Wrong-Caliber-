"""Parametric sculpt panels in millimetres. The bake and the cut loops share registration."""
import numpy as np
import math
from spec import *
def sat(v):return np.clip(v,0,1)
def g(v,r):return np.exp(-np.square(v/r))
def interp(x,keys,values):return np.interp(x,keys,values).astype('f')
def prof(x,p):
 return [interp(x,[a[0] for a in p],[a[i] for a in p]) for i in range(1,len(p[0]))]
def signed(x,p):return np.sign(x)*np.abs(x)**p
sin,cos=np.sin,np.cos
# Width, jaw breadth, cheek hollow, nose deviation, nose depth, gape, chin shift, orbit drop, temple, brow.
types={
'Docker': (1.045,1.14,5.5,-4.6,27,14,1,4,1,9),
'Rail':(.97,.88,13,2,23,5,-4,-1.5,.99,8),
'Postman':(.91,.81,11,-1,31,2,-1,3,.97,6),
'Baker':(1.09,1.19,2,4,22,10,4,-2,1.03,5),
'Gown':(.98,.79,8,-2,23,9,-7,2,1,4),
'Shop':(.92,.72,4,1,18,4,-3,-2,.98,2),
'Guard':(1.07,1.09,4,-4,20,4,3,2,1.05,7),
'Ground':(1,.94,6,3,22,11,-2,-3,.99,5),
'Clerk':(.90,.76,14,2,32,17,-5,1,.96,10),
'Soldier':(1.02,1.05,10,-6,24,7,4,-2,1.01,9),
'Bloom':(.92,.83,14,1,22,3,-3,5,.99,7),
'Hazmat':(1,.9,5,1,21,6,0,0,1,5)}
def landmarks(k,u,v):
 theta=interp(u,[0,.085,.168,.25,.5,.75,.832,.915,1],[-np.pi,-1.81,-1.24,-.82,0,.82,1.24,1.81,np.pi])
 z=interp(v,[0,.12,.74,1],[1516,1547,1669,1772])
 if k in ('Clerk','Bloom'):
  theta=theta+(u*math.tau-math.pi-theta)*sat((z-1688)/65)*.76
 a=np.abs(theta);t=theta*78
 wide,jaw,hollow,dev,depth,opening,chin,droop,temple,brow=types[k]
 eyes=1641-droop*np.tanh(t/13)-1.8*g(abs(t)-49,10)
 nose=t-dev*g(z-1617,13)
 mouth=1574+1.5*sin(t*.09+chin)-5*(t/28)**2
 return theta,z,t,eyes,nose,mouth
def skull(k,u,v):
 wide,jaw,hollow,dev,depth,opening,chin,droop,temple,brow=types[k]
 theta,z,t,eyes,nose,mouth=landmarks(k,u,v)
 a=np.abs(theta);w=abs(t)
 c,r,h=prof(z,[(1516,51,14,19),(1523,42,43,40),(1533,31,65,55),(1543,20,78,59),(1554,16,79,66),(1573,15,80,70),(1598,9,83,72),(1622,3,90,76),(1643,-2,93,77),(1659,-4,98,77),(1676,-6,100,79),(1701,-9,99,81),(1727,-12,90,77),(1741,-13,79,69),(1753,-13,64,57),(1761,-14,51,46),(1766,-15,39,36),(1770,-15,25,22),(1772,-15,9,9)])
 h*=wide+(jaw-wide)*g(z-1544,44)+(temple-1)*g(z-1690,42)
 y=h*signed(sin(theta),.955)+chin*.51*g(z-1540,30)
 x=c+r*signed(cos(theta),.966)
 x+=5.7*g(w-41,23)*g(z-1620,12)-hollow*g(w-53,19)*g(z-1589,27)-5*g(w-82,17)*g(z-1650,22)
 x+=brow*g(w-28,23)*g(z-1657-4*g(w-32,16),9)+6*g(t,10)*g(z-1657,16)
 q=w-32;ez=z-eyes
 x-=16*g(q,21)*g(ez,15)
 x+=10.8*g(q,13)*g(ez,9)+3.9*g(q,18)*g(ez+10+q*.036,4)
 x-=2.9*g(q,16)*g(ez+15,2.8)
 x+=3.7*g(q,15)*g(ez-4+q*q*.018,2.5)
 x+=depth*g(nose,9.4+2.3*g(z-1614,11))*g(z-1616,22)+11*g(nose,7)*g(z-1638,24)
 x+=10.8*g(abs(nose)-12,5.8)*g(z-1609,7.7)-7*g(abs(nose)-10,4)*g(z-1605,2.7)
 x-=5.8*g(nose,9)*g(z-1602,3.6)
 x-=4.6*g(w-17-(1606-z)*.37,3.2)*g(z-1590,22)
 x+=3.4*g(w-11,14)*g(z-1587,14)-2.6*g(t,3.4)*g(z-1596,8)
 dz=z-mouth;rim=opening*.5*(1-.62*sat(w/27)**2)
 x+=g(w,25)*(5.4*g(dz-rim-2,3.4)+6.5*g(dz+rim+2,4.3))
 x-=16*g(w,24)**1.8*sat((rim+1.8-abs(dz))/3.4)*sat((27-w)/6)
 x-=3.5*g(dz+rim+8,4.2)*g(w,19)
 x+=4.7*g(w,20)*g(z-1541,10)-3.5*g(w-27,5)*g(dz+1,8)
 x+=g(w,59)*g(z-1682,13)*sin((z+.004*t*t+sin(t*.15))*.69)*.63
 x+=.95*sin(.096*z+theta*6)*g(w,64)
 z=z+(15-opening)*.41*g(z-1523,31)+5*g(w-93,38)*g(z-1542,24)
 return np.stack([x,y,z],axis=-1).astype('f')
legs=[(103,6,57,58),(128,3,81,73),(144,2,89,79),(159,0,85,75),(168,-1,75,71),(183,-4,83,78),(201,-3,79,72),(222,-1,77,73),(279,-2,80,75),(352,1,83,76),(416,13,73,69),(448,23,78,76),(479,26,85,77),(506,24,88,76),(538,14,79,77),(591,11,85,83),(674,4,94,87),(751,2,103,92),(825,0,112,99),(899,0,119,104),(973,2,112,96),(1018,2,102,88)]
arms=[(875,73,352,32),(899,70,350,33),(934,61,343,31),(968,52,335,34),(1015,39,325,40),(1064,25,313,46),(1101,16,305,45),(1136,8,300,40),(1154,4,296,43),(1162,3,294,60),(1179,2,292,61),(1194,1,286,57),(1218,0,281,65),(1256,1,267,61),(1303,-1,248,69),(1356,-5,230,68),(1396,-5,210,69),(1422,-6,196,65),(1443,-6,180,51),(1456,-4,163,29),(1461,-5,155,18)]
torso=[(866,105,151),(914,129,179),(970,127,173),(1032,120,167),(1055,132,174),(1088,130,169),(1160,122,164),(1247,127,177),(1326,133,190),(1390,123,202),(1421,108,212),(1443,90,192),(1457,77,155),(1478,65,92),(1484,55,70)]
def cloth(k,part,u,v,s=1):
 a=u*math.tau-math.pi;bulk=cast[k][2];idx=list(cast).index(k)
 ca=cos(a);sa=sin(a);f=idx*.74+s*1.59
 if part==1:
  z=v*915+103;x,r,b=prof(z,legs);y=s*(111-22*sat((z-633)/321));r*=(.68+.32*bulk);b*=.77+.23*bulk
  knee=g(z-476,88);ankle=g(z-180,75);seat=g(z-831,100)
  p=z+18*ca+10*sin(2*a+f)+4*sin(3*a-z*.025)
  d=ankle*(6.9*sin(p*.121+f)+3.8*sin(p*.243+2*a))+knee*(.76-.51*ca)*(7.4*sin(.098*p+sa*2.3)+3.2*sin(.164*p-a))
  d+=seat*(5.7*sin(.066*z+4.1*sa*s)+4.3*sin(.084*z+ca*4+f))+2.5*sin(6*a+z*.012+f)
  z+=ankle*(6*sa+4*sin(3*a+f))+knee*7*sin(2*a+f)
 elif part==15:
  z=v*586+875;x,y,r=prof(z,arms);y*=s
  short=k in ('Docker','Baker','Shop','Clerk')
  m=sat((z-1152)/10) if short else np.ones_like(z)
  if not short:r+=interp(z,[875,896,919,939,1011,1080,1130,1154,1162,1461],[9,12,12,22,16,14,19,12,0,0])
  r*=1+m*(bulk-1)*.37;b=r*(.73+.207*m)
  p=z+ca*15+12*sin(2*a+f)+5*sin(3*a-z*.021)
  d=m*((7*sin(.114*p+f)+3.1*sin(.177*p+2*sa))*g(z-1177,91)+3.6*sin(.069*p+sa*3+f)*g(z-1270,115)+2.8*sin(6*a+.022*z+f))
  d+=(1-m)*(1.8*sin(3*a+.008*z)+1.4*sin(a*6-.009*z))
  z+=m*(7*sa+4*sin(2*a+f))*g(z-1177,121)
 else:
  z=interp(v,[0,.167,.25,.417,.5,.583,.667,.75,.833,1],[866,970,1032,1090,1158,1247,1326,1390,1430,1484])
  r,b=prof(z,torso);r*=bulk;b*=1+.38*(bulk-1);x=0;y=0
  p=z+12*sin(a*3+idx)+6*sin(6*a+z*.03)
  d=g(z-1091,77)*(5.6*sin(.099*p)+3*sin(.147*p+sa*1.4))+2.7*sin(9*a+z*.018+idx)+2.6*sin(4*a+z*.03)
  d+=g(z-1323,95)*sa**4*7*sin(z*.067+ca*6.7)
  z+=4*sin(3*a+z*.02+idx)+6*sin(a+idx)
 d+=.88*sin(a*14+z*.047+f)*sin(a*2-z*.029)
 return np.stack([x+(r+d)*signed(ca,.9),y+(b+d)*signed(sa,.9),z],axis=-1).astype('f')
def grid(k,part,lod):
 if part==5:
  m=([60,33,16] if k in ('Bloom','Clerk') else [48,28,14])[lod];n=([48,24,10] if k in ('Bloom','Clerk') else [39,22,10])[lod]
  v=np.linspace(0,1,n,dtype='f')
  if lod==0:v=interp(v,[0,.1,.75,.9,1],[0,.126,.69,.81,1])
 else:
  m={0:[26,17,10],1:[18,13,8],15:[18,12,8]}[part][lod]
  v=np.linspace(0,1,{0:[22,13,6],1:[29,17,8],15:[26,16,8]}[part][lod],dtype='f')
  if part==15:v=np.unique(np.r_[v,np.float32((1162-875)/586),np.float32((1152-875)/586)])
 return np.linspace(0,1,m+1,dtype='f'),v