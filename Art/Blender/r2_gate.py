"""Boundary gantry for the Boulevard, paired bowstring trusses and checkpoint shelters."""
from fk_common import *
from cityworld import debris
from random import uniform as U
b=block
def gate():
    for s in S:
        y=s*3040
        b('ash',(0,y,12),(800,480,24),3)
        b('con',(0,y,32),(770,450,20),2)
        b('spall',(-105,y,225),(348,343,368),5)
        b('ash',(-105,y,720),(280,265,652),4)
        for z,wide,h in [(88,380,67),(386,362,52),(442,303,31),(1010,319,55),(1080,395,86),(1140,427,41)]:
            b('con',(-105,y,z),(wide,wide,h),3)
        for t in S:
            for u in S:b('spall',(-105+t*126,y+u*126,721),(46,46,572),3)
            for j in range(-2,3):b('con',(-105+t*145,y+j*38,714),(18,19,531),1)
            b('yellow',(-105,y+t*173,198),(345,10,29))
            b('rust',(-105,y+t*141,871),(289,15,19))
        x=218
        b('teal',(x,y,107),(264,326,130),2)
        b('dark',(x,y,226),(237,301,124))
        for z,h,k in [(57,15,'iron'),(146,13,'cream'),(165,9,'iron'),(288,24,'teal'),(315,17,'iron'),(326,6,'rust')]:
            b(k,(x,y,z),(307 if z>300 else 275,371 if z>300 else 339,h),1.7)
        for t in S:
            for j in range(4):
                yy=y-117+j*78
                if t==1 and j==(1 if s<0 else 2):
                    P('glass',[(-37,-52),(37,-52),(37,-5),(15,-42),(8,-28),(-24,-48),(-37,27)],5,(x+126,yy,224),'YZ',0)
                    b('glass',(x+126,yy,264),(6,74,23))
                    b('black',(x+120,yy,211),(4,76,77))
                else:b('glass',(x+t*126,yy,224),(6,74,104))
                b('cream',(x+t*132,yy-38,224),(8,6,112))
            for j in range(3):
                xx=x-83+j*83
                b('glass',(xx,y+t*156,224),(79,5,104))
                b('cream',(xx-40,y+t*163,224),(6,9,112))
            b('cream',(x,y+t*163,249),(259,9,6))
            b('cream',(x+t*132,y,249),(9,320,6))
            for u in S:b('teal',(x+130*t,y+u*160,224),(17,19,123),1)
            for j in range(10):b('iron',(x-117+26*j,y+164*t,100),(4,4,72))
        b('iron',(364,y,156),(45,326,9),1)
        for j in range(4):b('cream' if j%2 else 'buff',(365,65+y,161+j*.73),(28,41,.68),0,(0,0,U(-12,12)))
        b('iron',(360,y-113,114),(18,42,54),1.8)
        for j in range(7):b('black',(370,y-113,104+4*j),(3,29,2))
        C('red',(371,y-113,94),4,5,'X',10)
        hose('rubber',[(361,y-134,112),(361,y-141,84),(360,y-125,71),(345,y-118,70)],2,6)
        sign('stop',358,y,102,123,58,'cream',6)
        for j in range(11):b('slate',(x-135+27*j,y,330),(3,360,4))
        for t in S:
            yy=y+202*t
            for xx in (-320,332):
                C('iron',(xx,yy,91),13,100,n=12,b=1)
                for z in (82,114):C('yellow',(xx,yy,z),13.5,16,n=12)
                C('rust',(xx,yy,49),19,14,n=12)
            debris(-68,yy,42,147,13,26,.38)
        yy=y-s*197
        b('iron',(75,yy,339),(46,45,594),2)
        for j in range(8):b('cream' if j%2 else 'red',(75,yy,651+j*44),(24,18,44))
        b('iron',(104,yy,469),(27,67,192),3)
        for j in range(3):
            z=411+58*j
            C('red' if j==2 else 'black',(120,yy,z),22,12,'X',16)
            ring('iron',(132,yy,z),26,22,30,'X',16)
        for x0 in (-220,10):
            C('iron',(x0,y,1241),14,180,n=10)
            C('cream',(x0,y,1346),27,51,n=10)
            C('rust',(x0,y,1379),37,16,n=10,end=17)
    for x in (-202,90):
        for z,h,m in [(1110,20,'rust'),(1145,53,'iron'),(1176,12,'rust')]:
            b(m,(x,0,z),(64 if h<30 else 37,5960,h),1.2)
        def rise(j):return 1234+336*(1-(j/12)**2)
        for j in range(-12,13):
            y=245*j;z=rise(j)
            b('iron',(x,y,(1160+z)/2),(29,24,z-1160))
            for h in (1150,z):
                b('rust',(x,y,h),(48,61,49))
                for u in S:C('silver',(x,y+18*u,h),4,53,'X',6)
            if j==12:continue
            q=rise(j+1)
            beam('rust',(x,y,z),(x,y+245,q),41,44)
            beam('iron',(x,y,z if j%2 else 1166),(x,y+245,1166 if j%2 else q),18,16)
            if x==90:
                b('iron',(-56,y,1148),(310,17,28))
                beam('iron',(-202,y,z),(90,y+245,q),12,15)
        i=batch()
        sign('district',150,0,1340,1510,298,'iron',30)
        for u in S:
            b('cream',(152,0,1340+u*153),(12,1530,10),1)
            b('iron',(158,1280*u,1258),(18,65,272))
            C('cream',(176,1280*u,1275),128,22,'X',40)
            mesh('limit',[(188,1280*u+128*cos(tau*j/40),1275+128*sin(tau*j/40)) for j in range(40)],[tuple(range(40))])
            for j in range(4):
                y=u*(1690+268*j)
                b('yellow',(131,y,1144),(15,130,77))
        if x<0:group(i,(-112,0,0),180)
    b('iron',(-56,0,1590),(344,92,20),1)
    for j in (-1,1):
        curve('rubber',[(115,j*y,z) for y,z in [(762,1450),(1010,1387),(1620,1367),(2050,1405),(2510,1262),(2900,1190)]],5,7)
