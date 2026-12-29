"""Small roadside assets, cm. Lamp pivots are their parent ground origins."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from world_kit import *
@model(-62,23,(.13,-.1,.80),.23)
def Fuel_Drum():
    profile=[(0,.8),(27,.8),(28.6,1.5),(28.6,6)]
    for z in [14,17,20,30,57,67,70,73]:
        a=2 if z in (30,57) else 1
        profile.extend([(28.6,z-a),(28.6+.56*a,z-.35*a),(28.6+.56*a,z+.35*a),(28.6,z+a)])
    profile.extend([(28.6,84),(28,87),(26,87),(25,86.4),(0,86.4)])
    o=L('red',O,profile,n=80)
    for v in o.data.vertices:
        x,y,z=v.co
        v.co.y+=2.1*math.exp(-((z-72)/11)**2-((x-9)/10)**2-((y+27)/9)**2)
    for z in (1.5,88.5):
        ring('iron',(0,0,z),29.78,27.6,3,n=64,b=.55)
        ring('silver',(0,0,z),30,29.5,1.2,n=64)
    for z in (30,57):ring('red',(0,0,z),30,28,2.1,n=48,b=.5)
    for z in (10,81):ring('red',(0,0,z),28.97,28,1.8,n=48,b=.4)
    for z in (34,53):ring('cream',(0,0,z),28.82,28,1.3,n=80)
    for x,y,r in ((14,11,4.3),(-15,-12,2.6)):
        C('iron',(x,y,86.7),r+1,1.3,n=24)
        ring('silver',(x,y,87.5),r,r-.75,1.4,n=24,b=.14)
        C('iron',(x,y,87.6),r-.75,1.5,n=8,b=.22)
        B('silver',(x,y,88.4),(r*1.35,1,.6),.12,(0,0,25))
    # Sheet follows the curved barrel instead of floating at the tangent.
    v=[];f=[]
    for j in range(33):
        a=(j-16)*.031
        for z in (36.4,50.6):v.append((28.83*cos(a),28.83*sin(a),z))
        if j:f.append((2*j-2,2*j,2*j+1,2*j-1))
    mesh('fuel',v,f)
@model(-31,14,(0,-.04,2.17),.51)
def Beacon():
    for i in range(3):
        start=batch()
        B('iron',(51,0,2.5),(22,14,5),1)
        C('silver',(51,0,6),4,14,'Y',12)
        beam('iron',(51,0,7),(6,0,87),7,9,1)
        beam('red',(49,0,12),(25,0,55),8.5,10,1)
        for t in S:
            beam('silver',(4,t*4,32),(34,t*4,37),2,3,.35)
            for x,z in ((34,37),(51,6),(6,84)):bolt((x,t*7,z),'Y',2)
        group(start,O,120*i)
    C('iron',(0,0,66),5,100,n=22)
    for z in (31,85,99,191,229):
        C('iron',(0,0,z),8,10,n=20,b=.8)
        C('silver',(0,0,z+3),8.4,2,n=24)
    for i in range(7):C('cream' if i%2 else 'red',(0,0,109+i*18),4.8,18,n=28)
    B('iron',(0,0,190),(9,160,12),1)
    for j in range(8):B('red' if j%2 else 'cream',(0,-70+20*j,190),(10,19.7,13),.6)
    for t in S:
        beam('silver',(0,0,154),(0,56*t,186),4,4,.5)
        B('iron',(0,75*t,190),(12,9,16),1)
        for s in S:bolt((s*6,t*75,190),'X',2)
        B('iron',(0,t*5,201),(10,2,32),.7)
    arrow=[(-41,-8),(18,-8),(18,-19),(47,0),(18,19),(18,8),(-41,8)]
    P('iron',arrow,6,(0,0,214),'XZ',1)
    P('yellow',[(x*.96,y*.91) for x,y in arrow],6.5,(0,0,214),'XZ',.6)
    for t in S:
        for x in (-34,12):bolt((x,3.5*t,214),'Y',1.5,'iron')
    for z,r,h in ((237,12,6),(256,12,4),(259,7,2)):C('iron',(0,0,z),r,h,n=24,b=.55)
    for j in range(6):C('silver',(10.2*cos(j*pi/3),10.2*sin(j*pi/3),247),.78,18,n=8)
    ring('silver',(0,0,247),11,10,1.3,n=24)
@model(-31,20,(0,-.07,2.47),.112)
def Beacon_Lens():
    L('lamp',O,[(0,239),(9,239),(9.6,241),(9.6,252),(8,255),(0,255)],n=32)


@model(-62,15,(.16,-.24,1.20),.41)
def Fuel_Pump():
    B('iron',(0,0,5),(55,82,10),2,n=2)
    B('silver',(0,0,11),(48,74,5),1)
    B('red',(0,0,58),(44,70,93),4,n=3)
    B('rubber',(0,0,102),(46,72,7),2)
    B('cream',(0,0,133),(47,76,60),5,n=3)
    for s in S:
        B('iron',(22*s,0,58),(2,59,80),1)
        B('red',(23*s,0,58),(2,56,77),1)
        for j in range(7):B('iron',(24*s,0,29+j*3),(2.8,36,1.6),.4,(0,20*s,0))
        for t in S:
            for z in (25,91):bolt((24*s,t*24,z),'X',1.2)
        B('iron',(24*s,0,136),(4,63,39),2,n=2)
        B('silver',(26*s,0,136),(2,59,35),.8)
        tag('meter',(27.25*s,0,136),55,31,0 if s==1 else 180)
        tag('diesel',(24.3*s,0,72),45,16,0 if s==1 else 180)
        for y in (-26,26):
            for z in (121,151):bolt((27.4*s,y,z),'X',1,'iron')
        for z in (53,86):B('cream',(24*s,0,z),(.6,56,1.6),0)
    B('red',(0,0,162),(51,80,8),3,n=2)
    B('silver',(0,0,158),(50,79,2),.6)
    B('iron',(0,0,169),(20,43,7),1.4)
    B('iron',(0,0,188),(20,43,4),1.6)
    for y in (-20,-7,7,20):
        for x in (-9,9):C('silver',(x,y,179),.85,16,n=8)
    C('iron',(0,-38,139),6,12,'Y',18)
    C('silver',(0,-45,139),4.6,6,'Y',8)
    for j in range(5):C('silver',(0,-47-j*1.4,139),3.2,1,'Y',12)
    for y in (-22,22):C('silver',(25,y,98),1.7,3,'X',6)
    curve('rubber',[(0,-45,139),(0,-55,138),(0,-65,125),(1,-70,65),(5,-67,23),(13,-54,16),(18,-48,33),(18,-46,86)],2.45,12,8)
    for z in (80,83,86):C('silver',(18,-46,z),3.4,2,n=14)
    B('iron',(12,-36,106),(23,9,41),2)
    B('rubber',(14,-40,107),(16,5,32),1)
    # Cast nozzle with loop guard and polished spout
    beam('red',(18,-46,85),(8,-47,110),7,7,1)
    beam('silver',(18,-46,86),(23,-46,90),3,4,.4)
    beam('silver',(23,-46,90),(18,-46,106),3,4,.4)
    beam('silver',(18,-46,106),(10,-46,108),3,4,.4)
    beam('iron',(12,-46,104),(18,-46,94),2,3,.4)
    C('red',(8,-46,112),6,13,'Y',16,b=.7)
    curve('silver',[(8,-46,112),(6,-46,120),(4,-42,124),(4,-35,124)],2.3,10)
    C('iron',(5,36,87),8,9,'Y',24)
    beam('silver',(5,41,87),(5,41,67),3,3,.4)
    C('rubber',(5,46,67),2.7,12,'Y')
@model(-62,15,(.08,-.08,1.79),.17)
def Fuel_Pump_Lens():B('lamp',(0,0,179),(17,39,15),2,n=3)

def gear(x,y,z,r,wid,tilt):
    i=batch()
    ring('iron',O,r,r*.67,wid,n=28,b=.3)
    ring('silver',O,r*.39,r*.21,wid*1.45,n=20,b=.25)
    for j in range(6):
        a=j*pi/3
        beam('iron',(r*.28*cos(a),r*.28*sin(a),0),(r*.76*cos(a),r*.76*sin(a),0),r*.19,wid*.72,.24)
    for j in range(20):
        a=j*pi/10
        B('silver',(r*cos(a),r*sin(a),0),(r*.24,r*.16,wid*.95),.25,(0,0,18*j))
    turn(i,(x,y,z),tilt)
@model(-49,34,(.14,-.11,.5),.32)
def Parts_Crate():
    B('iron',(0,0,5),(87,57,6),1)
    for s in S:
        B('iron',(31*s,0,2),(16,58,4),.6)
        B('teal',(42*s,0,30),(3,54,49),.7)
        B('teal',(0,27*s,30),(84,3,49),.7)
        for t in S:
            B('iron',(42*s,27*t,30),(6,6,58),.7)
            for z in (6,54):
                B('yellow',(42*s,27*t,z),(6,6,12),.6)
                for dz in (-3,3):bolt((44.65*s,27*t,z+dz),'X',.8,'iron')
        for z in (10,54):
            B('iron',(0,28*s,z),(85,4,5),.55)
            B('iron',(43*s,0,z),(4,54,5),.55)
        for j in (-32,-23,23,32):B('teal',(j,28*s,31),(4,3.5,40),.55)
        B('iron',(0,28*s,34),(42,3,14),.6)
        tag('salvage',(0,29.6*s,34),40,12,90*s)
        B('iron',(43*s,0,41),(3,28,10),.6)
        C('silver',(43.9*s,0,44),1.1,25,'Y',12)
    for j in range(4):
        C('iron',(-22+j*13,0,19),6,47,'Y',14)
        for t in S:C('brass',(-22+j*13,17*t,19),7,5,'Y')
    B('rubber',(0,0,26),(75,44,4),1)
    gear(-18,-5,41,17,6,(16,31,4))
    gear(5,11,37,12,5,(-26,4,-8))
    gear(13,-12,34,9,5,(18,0,0))
    for y in (-14,1,16):
        C('silver',(30,y,39),4.8,24,n=16,b=.4)
        for z in (33,37,46):ring('brass',(30,y,z),6,4,2,n=20)
        C('iron',(30,y,53),3.5,6,n=8)
    curve('red',[(-34,16,29),(-29,17,47),(-21,18,51),(-12,18,44),(-7,16,32)],1.5)
    B('iron',(42,-19,44),(4,12,14),1)
    ring('silver',(43.8,-19,44),5.5,4.2,2,'X',20,b=.22)
@model(-55,23,(.45,-.19,.44),.047)
def Parts_Crate_Lens():C('lamp',(44.4,-19,44),4.1,1.2,'X',24,b=.65)
if __name__=='__main__':run()

