"""Blender -b --factory-startup -P courier.py -- Courier_Skiff Courier_Fan Courier_Skiff_Lens Courier_Bin City_Pad --final
Skid contact is the datum. Hubs (±220,±100,112), bin feet (±69,0,56), in cm.
"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from world_kit import *
@model(-36,32,(2.05,-.84,1.03),1.06)
def Courier_Skiff():
    # Hollow lower truss and a twin roller bed. Side keepers stop short of the bin envelope.
    for t in S:
        y=t*76
        B('iron',(0,y,48),(371,14,22),3)
        B('teal',(0,t*83,60),(293,11,25),2)
        B('silver',(0,t*83,73),(293,11.6,3),.6)
        B('iron',(0,t*90,55),(277,4,7),.6)
        for x in (-135,-103,0,103,135):
            B('yellow',(x,t*86,69),(10,15,31),1.5)
            bolt((x,t*94,65),'Y',2)
        for x in (-69,69):
            B('rubber',(x,t*90,62),(51,2,16),.6)
            B('cream',(x,t*91.2,62),(48,1,13),.5)
            for u in S:bolt((x+u*22,t*92,62),'Y',1)
        # Bent skid runner, laminated sole, and sprung A frames
        P('iron',[(-203,20),(-171,0),(171,0),(203,20),(199,28),(165,12),(-165,12),(-199,28)],13,(0,t*87,0),'XZ',2)
        B('rubber',(0,t*87,3),(339,15,6),1.3)
        for s in S:
            for u in S:
                beam('silver',(s*132,t*87,9),(s*132+u*29,t*75,46),8,10,1)
            C('iron', (s*132,t*87,12),8,20,'Y',16)
            bolt((s*132,t*98,12),'Y',4,'yellow')
            beam('iron',(s*156,t*76,51),(s*202,t*52,93),15,17,1)
            curve('rubber',[(s*70,t*89,45),(s*123,t*90,41),(s*161,t*78,53),(s*180,t*53,84)],2.4)
    for x in (-137,0,137):
        B('iron',(x,0,48),(6,158,19),1)
    for s in S:
        B('rubber',(69*s,0,47),(131,138,12),1)
        for j in range(7):
            x=s*(14+18*j)
            C('silver',(x,0,51),5,132,'Y',16)
        for y in (-52,52):B('yellow',(s*139,y,65),(6,31,21),1)
        # Front optical blister and rear power unit
        i=batch()
        P('teal',[(141,51),(253,58),(283,80),(283,112),(251,137),(159,137),(142,114)],66,O,'XZ',3)
        B('iron',(206,0,79),(127,78,20),3)
        B('cream',(205,0,137),(97,65,7),2)
        B('iron',(205,0,141),(65,53,3),1.2)
        for j in range(9): B('silver',(179+j*6.4,0,143),(2.9,47,3),.45,(0,18,0))
        for t in S:
            B('iron',(160,t*49,95),(33,56,30),2,(0,0,23*t))
            B('iron',(255,t*37,96),(39,27,24),2)
            B('yellow',(154,t*41,106),(14,19,40),2)
            B('rubber',(279,t*24,99),(21,19,20),3)
            ring('silver',(289,t*24,99),9,6.8,6,'X',24)
            curve('rubber',[(161,t*24,128),(165,t*33,138),(179,t*42,126),(194,t*37,113)],2)
        B('iron',(284,0,97),(14,29,32),3)
        if s==1:
            for r,l,x,k in [(13,9,290,'rubber'),(11,5,296,'silver'),(9,3,298.5,'glass')]:C(k,(x,0,97),r,l,'X',32)
        else:
            B('teal',(294,0,97),(11,29,29),2)
            for j in range(5):B('iron',(299,0,87+5*j),(2,24,2),.3)
            C('iron',(160,25,139),4,10)
            C('silver',(160,25,151),1.6,18)
            C('rubber',(160,25,157),2.5,6)
            for j in range(4):C('silver',(160,25,141+2*j),4,1)
        for t in S:
            curve('iron',[(182,t*30,139),(182,t*30,148),(191,t*30,150),(224,t*30,150),(230,t*30,148),(230,t*30,139)],1.65)
            for xx in (182,230):C('silver',(xx,t*30,140),3.5,3,n=10)
        group(i,O,0 if s==1 else 180)
        for t in S:
            x,y=220*s,100*t
            # Bell mouth, black throat, rolled rub rails and stator under the rotor
            L('teal',(x,y,0),[(65,85),(72,81),(76,85),(78,92),(78,128),(75,134),(67,134),(64,128),(64,97),(65,85)],n=64)
            ring('rubber',(x,y,109),65,63,39,n=64)
            ring('yellow',(x,y,133),78,65,5,n=64,b=.8)
            ring('iron',(x,y,89),79,70,8,n=64)
            ring('silver',(x,y,124),79,77,3,n=64)
            ring('iron',(x,y,102),78.6,77,6,n=64)
            for j in range(4):
                aa=tau*j/4+pi/4
                B('iron',(x+71*cos(aa),y+71*sin(aa),135.55),(10,8,.3),0,(0,0,45+j*90))
            for j in range(12):
                a=j*tau/12
                bolt((x+71*cos(a),y+71*sin(a),136),'Z',1.55,'iron')
                if j%3==0:
                    beam('iron',(x,y,91),(x+68*cos(a),y+68*sin(a),93),7,8,1)
                if j%2==0:
                    B('iron',(x+78*cos(a),y+78*sin(a),111),(4,8,35),.7,(0,0,30*j))
            C('iron',(x,y,90),16,22,n=24)
            C('silver',(x,y,102),8,5,n=24)
            C('rubber',(x,y,80),12,9,n=24)
            for j in range(4):C('silver',(x,y,81+j*3),16.5,1,n=24)
            B('silver',(x,t*177.3,109),(26,4,13),1)
            for q in S:bolt((x+10*q,t*179.675,109),'Y',1.3,'iron')
@model(-22,49,(.23,-.11,0),.32)
def Courier_Fan():
    for j in range(9):
        i=batch()
        P('iron',[(7,-4),(31,-9),(54,-6),(60,-1),(59,6),(39,5),(21,9),(7,4)],2.2,O,'XY',.6)
        P('yellow',[(53,-6),(57,-3),(56,5.8),(52,5.6)],2.45,O,'XY',.25)
        turn(i,O,(18,0,j*40))
    L('silver',O,[(0,-7),(11,-7),(14,-4),(14,3),(11,7),(7,9),(0,9)],n=32)
    C('rubber',(0,0,8.4),7,2.8,n=24)
    C('yellow',(0,0,10),4,2,n=6)
    ring('iron',(0,0,6.4),11.4,10.7,1.1,n=40)
    for j in range(9):bolt((10*cos(tau*j/9),10*sin(tau*j/9),7.25),'Z',1.1,'iron')
@model(-36,28,(2.91,-.24,.99),.097)
def Courier_Skiff_Lens():
    for s in S:
        for t in S:
            C('lamp',(s*291,t*24,99),6.6,4,'X',24,b=.6)
            B('lamp',(s*220,t*179.65,109),(16,.7,8),1,n=2)
@model(-32,31,(.56,-.36,.58),.44)
def Courier_Bin():
    B('iron',(0,0,11),(125,125,8),1)
    for x in (-55,0,55):B('iron',(x,0,5),(16,122,10),1)
    for j in range(4):
        i=batch()
        P('teal',[(53,13),(57,13),(62,83),(58,83)],120,O,'XZ',1)
        for y in (-41,-21,0,21,41):
            B('teal',(59.6,y,48),(5,7,66),1.1,(0,4,0))
        B('iron',(61,0,81),(8,128,8),1)
        B('yellow',(63,0,83),(4,120,4),.55)
        B('iron',(61,61,47),(8,8,74),1)
        B('yellow',(60,60,85),(10,10,10),1.3)
        C('rubber',(60,60,89.9),3.1,.2,n=12)
        B('iron',(63,0,55),(2,51,20),.65)
        tag('bin',(64.1,0,55),48,17)
        for y in (-35,35):
            B('iron',(62.3,y,68),(3,17,10),.7)
            B('rubber',(64,y,68),(1,13,6),.35)
            C('silver',(64,y,71),1,16,'Y')
        for y in (-52,52):
            B('silver',(63,y,73),(3,9,13),.6)
            bolt((64.5,y,71),'X',1.4,'iron')
        group(i,O,j*90)
@model(-28,50,(2.90,-1.87,.07),.59)
def City_Pad():
    B('iron',(0,0,2.7),(660,440,5.4),1)
    for i in range(6):
        for j in range(4):
            x=-275+110*i;y=-165+110*j
            B('iron',(x,y,6.2),(109.4,109.4,2.1),.45)
            for s in S:
                for t in S:bolt((x+49*s,y+49*t,7.2),'Z',1.45,'silver')
    B('landing',(0,0,7.4),(306,306,.28),0)
    for s in S:
        for j in range(3):B('stripe',((j-1)*197,s*205,7.4),(196,18,.4),0)
        for j in range(2):B('stripe',(s*316,(j-.5)*183,7.4),(182,18,.4),0,(0,0,90))
        for t in S:
            for x,y,l,h in [(239,151,78,7),(275,121,7,66)]:B('yellow',(x*s,y*t,7.4),(l,h,.45),0)
            for x in (154,310):
                B('rubber',(x*s,t*204,7.58),(30,16,.54),.22)
                B('lamp',(x*s,t*204,7.91),(23,10,.18),0)
                for u in S:B('iron',(x*s+u*12,t*204,7.95),(.7,12,.1),0)
            for y in (87,):
                B('cream',(205*s,t*y,7.4),(79,5,.4),0)
def loaded():
    w.reset();objects=[]
    for name,points in [('City_Pad',[(0,0,-8)]),('Courier_Skiff',[O]),('Courier_Skiff_Lens',[O]),
                        ('Courier_Fan',[(s*220,t*100,112) for s in S for t in S]),
                        ('Courier_Bin',[(s*69,0,56) for s in S])]:
        bpy.ops.import_scene.fbx(filepath=os.path.join(w.EXPORT,name,'SM_'+name+'.fbx'),use_image_search=False)
        base,=bpy.context.selected_objects
        io.apply_maps(base,name)
        for i,p in enumerate(points):
            o=base if not i else w.dup(base)
            o.location=V(p)*.01;objects.append(o)
        if name=='Courier_Fan':
            assert max(v.co.xy.length for v in base.data.vertices)<.63
            assert min(v.co.z for v in base.data.vertices)+1.12>1.045
    render(objects,'Courier_Skiff_loaded',(-32,22),(.75,-.72,.79),.86)
if __name__=='__main__':
    if '--loaded' in sys.argv:loaded()
    else:run()

