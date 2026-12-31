from belt_spec import *
from industry_audit import intersects
import sys,shutil,json
from PIL import Image
p=sys.argv[1];assert p in sets
root=art/'ExportCities'
manifest=json.loads((stage/(p+'.json')).read_text(encoding='utf8'))
for n,r in manifest.items():
    assert n.startswith(p+'_') and r['boxes'] and r['tris'][0]<=r['limit']
    assert len(r['tris'])==(3 if r['tris'][0]>5000 else 1) and r['tris']==sorted(set(r['tris']),reverse=True)
    if p=='CX':assert r['tris'][0]>=300
    for q in r['routes']:
        for b in r['boxes']:assert not intersects(b,q),(n,q,b)
    for b in r['boxes']:assert min(b['half'])>0 and abs(2*b['half'][2]-b['height'])<.005
if 'audit' in sys.argv:print(p,len(manifest),'clear');sys.exit()
for n in [*manifest,p+'_Trim']:
    files=list((stage/n).glob('*.png')) if n.endswith('_Trim') else [stage/n/('SM_'+n+(f'_LOD{j}' if j else '')+'.fbx') for j in range(len(manifest[n]['tris']))]
    if n.endswith('_Trim'):
        assert len(files)==5
        for f in files:
            with Image.open(f) as im:assert im.size==(4096,4096);im.verify()
    (root/n).mkdir(exist_ok=True)
    for file in files:shutil.copy2(file,root/n/file.name)
shutil.copy2(stage/(p+'.json'),root/(p+'.json'))
doc=art.parent/'Docs'/'CITIES-KIT.md'
old=doc.read_text(encoding='utf8')
caption='## '+p+' · '
notes=(Path(__file__).with_name('belt_notes.txt')).read_text(encoding='utf8').split('['+p+']')[1].split('[')[0].strip()
proof='../Art/Concepts/Cities/'+p
out=[caption+sets[p]+f' · {len(manifest)} modules','',notes,'',('' if p=='CX' else f'[Concept]({proof}_concept.png) · ')+f'[Overview]({proof}_built.png) · [Eye level]({proof}_eye.png) · [Manifest](../Art/ExportCities/{p}.json)','','|Mesh|Triangles|Minimum XYZ|Maximum XYZ|Placement|','|---|---:|---|---|---|']
def fmt(a):return ', '.join(f'{v:g}' for v in a)
data=manifest
if True:
    for n,r in data.items():out.append(f"|{n}|{' / '.join(map(str,r['tris']))}|{fmt(r['bounds'][0])}|{fmt(r['bounds'][1])}|{r['note']}|")
    if any(a['routes'] for a in data.values()):out.extend(['','### Tested clear volumes','','|Mesh|Lane|Centre XYZ|Full XYZ|','|---|---|---|---|'])
    for n,r in data.items():
        for q in r['routes']:out.append(f"|{n}|{q['name']}|{fmt(q['center'])}|{fmt(q['size'])}|")
    out.extend(['','### Collision boxes','','|Mesh|Group|Centre XYZ|Half XYZ|Height|Pitch / yaw °|','|---|---|---|---|---:|---|'])
    for n,r in data.items():
        for q in r['boxes']:out.append(f"|{n}|{q['label']}|{fmt(q['center'])}|{fmt(q['half'])}|{q['height']:g}|{q['pitch']:g} / {q['yaw']:g}|")
    out.append('')

body=chr(10).join(out)
if caption in old:
    a=old.index(caption);b=old.find(chr(10)+'## ',a+1)
    doc.write_text(old[:a]+body+('' if b==-1 else old[b:]),encoding='utf8')
else:
    with doc.open('a',encoding='utf8') as f:f.write(chr(10)+body)
print(p,len(data),'published')
