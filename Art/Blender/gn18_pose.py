"""Kinematic definitions in UE axes. Positive elevation lifts +X. Zero-roll rigid attachments."""
import numpy as np
from math import *
eye=np.eye(3)
def yaw(t):
    c,s=cos(radians(t)),sin(radians(t));return np.array(((c,-s,0),(s,c,0),(0,0,1)))
def pitch(t):
    c,s=cos(radians(t)),sin(radians(t));return np.array(((c,0,-s),(0,1,0),(s,0,c)))
groups=['Sidestep','Overboard','Bookends','Parallax','Keel','HighWindow']
limits=[(25,-78,-8),(41,-88,-18),(32,-72,-10),(52,-12,25),(9,-5,12),(35,-15,18)]
def pose(i,y=0,p=0,d=0,r=0,e=0,y2=None,p2=None):
    g=groups[i];parts={}
    def add(k,par=None,pos=(0,0,0),a=eye,mesh=None):
        off=np.array(pos,dtype=float)
        if par:off=parts[par][1]+parts[par][2]@off;a=parts[par][2]@a
        parts[k]=(g+'_'+(mesh or k),off,a)
    if i==0:
        add('Rail');add('Cart','Rail',(0,d,0));add('Head','Cart',(232.8,0,205),yaw(y)@pitch(p))
        if d==0:add('Hose','Rail')
    if i==1:
        add('Foot');add('Arm','Foot',(0,0,106),yaw(y));add('Pod','Arm',(310,0,169-d))
        add('Head','Pod',(0,0,-99),pitch(p))
    if i==2:
        add('Bridge');add('Head_L','Bridge',(232.8,-130,205),yaw(y)@pitch(p))
        add('Head_R','Bridge',(232.8,130,205),yaw(y if y2 is None else y2)@pitch(p if p2 is None else p2))
    if i==3:
        add('Foot');add('Yoke','Foot',(0,0,118),yaw(y));add('Gun','Yoke',(0,0,102),pitch(p))
        add('Barrel','Gun',(201-r,0,0))
        for tag,s in [('L',-1),('R',1)]:
            add('Eye'+tag,'Gun',(0,39*s,93.25),yaw(-s*e),'Eyes')
            add('Lens'+tag,'Eye'+tag,(42,0,0),eye,'Eyes_Lens')
    if i==4:
        add('Frame');add('Gun','Frame',(0,0,295.5),yaw(y)@pitch(p));add('Barrel','Gun',(178-r,0,0))
    if i==5:
        add('Foot');height=32+d
        for k,s in [('A',1),('B',-1)]:add('Scissor_'+k,'Foot',(0,0,80+height/2),pitch(s*degrees(asin(height/210))))
        add('Table','Foot',(0,0,80+height));add('Gun','Table',(0,0,111),yaw(y)@pitch(p));add('Barrel','Gun',(198-r,0,0))
    return parts
def model(i):
    return pose(i,**[dict(p=-21),dict(y=-9,p=-42,d=65),dict(y=-12,p=-28,y2=14,p2=-16),dict(p=4,e=2),dict(p=0),dict(d=118,p=0)][i])
