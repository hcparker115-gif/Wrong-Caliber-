"""System Python, read back PNGs and generate a review contact sheet, no changes to source art."""
from pathlib import Path
import sys,struct
from PIL import Image,ImageDraw
art=Path(__file__).resolve().parent.parent
batch=sys.argv[1];root=art/'Renders'
if 'sheet' in sys.argv:
    sheet=Image.new('RGB',(1296,5*251),(24,24,24))
    for i in range(5):
        for j,view in enumerate(('bow','stern','walk')):
            img=Image.open(root/f'BW_{batch}-{i+1:02}-{view}.jpg')
            sheet.paste(img.resize((432,243),Image.Resampling.LANCZOS),(432*j,251*i))
    sheet.save(root/f'BW_{batch}-sheet.jpg',quality=95)
for folder in sorted((art/'Export').glob('BW_*')):
    name=folder.name;assert (folder/('SM_'+name+'.fbx')).stat().st_size>1000
    sizes=set()
    for k in ['BaseColor','Normal','Roughness','Metallic']:
        with Image.open(folder/f'T_{name}_{k}.png') as im:
            assert im.width==im.height and im.width in (1024,2048,4096)
            sizes.add(im.width);im.verify()
    assert len(sizes)==1
    print(name,sizes.pop())
