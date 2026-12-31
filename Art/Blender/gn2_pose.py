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
groups=['ChalkLight','SlowLane','RollCall','Bookmark','Fling','PlumbLine']
limits=[(80,-106,28),(9,0,0),(180,0,0),(65,42,76),(24,19,68),(26,40,40)]
restp=[0,0,0,42,19,40]
def pose(i,y=0,p=0,d=0,r=0,e=0,y2=None,p2=None):
    g=groups[i];parts={}
    def add(k,par=None,pos=(0,0,0),a=eye,mesh=None):
        off=np.array(pos,dtype=float)
        if par:off=parts[par][1]+parts[par][2]@off;a=parts[par][2]@a
        parts[k]=(g+'_'+(mesh or k),off,a)
    if i==0:
        add('Foot');add('Yoke','Foot',(45,0,130),yaw(y))
        add('Lamp','Yoke',(177,0,143),pitch(p))
        add('Lamp_Lens','Lamp',(66,0,0))
    if i==1:
        add('Foot');add('Bar','Foot',(82,0,162),yaw(y))
        add('Valve','Foot',(71,130,100),pitch(r))
    if i==2:
        add('Mast');add('Horns','Mast',(0,0,275),yaw(y))
        for j,x in enumerate([-22,24]):
            add('Reel'+str(j),'Mast',(x,77,166),pitch(r if j==0 else e),'Reel')
        add('Lamp_Lens','Mast',(64,49,169))
    if i==3:
        add('Foot');add('Sector','Foot',(0,0,99),yaw(y))
        add('Tube','Sector',(0,0,161),pitch(p))
        add('Pointer','Sector',(0,117,161),pitch(p))
    if i==4:
        add('Foot',a=yaw(y));add('Spoon','Foot',(-48,0,158),pitch(p))
        add('Weight','Spoon',(-91,0,0),pitch(-p))
    if i==5:
        add('Frame');add('Swing','Frame',(0,0,378),roll(y))
        add('Tube','Swing',(122,0,-111),pitch(p))
    return parts
def model(i):
    return pose(i,**[dict(y=5,p=-12),dict(y=2,r=28),dict(y=5,r=31,e=78),dict(p=45),dict(p=22),dict(y=-13,p=40)][i])
