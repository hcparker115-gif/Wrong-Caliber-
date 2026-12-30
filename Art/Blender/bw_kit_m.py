"""Delivery hardware and building landing frame. Pivot at underside centre."""
from bw_kit import *
from bw_kit_e import plate

def outrigger():
    for j in range(12):
        x=-11+2*j
        for i in (-2,0,2):
            plate(x,i,.974,2,2,'slate' if (j+i)%7 else 'steel',.286,0)
        box((.228,5.99,.532),(x,0,.451),'slate')
        box((.323,6,.083),(x,0,.166),'patina')
        for s in S:
            box((1.99,.12,.408),(x,2.928*s,.457),'teal')
            box((.11,.026,.536),(x+.85,s*2.978,.471),'iron')
            if j%3==1:
                box((1.39,.026,.235),(x,2.981*s,.455),'black')
                strip(x,s*2.997,.455,1.34,.211,6)
        plate(x,1.82,.978,1.89,.065,'yellow',.008,0)
        plate(x,2.42,.978,1.89,.065,'cream',.008,0)
    for y in (-2.8,-.96,1.64,2.81):
        box((23.96,.158,.684),(0,y,.388),'iron')
        box((23.98,.284,.086),(0,y,.043),'teal')
    for s in S:
        box((.13,5.951,.637),(s*11.934,0,.403),'blue')
        for t in S:
            x=s*8.88;y=t*2.23
            plate(x,y,1.048,.74,.437,'oxide',.09,0)
            T(.224,.115,.125,(x,y,1.236),'yellow','Y',14)
            for u in S:box((.082,.32,.146),(x+.223*u,y,1.083),'iron')
def plot():
    # Flat bed supports a rubble slab at 4 cm. Locks sit outside its footprint.
    for s in S:
        for x,y,l,wid in [(0,s*2.01,4.2,.18),(s*2.01,0,.18,3.84)]:
            plate(x,y,.04,l,wid,'teal',.04,.004)
        for i in range(7):
            plate((i-3)*.514,2.022*s,.043,.413,.041,'cream',.007,0)
        for i in (-1.21,0,1.21):plate(i,s*.96,.04,.179,1.92,'iron',.04,.003)
        for t in S:
            x,y=s*1.937,t*1.937
            plate(x,y,.044,.322,.322,'yellow',.044,.004)
            C(.103,.007,(x,y,.047),'black','Z',12)
            box((.164,.076,.01),(x,y,.055),'steel',.003,s*t*.46)
            for u in S:pin((x+u*.117,y+t*.107,.047),'Z',.012,'iron')
            box((.192,.024,.012),(x+.013*s,y-.116*t,.05),'orange')
    plate(0,0,.042,1.91,1.143,'rolled',.042,.005)
    for s in S:
        for t in S:
            C(.031,.005,(.887*s,.388*t,.042),'iron','Z',6)
            box((.042,.102,.004),(1.207*t,1.81*s,.042),'yellow')
    txt('P  /  11',.622,(0,0,.044),(0,0,0))
    for s in S:
        plate(0,.462*s,.044,1.7,.041,'yellow',.007,0)
        for i in range(3):
            box((.076,.313,.005),(s*1.594,(i-1)*.48,.043),'yellow',0,s*.43)
            plate(s*1.594,(i-1)*.48,.04,.279,.412,'slate',.04,0)
table=dict(Outrigger=(outrigger,3000,2048),Plot=(plot,3000,2048))
