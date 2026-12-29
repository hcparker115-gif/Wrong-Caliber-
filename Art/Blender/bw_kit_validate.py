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
if 'manifest' in sys.argv:
    import csv,re,ast
    counts={};limits={};bb={}
    for log in sorted(root.glob('BW_*.log'),key=lambda f:f.stat().st_mtime):
        for line in log.read_text(errors='replace').splitlines():
            match=re.match(r'^(BW_\w+) (\d+) / (\d+) ',line)
            if match:limits[match[1]]=int(match[3])
            match=re.match(r'^REIMPORT (BW_\w+) (\d+) (\[.*\])',line)
            if match:counts[match[1]]=int(match[2]);bb[match[1]]=ast.literal_eval(match[3])
    assert len(counts)==55
    report=art/'Concepts'/'Breakwater20'/'BW-kit-inventory.csv'
    rows=[]
    for k in sorted(counts):
        b='B' if re.match('BW_(Belt|Chute|Edge|Picker|Feed)',k) else 'C' if re.match('BW_(Crate|Dock|Board|PartBox)',k) else 'D' if re.match('BW_(Plough|Ramp_4|Stair_4|Stair_Gate|Reverse|Tub|Down)',k) else 'A'
        width=Image.open(art/'Export'/k/f'T_{k}_BaseColor.png').width
        lo,hi=bb[k]
        bounds=[round(100*v,3)+0. for v in (lo[0],-hi[1],lo[2],hi[0],-lo[1],hi[2])]
        rows.append([b,k,counts[k],limits[k],width,*bounds,f'Art/Export/{k}/SM_{k}.fbx'])
    with report.open('w',encoding='utf-8',newline='') as dest:
        writer=csv.writer(dest);writer.writerow('Batch Mesh Triangles Budget Map_px MinX_cm MinY_cm MinZ_cm MaxX_cm MaxY_cm MaxZ_cm FBX'.split())
        writer.writerows(sorted(rows))
    for b in 'ABCD':
        sub=[r for r in rows if r[0]==b]
        print(b,len(sub),sum(r[2] for r in sub))
if 'portfolio' in sys.argv:
    for mode in ('','_close'):
        dirs=sorted((art/'Export').glob('BW_*'));sheet=Image.new('RGB',(5*264,11*215),(24,24,24));d=ImageDraw.Draw(sheet)
        for i,folder in enumerate(dirs):
            name=folder.name
            x=i%5*264;y=i//5*215
            img=Image.open(root/(name+mode+'.jpg'));sheet.paste(img.resize((262,196),Image.Resampling.LANCZOS),(x,y))
            d.text((x+6,y+198),name,fill='white')
        sheet.save(root/('BW_Inventory'+mode+'.jpg'),quality=94)
