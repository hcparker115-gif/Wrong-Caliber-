"""Authoring units are centimetres. Convert port +y to UE starboard +Y at the manifest boundary."""
import haul_parts as h
from haul_parts import *
import json, numpy as np
from pathlib import Path
from types import SimpleNamespace
from match_common import art
out=art/'ExportFinale'
review=art/'Concepts'/'FinaleKit'
t=SimpleNamespace()
RED='red';IV='cream';CC='con';DK='deck2';SH='stripe';L='cold';CU='copper';BR='brick';WL='lamp'
zero=(0,0,0)
def ue(v):return [round(float(v[i])*(-1 if i==1 else 1),4) for i in range(3)]
def init(name,lod):
 t.root=name;t.lod=lod;t.parts={};t.rows=[];t.groups={};t.boxes=[];t.drops=[];t.motion={};t.marks={}
def piece(key,p=zero,size=1024,group='fixed',place=True):
 name=t.root+'_'+key
 h.part=t.part=pt=h.Part(name,'datum',zero,'',size=size)
 pt.name=name;pt.key=key;t.parts[key]=pt
 if place:put(key,p,group)
def put(key,p=zero,group='fixed',yaw=0,pitch=0,roll=0,scale=(1,1,1)):
 t.groups.setdefault(group,[]).append(len(t.rows))
 t.rows.append(dict(mesh=t.root+'_'+key,position=ue(p),yaw=yaw,pitch=pitch,roll=roll,scale=list(scale)))
def solid(key,p,d,yaw=0,pitch=0,roll=0,group='fixed'):
 t.boxes.append(dict(label=key,center=ue(p),half=[round(i*.5,4) for i in d],yaw=yaw,pitch=pitch,roll=roll,group=group))
def block(k,p,d,tag,c=0):
 box(k,p,d,c);solid(tag,p,d)
def drop(a,b,**opts):t.drops.append(dict(fromCm=ue(a),toCm=ue(b),**opts))
def segment(a,b,thick,tag):
 a,b=V(a),V(b);d=b-a
 solid(tag,(a+b)/2,(d.length,thick,thick),degrees(atan2(-d.y,d.x)),degrees(asin(d.z/d.length)))
def screw(a,b,n,ax='Y',r=1.5,k=H,washer=False):
 if t.lod:return
 for i in range(n):nut(V(a).lerp(V(b),i/max(n-1,1)),ax,r,k,washer)
def circle(p,rad,ax,n,r,k=H,washer=False,phase=0):
 if t.lod:return
 m=align(ax)
 for i in range(n):
  a=tau*i/n+phase;nut(V(p)+m@V((rad*cos(a),rad*sin(a),0)),ax,r,k,washer)
def hoop(k,p,rad,wire,axis='Y',n=24,q=6):
 turned(k,p,[(wire*sin(tau*i/q),rad+wire*cos(tau*i/q)) for i in range(q)],axis,n,True)
def sweep(k,p,r1,r2,a,b,w,n=18):
 # radial section in XZ
 loft(k,[[V(p)+V((r*cos(v),y,r*sin(v))) for r,y in ((r1,-w/2),(r2,-w/2),(r2,w/2),(r1,w/2))] for v in [radians(a+(b-a)*i/n) for i in range(n+1)]])
def turnwheel(p,r,ax='Y'):
 hoop(B,p,r,r*.092,ax,24)
 q=align(ax)
 for j in range(3):
  v=q@V((r*cos(j*pi/3),r*sin(j*pi/3),0));rod(B,V(p)-v,V(p)+v,.058*r,6)
 cyl(F,p,r*.23,r*.34,ax);nut(V(p)+q@Z*r*.21,ax,r*.12,B)
def ladder(x,y,z,top,w=58):
 for s in sides:rod(D,(x,y+s*w/2,z),(x,y+s*w/2,top),3.4,6)
 if t.lod<2:
  for i in range(int(z)+15,int(top),31 if not t.lod else 62):rod(P,(x,y-w/2,i),(x,y+w/2,i),2.25,6)
def gate(a,b,height=108,step=146,hit=True):
 a,b=V(a),V(b);d=b-a;n=ceil(d.length/step)
 if hit:
  solid('rail',(a+b)/2+Z*height/2,(d.length+6,8,height+4),degrees(atan2(-d.y,d.x)))
 if t.lod==2:
  beam(A,a+Z*height,b+Z*height,8,11);return
 for i in range(n+1):
  p=a+d*i/n;rod(A,p,p+Z*height,3,6)
  if not t.lod:box(F,p+Z*4,(11,11,9),1.2)
 for z in (47,height):rod(A,a+Z*z,b+Z*z,3.3,8)
 beam(F,a+Z*6,b+Z*6,6,12)
def flange(p,ax,r,k=F,count=8):
 cyl(k,p,r,.21*r,ax,24)
 circle(V(p)+align(ax)@Z*(.108*r),r*.8,ax,count,.073*r,H)
def drum(p,r,w):
 cyl(D,p,r,w,'Y',28)
 for s in sides:
  y=V(p)+Y*s*w/2
  cyl(RED,y,r*1.25,r*.15,'Y',28)
  rim(F,y+Y*s*r*.074,r*1.23,r*1.12,r*.065,'Y',28)
  circle(y+Y*s*r*.08,r*.93,'Y',10,r*.052)
 if not t.lod:
  for i in range(13):cyl(P,V(p)+Y*w*(i-6)/14,r*1.02,w*.052,'Y',24)
def deck(x,y):
 box(F,(0,0,1.5),(x,y,3),6)
 for i in range(4):
  for j in sides:box([DK,'deck3',S,DK][(i+j)%4],((i-1.5)*x/4,y*j*.25,3.55),(x/4-1,y/2-1,1.25),1)
 for s in sides:
  screw((-x/2+6,s*(y/2-6),4.17),(x/2-6,s*(y/2-6),4.17),18,'Z',1.38,P)
  screw((s*(x/2-6),-y/2+26,4.17),(s*(x/2-6),y/2-26,4.17),7,'Z',1.38,P)
  rim(O,(s*202,0,4.3),82,69,.56,'Z',36)
  circle((s*202,0,4.6),76,'Z',10,1.8,F)
 solid('plate',(0,0,2.2),(x,y,4.4))
def lug(x,y,z,r=14):
 rim(F,(x,y,z),r,r*.52,11,'Y',22)
 for s in sides:beam(F,(x+s*r*.77,y,z),(x+s*r,y,z-r*1.25),11,r*.44)
def foot(x,y,w,d):
 box(F,(x,y,12),(w,d,16),6,bevel=1)
 box(A,(x,y,12),(w+.4,d+.4,9),6)
 box(G,(x,y,25),(w-3,d-3,12),5,bevel=1)
 for s in sides:
  for v in sides:
   p=(x+s*(w*.5-11),y+v*(d*.5-11),31)
   cyl(D,p,6,2);nut(V(p)+Z*2,'Z',4,P)

