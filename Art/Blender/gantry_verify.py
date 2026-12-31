"""Audit staged decks or recheck the published folders. Never replaces an existing export."""
from pathlib import Path
import cv2,sys,json,shutil,tempfile,numpy as np
cv2.setNumThreads(1)
art=Path(__file__).resolve().parents[1]
dst=art/'ExportMatch'
out=art/'Concepts/Drone'
stage=Path(tempfile.gettempdir())/'wc-gantry-enamel-v2'
published='final' in sys.argv
items=json.loads((out if published else stage).joinpath('gantry.json').read_text())['parts']
assert len(items)==29
if 'publish' in sys.argv:
    assert not published and all(not (dst/n).exists() for n in items)
size=0
for n,row in sorted(items.items()):
    path=(dst if published else stage)/n
    assert len(list(path.iterdir()))==6 and (path/f'SM_{n}.fbx').is_file(),n
    assert len(row['material'])==(2 if n in ('DR_Controller','DR_Crate') else 1)
    size+=sum(x.stat().st_size for x in path.iterdir())
    for t in ('BaseColor','Metallic','Roughness','Normal','Paint'):
        file=path/f'T_{n}_{t}.png'
        a=cv2.imread(str(file),-1)
        assert a.shape[:2]==(row['maps'],)*2 and a.dtype==np.uint8
        if t=='Paint':
            assert a.shape[2]==3 and a.sum(2).max()<=255
            assert not np.any((a>0).sum(2)>1)
            assert not any(tag in file.read_bytes() for tag in [b'iCCP',b'sRGB'])
            row['paintRGB']=[int(v) for v in a.max((0,1))[::-1]]
            if n in ('DR_Lamp','DR_Display'):assert not a.any()
            if n in ('DR_Frame','DR_Duct','DR_Crate','DR_Controller'):assert row['paintRGB'][0]==255
        if t=='Normal':assert a.shape[2]==3 and a[:,:,0].min()>=127
print('Verified',len(items),'FBX folders,',len(items)*5,'maps,',size,'bytes')
if not published:
    data=json.loads((stage/'gantry.json').read_text());data.update(parts=items,bytes=size)
    (stage/'gantry.json').write_text(json.dumps(data,indent=2))
if 'publish' in sys.argv:
    for n in items:shutil.copytree(stage/n,dst/n)
    data=json.loads((stage/'gantry.json').read_text());data.update(parts=items,bytes=size)
    (out/'gantry.json').write_text(json.dumps(data,indent=2))

