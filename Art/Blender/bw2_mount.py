from bw_kit import *
from bw_kit_review import section
def mount(put,phase):
    section('07   /   Three mouths')
    for k in ('Intake_M','Intake_M_Surface','Nose','SidePlough_R','SidePlough_L'):put(k,lo=7)
    put('City_Shoe',(18,0,1.6),lo=7)
    if phase>=8:
        from bw_kit_g import chain
        section('08   /   Bucket returns')
        for s in S:
            p=V((-2.5,9.2*s,4.2));put('Lift',p,lo=8)
            for i in range(12):
                q,b=chain((2.24+tau*.24)*i/12)
                put('Lift_Bucket',p+q,b=b,lo=8)
        section('08   /   Sample loads, removable')
        for s in S:
            k,z,l=('Ammo_50',.0102,.138) if s>0 else ('Ammo_40mm',.022,.095)
            for j in range(9):
                put(k,(13.825-j*.182,-7+s*.22,4.64+z),0,pi/2,lo=8)
                put(k,(14.5+s*.22,-6.335+j*.182,4.64+z),-pi/2,pi/2,lo=8)
            for i in range(4 if s>0 else 2):
                a=(i+.5)*pi/(8 if s>0 else 4)
                n=V((sin(a),-cos(a),0))
                p=V((14,-6.5,4.64+z))+n*(.5+s*.22)
                put(k,p+V((cos(a),sin(a),0))*l/2,a+pi,pi/2,lo=8)
    if phase>=9:
        section('09   /   Reserve and freight')
        put('Pad',(-21.2,0,4.2),lo=9)
        for s in S:
            p=V((4.5,s*5,4.2))
            a=0 if s<0 else pi
            put('Silo',p,a,lo=9)
            o=put('Silo_Fill',p+V((0,s*1.296,2.26)),a,lo=9)
            o.scale.z=171 if s<0 else 83
            x=4.5-2*s
            for k in ('BW_Belt100','BW_Belt100_Surface'):put(k,(x,s*5,4.2),a,lo=9)
    if phase>=10:
        section('10   /   Salvage crane')
        put('Crane_Stands',lo=10)
        for s in S:
            for j in range(16):put('Crane_Rail',(-13.5+j,7*s,8.4),lo=10)
        p=V((-8,0,8.77))
        put('Crane_Bridge',p,lo=10);put('Crane_Trolley',p,lo=10)
        put('Crane_Hook',p+Z*.25,lo=10)
