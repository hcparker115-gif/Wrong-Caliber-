"""Parametric head sculpt, millimetres. The front arc gets most of the topology."""
import numpy as np
from numpy import exp,pi,sin,cos,sqrt,abs
def g(x,r):return exp(-((x/r)**2))
def zline(v):
 return np.interp(v,[0,.08,.19,.39,.69,.81,.94,1],[1562,1576,1594,1629,1686,1710,1776,1797])
def surface(u,v,fine=False):
 h=zline(v);a=pi*((2*u-1)*.55+.45*(2*u-1)**3)
 # Forward chin pad, rising angle of mandible, occipital mass and temples.
 levels=np.array([(1562,58,15,16),(1566,55,32,29),(1571,50,44,39),(1579,42,58,49),(1592,26,75,57),(1607,14,87,61),(1624,8,92,66),(1640,5,94,70),(1658,6,93,74),(1676,5,94,75),(1694,4,97,76),(1712,2,98,77),(1734,1,94,76),(1755,0,83,70),(1774,-2,65,57),(1788,-4,44,41),(1795,-4,21,21),(1797,-4,4,4)])
 def curve(k):
  xp=levels[:,0];values=levels[:,k];i=np.clip(np.searchsorted(xp,h)-1,0,len(xp)-2)
  length=xp[i+1]-xp[i];t=(h-xp[i])/length;d=np.gradient(values,xp)
  return values[i]+(values[i+1]-values[i])*t*t*(3-2*t)+length*t*(1-t)*((1-t)*d[i]-t*d[i+1])
 cx,rx,ry=[curve(k) for k in (1,2,3)]
 y=ry*sin(a);x=cx+rx*np.sign(cos(a))*abs(cos(a))**.8
 front=np.clip(cos(a)*2.6,0,1)
 z=h+3.6*g(h-1562,15)+(.5-.5*cos(a))*((7+36*np.clip((h-1562)/43,0,1))*g(h-1580,47))+3*sin(a)*g(h-1585,36)
 w=abs(y);side=np.sign(y)
 def p(w0,z0,a0,b0):return g(w-w0,a0)*g(z-z0,b0)*front
 # Zygomatic arch, sub-malar hollow, angular jaw and resting smile.
 x+=9.2*p(39,1650,17,14)-5*p(51,1626,14,17)+4.7*p(43,1601,13,11)
 x+=10*p(0,1613,29,21)+4.5*p(20,1629,13,12)+5.2*p(0,1579,27,14)-2.5*p(0,1592,16,5)
 x+=3*p(7,1620,4,8)-2*p(0,1620,4,7)
 x+=3.9*p(29,1616+side*.7,14,10)-4.2*p(21+(1633-z)*.54,1618,3.8,19)+3.3*p(36,1628,9,15)
 x+=-10.3*p(31,1671+side*.72,19,12)+8.9*p(29,1689+side*1.3,22,8)+4*p(0,1683,10,15)
 x+=-3*p(56,1680,12,22)+3.2*p(25,1661,14,5)-2.2*p(29,1659+side,14,2)
 # Nose bridge, tip, alar lobes, septum, underside of nostrils.
 x+=12*p(0,1661,10.5,22)+17*p(0,1643,16,12)+5.4*p(0,1638,10,7)+16.6*p(15,1639,8.9,7.1)
 x-=4*p(11,1635,5,2.7)+1.9*p(19,1640,2.4,6)
 x+=2.5*p(36,1641,18,13)-2.7*p(39,1626,10,13)+1.45*p(25,1661,14,7)
 x+=side*(.91*p(37,1654,25,20)+.66*p(3,1639,14,12))
 y=y+.98*p(0,1640,16,17)+.8*sin(.026*z)*front
 if fine:
  for level in (1701,1708,1716):
   x-=.68*p(18,level+.9*sin(y*.15)+.064*w,30,1.1)
  for j in range(3):
   x-=1.31*p(48,1669+(j-1)*3+(.32*j-.32)*(w-42),11,.75)
  x-=1.1*p(26,1658-.068*(w-29)+.013*(w-29)**2,15,1.1)
  x-=.74*p(20+(1632-z)*.51,1618,1.35,16)
  x-=1.3*p(6,1689,1.3,7)+.84*p(9,1696,1.6,8)
 return np.stack(np.broadcast_arrays(x,y,z),axis=-1)

def hairline(angle):
 # Temple recessions, short sideburns in front of ears, high ear arches and rounded nape.
 a=abs(angle)
 return np.interp(a,[0,.24,.48,.74,.91,1.07,1.14,1.25,1.315,1.42,1.57,1.75,1.9,2.14,2.38,2.7,pi],[1740,1741,1747,1744,1736,1727,1710,1667,1665,1688,1692,1684,1661,1647,1639,1630,1625])+1.8*sin(angle*11+.23)+1.5*sin(angle*22+.77)+.64*cos(angle*36)
