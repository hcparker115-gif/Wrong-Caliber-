"""Run with system Python after delivery to verify channel semantics and staging integrity."""
from pathlib import Path
import json,cv2,numpy as np,sys
cv2.setNumThreads(1)
art=Path(__file__).resolve().parents[1]
folder=art/'Concepts/Truck'
armour='armour' in sys.argv
inventory=json.loads((folder/('armour.json' if armour else 'inventory.json')).read_text())['parts']
if armour:
    for row in inventory.values():row['maps']=row['size']
out={}
for n,row in inventory.items():
    path=art/'ExportMatch'/n
    assert len(list(path.iterdir()))==6 and (path/f'SM_{n}.fbx').is_file()
    for t in ('BaseColor','Metallic','Roughness','Normal','Paint'):
        file=path/f'T_{n}_{t}.png'
        a=cv2.imread(str(file),-1)
        assert a.shape[:2]==(row['maps'],)*2 and a.dtype==np.uint8
        if t=='Paint':
            assert a.shape[2]==3 and a.sum(2).max()<=255
            assert not np.any((a>0).sum(2)>1)
            assert not any(tag in file.read_bytes() for tag in [b'iCCP',b'sRGB'])
            out[n]=[int(v) for v in a.max((0,1))[::-1]]
            if n.endswith(('_Lens','_Glass')):assert not a.any()
        if t=='Normal':assert a.shape[2]==3 and a[:,:,0].min()>=127
assert all(out[n][0]==255 for n in (inventory if armour else ('TK_Cab_Deck','TK_Cab_Cage','TK_Cab_Plate','TK_Bed_Hopper')))
(folder/('armour_paint.json' if armour else 'paint.json')).write_text(json.dumps(out,indent=2))
print('Validated',len(out),'FBX folders and',5*len(out),'maps')

