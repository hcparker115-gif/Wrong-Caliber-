"""Run grab16_maps.py first. Background Blender 5.3, -- all or a list of Grab_* keys."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sv16_kit as sv
from sv16_models import *
import grab16_spec as spec

OX='oxide16'
SH='grind'
def stud(x,y,z,r=1.65,k=SIL,a='X'):
    bolt16((x,y,z),a,r,k)

def head():
    # Rope centres follow the two tangents of the grooved equalizer sheaves.
    for s in S:
        x=23.1*s
        C(N,(x,0,-16),2.28,32,'Z',10)
        C(SIL,(x,0,-18.7),3.55,11,'Z',10)
        for z in (-14,-22):C(I,(x,0,z),4.1,2.2,'Z',10)
        x=13*s
        L(K,(x,0,-34),[(0,-8),(12.6,-8),(12.6,-3.6),(10,-2.4),(10,2.4),
                        (12.6,3.6),(12.6,8),(0,8)],'Y',16)
        # Outer guards narrow into the cylinder's crown.
        face=[(-29,-23),(29,-23),(33,-28),(33,-39),(22,-53),(-22,-53),(-33,-39),(-33,-28)]
        P(Y,face,4.7,(0,s*11,0),'XZ',.82)
        box('bands',(0,s*13.49,-45.6),(43,.6,8.3))
        for t in S:
            C(K,(t*13,s*14,-34),7.52,2.15,'Y',12)
            C(I,(t*13,s*15.2,-34),5.8,2.7,'Y',12)
            stud(t*13,s*16.75,-34,3.7,SIL,'Y')
            stud(t*28,s*13.62,-31,1.45,I,'Y')
        box(OX,(s*24.3,0,-48),(8,20,12),1.1)
        C(I,(s*21.7,0,-68),4.65,34,'Z',12)
        C(SIL,(s*21.7,0,-85.5),3.47,19,'Z',12)
        for z in (-56,-80):C(Y,(s*21.7,0,z),5.43,3.7,'Z',10)
        hose(N,[(s*22,-4,-56),(s*29,-5,-54),(s*33,-5,-57),(s*34,-5,-64),
                (s*33,-6,-78),(s*30,-7,-85),(s*23,-9,-89),(s*20,-9,-94)],1.82,8)
        hose(CO,[(s*22,4,-56),(s*30,6,-58),(s*31,6,-64),(s*29,6,-79),(s*21,8,-87),
                 (s*19,8,-94)],1.13,7)
        for y in (-9,8):C(BR,(s*19.5,y,-93),2.64,5,'Z',6)
    box(I,(0,0,-51.5),(53,27,5),.7)
    C(G,(0,0,-65),14.7,25,'Z',20)
    for z in (-56,-75):C(K,(0,0,z),15.5,4.5,'Z',18)
    C(OX,(0,0,-79),13.7,4.5,'Z',16)
    C(SH,(0,0,-86),9.95,14,'Z',16)
    C(I,(0,0,-93),14,5,'Z',16)
    for s in S:
        box(G,(0,s*14.4,-65.5),(22,3,13),.8)
        box('number16',(0,s*16.12,-65.5),(12,.65,11))
    # Crosshead supports the two independent hinge lines. Journals end just shy of the rotating hubs.
    P(G,[(-28,-101),(-19,-92),(19,-92),(28,-101),(28,-115),(21,-121),(-21,-121),(-28,-115)],
      46,O,'XZ',1.2)
    for s in S:
        C(K,(0,16*s,-112),10.35,54,'X',16)
        C(SIL,(0,16*s,-112),5.2,58,'X',16)
        box(I,(0,24.5*s,-105.5),(49,4.4,14),.82)
        box('name16',(0,26.8*s,-105.5),(35,.67,10))
        for t in S:stud(21*t,27*s,-105.5,1.8,BR,'Y')
        box(OX,(27.82*s,0,-106),(1.64,8,13))
        stud(28.66*s,0,-106,1.63,K)

def jaw(large):
    # Author in the plane of the curl. u = head Y, v = depth below pin, not deck Z.
    w,b,D,H,count=spec.jaws['Grab_JawL' if large else 'Grab_Jaw']
    skin=w-(9 if large else 7)
    back=b-6
    paint=OX if large else G
    def plate(k,outline,x,width,bevel=0):
        P(k,[(16-u,-v) for u,v in outline],width,(x,0,0),'YZ',bevel)
    def bar(k,x,u,v,dx,du,dv,bev=0):
        box(k,(x,16-u,-v),(dx,du,dv),bev)
    def rivet(x,u,v,r=1.65,k=SIL):stud(x,16-u,-v,r,k)
    # Folded outer skin and worn inner liner have independent turn radii.
    outer=[(12,D-4.6),(.32*b,D-5.8),(.49*b,D-9),(.67*b,D-15),
           (.81*b,D-25),(back-2,D-37),(back,D-48),(back,H)]
    inner=[(12,D-10),(.32*b,D-11),(.48*b,D-14),(.64*b,D-20),
           (.76*b,D-29),(back-7,D-39),(back-5,D-49),(back-5,H)]
    plate(paint,outer+inner[::-1],0,2*skin,.53)
    liner=[(u-1.1,v-1.1) for u,v in inner]
    plate(I,[(u+.5,v+.5) for u,v in inner]+liner[::-1],0,2*skin-3)
    # A continuous zero-plane knife, then alternating lower bite tips in separate X lanes.
    plate(SH,[(0,D-4),(14,D-4.65),(19,D-6),(18,D-10.2),(9,D-10.7),(0,D-6.7)],0,2*skin+4)
    bar(K,0,14,D-9.7,2*skin-4,8,3,.45)
    step=(skin-2)/count
    for j in range(count):
        x=(2*j-count+.5)*step
        plate(I,[(4,D-1.5),(6,D-.35),(22,D-4.5),(22,D-8.3),(6,D-7),(4,D-4.6)],x,step*.86)
        plate(SH,[(-3.05,D-1.24),(0,D),(6,D),(9,D-.88),(7,D-4.3),(0,D-2.65)],x,step*.87)
        C(BR,(x,16-16,-D+7.7),1.42,3.8,'Z',6)
    # The load-bearing rail ties the two triangular hinge straps to the rolled shell.
    bar(K,0,back-2,H,2*skin+4,11,10,1.1)
    bar(Y,0,back-2,H-4,2*skin+5,12,4.2,.7)
    bar(paint,0,back+.75,H+13,2*skin,2.4,19,.55)
    bar('name16',0,back+2.12,H+13,53,1,12.5)
    for s in S:
        # Outboard pins, reeded caps and thrust washers. Nothing crosses the journal ends.
        x=s*33.52
        plate(I,[(7,2),(10,-5),(19,-8),(27,-2),(back-1,H-7),(back-4,H+6),
                 (back-17,H+3),(23,19),(21,H+20),(11,H+21)],x,7.8,.85)
        plate(paint,[(15,6),(23,1),(back-6,H-6),(back-13,H-1)],s*37.62,1.65,.34)
        plate(Y,[(13,12),(18,14),(17,H+15),(12,H+15)],s*37.61,1.52)
        C(K,(x,0,0),10.28,8.44,'X',20)
        C(Y,(s*37.3,0,0),8.6,1.34,'X',16)
        C(SIL,(s*37.86,0,0),6.7,1.42,'X',16)
        rivet(s*38.65,16,0,4.3,K)
        # Diagonal stays spread the load to the end walls. The shallow front rail leaves the mouth open.
        beam(K,(x,1,-H*.55),(s*(skin-1),-4,-H-16),5.3,6.1)
        beam(paint,(x,16-(back-17),-H+17),(s*(skin-2),16-back+2,-H),5.45,6.8)
        bar(I,x,back-4,H+1,12,14,14)
        bar(Y,x,back+3.5,H+6,10,4,22)
        for v in (H,H+13):stud(x,16-back-5.6,-v,1.8,SIL,'Y')
        # End cheeks follow the bowl right down to the knife. The centreline gap is above the edge.
        contour=[(.28,D-7),(.28,H+21),(13,H+11),(back-9,H-3),(back,H)]+outer[-2::-1]
        plate(paint,contour,s*skin,4.6,.68)
        border=[(1.8,H+23),(14,H+12),(back-6,H-3),(back,H+2),(14,H+19),(1.8,H+32)]
        plate(K,border,s*(skin+2.55),2.4)
        plate(I,[(1.8,H+22),(8,H+19),(8,D-7),(1.8,D-7)],s*(skin+2.57),2.43)
        plate(K,outer+[(u-4.5,v-4.5) for u,v in outer[::-1]],s*(skin+2.25),3.2)
        bar('number16',s*(skin+2.55),b*.44,H+32,1.1,34 if large else 29,27)
        for u,v in [(5,H+25),(5,D-14),(19,H+14),(back-10,H+4),(.68*b,D-20),(.38*b,D-10)]:
            rivet(s*(skin+4.03),u,v,1.85)
        # Two or three external wear runners, replaceable at the heel.
        for u in ([.314,.54,.955] if large else [.487,.945]):
            xx=s*u*skin
            plate(I,outer[1:]+[(min(b,a+3.9),v+2.4) for a,v in outer[:0:-1]],xx,6.3)
        bar('bands',s*(skin-16),back+2.15,H+12,17 if large else 15,1.1,12.5)
        if large:
            # Bolt-on extension shoe with contrasting paint, splice plates and two rows of rivets.
            plate(G,[(57,H+7),(back-6,H-2),(back+1,H+4),(back+1,D-41),
                     (.79*b,D-22),(55,D-11),(48,D-18),(69,D-36),(73,H+20)],s*(skin+4.3),4.65)
            for u,v in [(62,H+10),(76,H+7),(90,H+5),(98,H+13),(98,H+26),(96,D-41),
                        (89,D-33),(81,D-25),(70,D-21),(58,D-17)]:
                rivet(s*(skin+6.84),u,v,2.13)
            bar(K,s*72,back+2.7,H+15,10,4.5,29)
            for v in (H+7,H+17,H+26):stud(s*72,16-back-5.34,-v,1.94,BR,'Y')
    bar(K,0,16,H+17,2*skin+1,7,7,.72)
    bar(Y,0,16,H+14,2*skin+3,7.5,3,.45)
    for s in S:
        bar(OX,s*33.52,16,H+17,12,11,12)
        stud(s*33.52,6.47,-H-17,2.35,SIL,'Y')

from grab16_deck import rest,hopper
def generate_grab(k):
    if k in spec.jaws:jaw(k.endswith('L'))
    else:{'Grab_Head':head,'Grab_Hopper':hopper,'Grab_Rest':rest}[k]()

def configure():
    sv.limits.update(spec.limits)
    sv.generate=generate_grab
    sv.palette=lambda k:spec.palette

if __name__=='__main__':
    configure()
    for k in spec.limits if 'all' in sv.args else sv.args:
        if k not in spec.limits:continue
        if 'count' in sv.args:
            sv.init16()
            generate_grab(k)
            keys['SV_'+k]=spec.palette
            a=assemble('SV_'+k)
            print('COUNT',k,len(a.data.polygons),flush=True)
        else:sv.build(k)
