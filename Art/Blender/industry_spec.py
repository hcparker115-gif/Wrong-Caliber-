"""Shared city trim addresses. Origin is the top left in pixels, including 10-pixel gutters."""
from pathlib import Path
art=Path(__file__).resolve().parents[1]
stage=Path(__import__('tempfile').gettempdir())/'wc-industry-20'
titles=['','Cinderhook Yard','Greywake Quay','Lastlight Galleria']
signs=[[],['CINDERHOOK','ENGINE WORKS','NO DELAYS   •   NO TRAINS','SIDING  06','SIGNAL  04','KEEP CLEAR','BONDED STORES','CH  283'],
['GREYWAKE','NARROW TIDE','FLOOD LEVEL   •   UPSTAIRS','QUAY  08','PILOT OFFICE','DRY GOODS','BONDED STORES','GW  651'],
['LASTLIGHT','DOOR PRIZE','STILL OPEN   •   IN PLACES','MOTH & MITTEN','FORK LIFT','FOOD COURT','BONDED STORES','PARKING   02']]
def layout():
    out={}
    def tile(k,x,y,w=1,h=1):out[k]=(x*512+10,y*512+10,w*512-20,h*512-20)
    for i,k in enumerate(['brick','slab','tin','tile']):tile(k,i*2,0,2,2)
    for i,k in enumerate('teal iron blued steel brass rubber yellow stripe red oxide cream shadow glass wood timber lamp deck slate con grate blue wall coral turquoise black tread stone plank shade rust clock panel'.split()):tile(k,i%8,2+i//8)
    for i in range(8):tile('sign'+str(i),(i%4)*2,6+i//4,2,1)
    return out
atlas=layout()

