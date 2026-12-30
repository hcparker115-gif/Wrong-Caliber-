"""J. Boarding ladder in three nested lengths. Origin on the rim at deck height, +X outboard.
Top is bolted on. Mid and Low hang inside it when stowed and drop 1.37 and 2.75 m when wanted."""
from bw_kit_a import *
def length(x,half,r,lo,hi,k,rk):
    for s in S:
        box((.052,.034,hi-lo),(x,s*half,(hi+lo)/2),k,.007)
        for z in (lo+.05,hi-.05):pin((x,s*(half+.02),z),'Y',.017)
    n=round((hi-lo-.12)/.29)
    for i in range(n+1):
        z=lo+.06+i*(hi-lo-.12)/n;C(r,half*2-.02,(x,0,z),rk,'Y',12)
        for s in S:C(r*1.6,.018,(x,s*(half-.026),z),'iron','Y',12)
def top():
    length(.262,.302,.017,-1.53,-.02,'yellow','steel')
    for s in S:                                   # grab rails stand up past the deck
        box((.052,.034,1.09),(.262,s*.302,.51),'yellow',.007);C(.036,.09,(.262,s*.302,1.06),'orange','Z',14)
        for z in (-.21,-1.34):
            box((.26,.05,.082),(.125,s*.302,z),'iron',.008);box((.034,.17,.19),(.012,s*.302,z),'teal',.01)
            for t in S:pin((.034,s*.302+t*.052,z),'X',.015)
    box((.21,.29,.24),(.12,.5,-.33),'teal',.018);C(.085,.33,(.13,.5,-.33),'orange','Y',18)      # the winch that lifts it
    for y in (.36,.64):C(.098,.022,(.13,y,-.33),'steel','Y',18)
    rod((.13,.36,-.36),(.262,.3,-.62),.011,'black');C(.041,.07,(.12,.5,-.176),'red','Z',14)
    box((.012,.2,.11),(.228,.5,-.33),'black',.003)
def mid():
    length(.324,.25,.0155,-1.53,-.02,'patina','steel')
    for s in S:
        for z in (-.09,-1.46):box((.1,.03,.09),(.294,s*.277,z),'iron',.006)
def low():
    length(.386,.2,.0155,-1.51,-.02,'orange','steel')
    for s in S:
        for z in (-.09,):box((.1,.03,.09),(.356,s*.226,z),'iron',.006)
        box((.12,.075,.07),(.386,s*.2,-1.5),'black',.014)
        for i in range(3):box((.056,.038,.05),(.386,s*.2,-1.39+i*.1),'cream',.004)
table=dict(Ladder_Top=(top,9000,1024),Ladder_Mid=(mid,6000,1024),Ladder_Low=(low,6000,1024))
