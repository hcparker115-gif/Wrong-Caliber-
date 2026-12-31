"""Kinematic definitions in UE axes. Positive elevation lifts +X. Zero-roll rigid attachments."""
import numpy as np
from math import *
eye=np.eye(3)
def yaw(t):
    c,s=cos(radians(t)),sin(radians(t));return np.array(((c,-s,0),(s,c,0),(0,0,1)))
def pitch(t):
    c,s=cos(radians(t)),sin(radians(t));return np.array(((c,0,-s),(0,1,0),(s,0,c)))
def roll(t):
    c,s=cos(radians(t)),sin(radians(t));return np.array(((1,0,0),(0,c,s),(0,-s,c)))
groups=['SmallChange','BaleOut','Confetti','SecondHand','LowTide','Negative']
limits=[(55,-40,12),(0,-58,0),(45,0,0),(45,-9,9),(38,-24,24),(58,-32,18)]
def pose(i,y=0,p=0,d=0,r=0,e=0,y2=None,p2=None):
    g=groups[i];parts={}
    def add(k,par=None,pos=(0,0,0),a=eye,mesh=None):
        off=np.array(pos,dtype=float)
        if par:off=parts[par][1]+parts[par][2]@off;a=parts[par][2]@a
        parts[k]=(g+'_'+(mesh or k),off,a)
    if i==0:
        add('Foot');add('Head','Foot',(0,0,323),yaw(y)@pitch(p))
        for s,k in [(-1,'Wheel_L'),(1,'Wheel_R')]:add(k,'Head',(0,s*48,0),pitch(r*s))
    if i==1:
        add('Press');add('Ram','Press',(-53,0,298-d))
        add('Skip','Press',(158,0,180),pitch(p))
        add('Bale','Skip',(-63+e*cos(radians(p)),0,72+r-e*sin(radians(p))))
    if i==2:
        add('Foot');add('Head','Foot',(0,0,173),yaw(y))
        add('Fan','Head',(-77,0,139),roll(r));add('Horn','Head',(84,0,139))
    if i==3:
        add('Foot');add('Ring','Foot',(0,0,286),yaw(y))
        add('Hand','Ring',(65,0,0),roll(r));add('Bob','Ring',(-49,0,0),roll(p))
        add('Ring_Lens','Ring')
    if i==4:
        add('Foot');add('Arm','Foot',(0,0,127),yaw(y))
        add('Bell','Arm',(180,0,230),pitch(p))
        add('Clapper','Bell',(0,0,-38),pitch(-1.75*p));add('Bell_Lens','Bell')
    if i==5:
        add('Foot');add('Yoke','Foot',(0,0,119),yaw(y))
        add('Camera','Yoke',(0,0,213),pitch(p))
        add('Shutter','Camera',(108+4*r/45,0,0),roll(r))
        add('Camera_Lens','Camera',(100,0,0))
    return parts
def model(i):
    return pose(i,**[dict(p=-9,r=30),dict(p=-11,d=30),dict(y=2,r=11),dict(y=6,p=-8,r=-32),dict(y=0,p=23),dict(y=4,p=8,r=19)][i])
