"""Ship paint library and full-width fired enamel transfers for WK14."""
from bt13_maps import *
cv2.setNumThreads(2)
wm.palette.update(fire='ff5013 62 0',milk='b4c9b6 82 15')
r.boards.update({
    'one':('01',navy,ivory,'impact'),'two':('02',navy,ivory,'impact'),
    'three':('03',navy,ivory,'impact'),'feedin':('IN',gold,tar,'impact'),
    'out':('OUT',gold,tar,'impact'),'load':('1 TON',tar,gold,'impact'),
    'line':('14',pine,ivory,'ROCKB')})
if __name__=='__main__':
    name=sys.argv[1]
    hall=name=='WK_Press'
    r.boards['brname']=('PRESSED FOR TIME' if hall else 'SOME ASSEMBLY',navy,ivory,'ROCKB')
    r.boards['view']=('COUNT FINGERS AFTER USE' if hall else 'SPARE PARTS ARE NORMAL',ivory,red,'GILB____')
    bake(name,sys.argv[2:])
