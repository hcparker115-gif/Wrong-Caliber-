"""Cistern in the production socket frames. Retain the original latch, slide and port centres."""
import sv16_models as sv
from dress import B,C,P,L,R,S,O
def make(k):
    sv.d.bits=[]
    sv.generate(k)
    for o,tag in sv.d.bits:
        for b in o.modifiers:
            if b.type=='BEVEL':b.width=min(b.width,.085 if k!='Mount_Steady' else .14)
        if k=='Cool_Loop' and tag=='cream':o['dial']=True
        # Painted bracket/cheeks only. Keep all bores, glass, journals and contacts bare.
        if ((k=='Frame' and o.name.startswith('poly')) or
            (k=='Trip_Lever' and tag=='blued' and o.name.startswith('box')) or
            (k=='Sight_Scope' and tag=='blued' and o.name.startswith('box')) or
            (k=='End_Brake' and tag=='iron' and o.name.startswith('box'))):
            o['enamel']=True
        if k=='Feed_Box' and tag=='yellow' and not o.get('slide'):o['strap']=True
    if k=='762_B1_Action':
        for s in S:
            B('blued',(-.3,5.96*s,9.68),(22.7,.27,.48),0)
            B('iron',(9.25,5.95*s,6.65),(7.36,.23,4.15),0)
            for x in (-10,3.9,12.7):C('silver',(x,6.13*s,9.66),.38,.27,'Y',6)
        for x in (-19.4,-9.1):C('blued',(x,0,12.45),4.61,.58,'X',14)
        B('serial',(-4.16,6.02,6.45),(9.5,.25,3.74),0)
        for x in (-19,-9):C('brass',(x,-2,15.96),1.04,.84,'Z',8)
    if k=='762_B1_Barrel':
        for x in (4.23,19.39,20.65):
            C('blued',(x,0,0),5.74,.28,'X',16)
        for x in (3,22):
            for s in S:C('silver',(x,s*6.05,0),.42,.4,'Y',6)
        B('serial',(13,5.51,0),(9.3,.28,2.44),0)
        i=sv.batch()
        C('silver',(31.55,0,0),4.03,.34,'X',14)
        sv.mark(i)
    if k=='Mount_Steady':
        for s in S:
            P('blued',[(-3.2,8),(-2.8,24),(-2.1,24),(-1.75,8)],.78,(0,s*12.5,0),'XZ',.06)
            for z in (11,23):
                C('iron',(0,s*12.97,z),1.16,.25,'Y',10)
                C('silver',(0,s*13.19,z),.73,.34,'Y',6)
            B('serial',(0,s*13.05,19.4),(3.74,.16,1.7),0)
            for x in (4.7,11.6):
                C('brass',(x,s*8,10.41),.56,.34,'Z',6)
        for i in range(4):
            a=sv.tau*i/4
            C('silver',(18.7*sv.cos(a),18.7*sv.sin(a),2.47),.69,.45,'Z',6)
        C('silver',(0,0,6.14),15.59,.29,'Z',20)
    if k=='Frame':
        for s in S:
            B('iron',(0,8.43*s,-4.37),(9.3,.14,.71),0)
            for x in (-3.62,3.62):C('silver',(x,8.41*s,-4.37),.42,.17,'Y',6)
            B('blued',(s*8,0,-8.88),(1.43,14,.24),0)
    if k=='Sight_Scope':
        for x in (-2.4,9.1):
            C('iron',(x,0,6.68),3.3 if x<0 else 3.48,.38,'X',16)
        C('lens16',(-10.98,0,6.68),2.58,.04,'X',16)
        C('blued',(0,0,10.39),1.78,.41,'Z',12)
        for s in S:C('silver',(0,2.33*s,2.02),.52,.35,'Y',6)
    if k=='Feed_Box':
        for t in S:
            B('iron',(7.68*t,-7.64,.51),(.25,7.11,9.69),0)
            for z in (-3.35,4.4):
                B('works16',(7.84*t,-7.64,z),(.25,6.84,.65),0)
            for j in S:C('silver',(7.87*t,-7.64+2.58*j,.45),.42,.41,'X',6)
            B('blued',(0,-7.59,7.6+t*.83),(15.93,10.38,.21),0)
        B('serial',(0,-2.81,4.21),(8.14,.34,2.4),0)
    if k=='Cool_Loop':
        for z in (-5.86,5.74):C('blued',(0,7,z),5.44,.41,'Z',14)
        for x in (-6,6):
            for z in (-2.6,4.91):C('brass',(x*.965,12,z),1.01,.68,'Z',8)
        C('brass',(0,13.2,1),.57,.25,'Y',8)
    if k=='Trip_Lever':
        for s in S:
            C('iron',(-5,s*3.1,0),1.94,.36,'Y',8)
            C('silver',(-5,s*3.5,0),.9,.72,'Y',6)
    if k=='End_Brake':
        for s in S:
            for x in (1.92,4.44,6.9):
                B('blued',(x,s*3.13,0),(.64,.14,3.62),0)
            B('iron',(4.3,0,2.61*s),(5.94,1.29,.08),0)
    for o,t in sv.d.bits:
        o['swatch']='works16' if o.get('enamel') else 'safety' if t=='yellow' and not o.get('strap') else 'dial' if o.get('dial') else 'iron' if o.get('strap') else 'capacity' if t=='name16' and k=='Feed_Box' else t
    return [o for o,t in sv.d.bits]
