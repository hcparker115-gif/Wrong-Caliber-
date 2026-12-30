"""Shared pavement, salvage fittings and joinery for the Finders kit, cm."""
from world_kit import *
import random as rng
def block(k,p,d,b=0,r=O):
    return B(k,p,d,b,r)

def sign(k,x,y,z,w,h,frame='walnut',depth=3):
    block(frame,(x-depth/2,y,z),(depth,w+3,h+3),.55)
    tag(k,(x+.21,y,z),w,h)
    for s in S:
        for t in S:bolt((x+.55,y+s*(w/2-1.7),z+t*(h/2-1.65)),r=.81,k='brass')

def clock(x,y,z,r):
    C('ink',(x-1,y,z),r+1.6,5,'X',24)
    ring('brass',(x+2,y,z),r+.9,r-1,2,'X',24)
    v=[(x+2,y+r*cos(tau*j/32),z+r*sin(tau*j/32)) for j in range(32)]
    mesh('dial',v,[tuple(range(32))])

def fracture(x,y,z,direction,length,k='ink'):
    p=V((x,y,z));a=rd(direction);q=V((cos(a),sin(a),0));t=V((-q.y,q.x,0))
    v=[];f=[]
    for i in range(7):
        c=p+q*(length*i/6)+t*(rng.uniform(-2.5,2.5) if i else 0)
        v.extend([c,c+t*(2.1-.3*i)])
        if i:f.append((2*i-2,2*i,2*i+1,2*i-1))
    mesh(k,v,f)

def slab(x,y):
    for upper in (False,True):
        pts=[]
        for a,b,ang in [(x,y,0),(y,x,90),(x,y,180),(y,x,270)]:
            m=Matrix.Rotation(rd(ang),3,'Z')
            for j in range(23):
                u=-b+9+(2*b-18)*j/22
                dep=(rng.uniform(2,6) if upper else rng.uniform(.2,3))
                if j in (0,22):dep=8 if upper else 6
                if j in (6,7,15,16):dep+=12
                if j in (3,11,19) and not upper:dep=0
                if upper and j in (4,12,18):dep+=rng.uniform(4,10)
                pts.append(tuple((m@V((a-dep,u,0)))[:2]))
        P('con' if upper else 'ash',pts,5 if upper else 15,(0,0,17.5 if upper else 7.5),'XY',0)
    for a,b,ang in [(x,y,0),(y,x,90),(x,y,180),(y,x,270)]:
        i=batch()
        for j in (-.56,.21,.67):
            fracture(a-7,b*j,20.09,180+rng.uniform(-25,25),rng.uniform(24,36))
        at=(b-9)*4.5/11*(-1 if y==200 or (y==150 and ang==180) else 1)
        ring('rust',(a-11,-at,10),5.25,3.8,21,'X',12)
        C('black',(a-10,-at,10),3.84,1,'X',12)
        ring('iron',(a-6,-at,10),6.4,5,3,'X',12)
        hose('rubber',[(a-23,at-3,8),(a-8,at,6),(a-3,at+6,4),(a-3,at+10,5)],1.5,7)
        R('copper',(a-3,at+9,5),(a-3,at+14,7),.82,6)
        for j in (-.7,.04,.73):
            z=rng.uniform(13,16)
            block('con',(a-10,b*j,z),(8,rng.uniform(9,19),5),0,(13,14,27))
        group(i,O,ang)
    for s in S:
        for t in S:fracture(s*(x-10),t*(y-12),20.12,math.degrees(math.atan2(-t,-s)),36)

def lifting(side,top,roof,base=20):
    for s in S:
        for t in S:
            x=s*90;y=t*110
            block('iron',(x,t*(side+2),(base+top)/2),(8,3,top-base),.43)
            block('iron',(x,t*(side+110)/2,top),(8,side-106,3),.45)
            block('rust',(x,t*(side+2.5),base+9),(13,4,18),.5)
            for z in (base+5,base+14,top-10,top-26):
                bolt((x,t*(side+4.4),z),'Y',1.55)
            block('iron',(x,y,roof+1.5),(22,25,3),.65)
            block('iron',(x,y,(roof+265)/2),(8,14,265-roof),.6)
            for j in S:bolt((x+j*8,y,roof+3),'Z',1.45)
            ring('iron',(x,y,273),10,5.7,6,'X',20)
            ring('silver',(x,y,273),6.5,5.5,6.5,'X',20)

def tin(dx,dy,z,trim,side):
    block('walnut',(0,0,z-8),(2*dx-4,2*dy-5,11),1)
    block(trim,(0,0,z-5),(2*dx,2*dy,7),.72)
    block('slate',(0,0,z-1),(2*dx+2,2*dy+2,2),.45)
    for j in range(-5,6):block('slate',(j*dx/5.35,0,z+.8),(2.6,2*dy,1.9))
    for t in S:block('iron',(0,t*(dy-1),z+.5),(dx*2,3,2.5),.4)
    lifting(side,z+2,z+2)

def drain(x,y,top):
    C('iron',(x,y,(top+40)/2),4.25,top-40,n=12)
    for z in (46,128,top-8):
        C('rust',(x,y,z),5.22,5,n=12)
        block('iron',(x+3,y,z),(12,14,3))
    hose('iron',[(x,y,45),(x-1,y,37),(x-8,y,29),(x-15,y,29)],4.25,10)
    C('black',(x-15.15,y,29),3.45,.3,'X',10)
    C('iron',(x,y,top-2),5,10,n=12,end=9)

def door(x,y,width,top,colour):
    i=batch()
    block('ink',(-3,0,(top+20)/2),(6,width+10,top-20))
    block(colour,(1,0,(top+22)/2),(5,width,top-22),.55)
    for s in S:
        block('putty',(4,s*(width/2+3),(top+20)/2),(9,6,top-20),.5)
        block('walnut',(4,s*(width/2-6),70),(3,4,78))
    for z in (31,108,top-3):block('walnut',(4,0,z),(4,width-5,6),.25)
    block('putty',(4,0,top+2),(9,width+12,6),.4)
    block('walnut',(4,0,158),(4,width-14,79),.5)
    block('blind',(6.3,0,158),(.8,width-20,73))
    block(colour,(7,0,158),(2.5,3,74))
    block(colour,(7,0,160),(2.5,width-16,3))
    block('brass',(5,-width/2+6,112),(2,5,19),.4)
    C('brass',(9,-width/2+6,115),3,8,'X',10)
    block('brass',(5,0,86),(3,32,7),.5)
    block('ink',(6.62,0,86),(1,26,2))
    block('ash',(8,0,22),(21,width+14,4),.6)
    group(i,(x,y,0))

