"""Enamel transfers and additional salvaged materials for Upstairs."""
from wk14_maps import *
cv2.setNumThreads(2)
wm.palette.update(sprout='81984c 211 0',leaf='44654a 217 0',petal='e56740 205 0',
                  berry='8e2519 151 20',celadon='88ab98 151 12',carriage='245348 142 36')
r.boards.update({
    'up':('UP',gold,tar,'impact'),'upbay':('UPPER DECK',navy,ivory,'GILB____'),
    'post':('POST',red,ivory,'ROCKB'),'times':('LAST POST   4:15',ivory,navy,'GILB____'),
    'railco':('B. W. R.',pine,ivory,'ROCKB'),'tare':('RETURN EMPTY',navy,ivory,'GILB____'),
    'salvor':('SALVAGE',gold,tar,'impact'),'loadup':('1 TON',tar,gold,'impact'),
    'bell':('RING ONCE',red,ivory,'GILB____'),'caution':('MIND YOUR HEAD',ivory,red,'impact'),
    'keep':('PLEASE KEEP OFF THE GRASS',ivory,pine,'GILB____')})
if __name__=='__main__':
    name=sys.argv[1]
    r.boards['brname']=('BREAKWATER ROW' if name=='UP_Sign' else 'THE 4:15',navy,ivory,'ROCKB')
    r.boards['view']=('NO THROUGH ROAD' if name=='UP_Sign' else 'NOT IN SERVICE',ivory,red,'GILB____')
    bake(name,sys.argv[2:])
