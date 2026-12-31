"""Publish just one checked kit. Rebuild the guide from all published manifests."""
import sys,json,shutil
from industry_spec import *
city=int(sys.argv[1]);p=f'C{city}';root=art/'ExportCities';root.mkdir(exist_ok=True)
manifest=json.loads((stage/(p+'.json')).read_text(encoding='utf8'))
for n,r in manifest.items():
    assert n.startswith(p+'_') and r['boxes'] and r['tris'][0]<=r['limit']
    assert len(r['tris'])==(3 if r['tris'][0]>5000 else 1) and r['tris']==sorted(set(r['tris']),reverse=True)
for n in [*manifest,p+'_Trim']:
    if n.endswith('_Trim'):assert len(list((stage/n).glob('*.png')))==5
    files=list((stage/n).glob('*.png')) if n.endswith('_Trim') else [stage/n/('SM_'+n+(f'_LOD{j}' if j else '')+'.fbx') for j in range(len(manifest[n]['tris']))]
    (root/n).mkdir(exist_ok=True)
    for file in files:shutil.copy2(file,root/n/file.name)
shutil.copy2(stage/(p+'.json'),root/(p+'.json'))
intro="""# Industry · Demo 20

These are instanced static mesh kits for the 4–6 km belt. All measurements are local Unreal centimetres, X forward, Y right, Z up. Each origin is at grade on the module centreline. A projecting spout, switch branch, folded door or crane boom can make the visual bounds asymmetric. Use the snap pitch instead of the mesh extent. Place the origin at the intended walking surface. Excavate the marked lanes and interiors in the loose rounds field, or lift a whole connected run to the same local surface. Fixed ground structures have buried feet or a slab to −320. Loose freight, rolling stock, appliances and props sit on their contact plane. Do not subtract foundation depth when spawning.

## Import

Each folder in Art/ExportCities contains SM_Cn_Name.fbx. Import the two suffixed files as LOD1 and LOD2 on the same mesh when present. Counts run near to far. Do not combine meshes or auto-hull a through route. Use the matching Cn.json for placement, collision and clearance. Each entry has bounds as [minimum, maximum], tris, limit, note, boxes and routes. Centres already use Unreal handedness. Apply local pitch (positive raises +X) and yaw before the instance transform. Half sizes are local half extents. Height is the full local Z dimension before rotation. Route sizes are full dimensions. Box groups deliberately enclose small attached hardware and decorative trim together. No collision meshes are baked into FBX.

Assign M_Cn_Trim to slot zero across all LODs. One 4096² set per city lives in Cn_Trim. Use UV0, BaseColor sRGB, Roughness and Metallic linear red, Normal tangent space with green flipped at Unreal import, Emissive linear red as a mask multiplied by warm light. Lamps and the crate beacon share the mask. Glass is opaque and dirty. The trim UVs intentionally overlap. Use dynamic lighting or generate a separate lightmap channel. No texture duplication per instance is needed.

StoreClosed and StoreOpen are complete rooms. Swap in place and keep +X accessible. Spawn UpgradeCrate at room-local (−88,0,0) and enable the lens even if surrounding lights are off. The walking probe assumes an empty room. Keep incoming routes unobstructed by random dressing. The vehicle reference is 520 × 230 × 340 with gun. Allow turning room outside portals. Bounds and clearance probes are local and do not simulate steering, suspension or moving ammunition.

Build tools are in Art/Blender. Run industry_maps.py N, then industry_run.py N build, inspect the checks and run industry_publish.py N. The optional industry_run.py N show renders a staged arrangement of the exported meshes. Concept sheets are direction paintings. Weather, loose rounds, water, lighting, vehicles and terrain belong to the level.
"""
notes=['',"""**Rail placement.** The concept's small shed portal becomes a 406 × 392 cm tested lane. Centre StoreOpen or StoreClosed at (0,440,0) inside EngineShed, facing +X. Leave the opposite gallery free. The gantry hook stays above the roof gun. WaterTower is the 42 m skyline cue. Keep its lattice footprint reserved.

Track10 joins at ±500 X. Switch begins at (−1000,0,0) and leaves at (+1000,0,0) and (+1000,+450,0). Seat rolling stock 18 cm above track grade and align to X. Use the straight runs for static cars. The switch is scenic, with a fixed frog. BufferStop sits at grade. Space a parallel platform at Y ±472. Underpass10 and Portal share the same floor. A pair of portals fits at X ±(500 × segment count + 67.5) about a centred run. Keep at least 9 m of approach clear at either end.""",
"""**Flooded port.** Match the painted silhouette with the red 45 m QuaysideCrane inland of the apron, the striped Beacon on a separate headland and the freighter broadside to the road. The crane boom points +X. Centre FreighterStern, FreighterMid and FreighterBow at X −2400, 0 and +2400 with identical Y, Z and yaw. The 72 m hull has one 555 × 450 cm tested lane along Y through the hold. The bridge and the two end holds are sealed. Keep traffic outside the pointed ends clear of their stepped box proxies.

Quay10 is a retaining wall with a 500 cm top and exposed face at UE Y +250. Join at X ±500. Centre Corner 750 cm beyond the last wall centre, then turn the next wall 90° to face out and step 750 cm from the corner. Put water below the apron, about −170 for visible fenders. The Causeway connects (−1000,0,0) to (+1000,0,300), slope 8.53°. Overlap terrain under the inclined box. It is 660 wide between outside edges. Place a store in Warehouse at (0,440,0), facing +X. The office is a separate pedestrian space.""","""MALLGUIDE"""]
def fmt(a):return ', '.join(f'{v:g}' for v in a)
out=[intro]
for i in range(1,4):
    path=root/f'C{i}.json'
    if not path.exists():continue
    data=json.loads(path.read_text(encoding='utf8'))
    out.extend([f'## C{i} · {titles[i]} · {len(data)} modules','',notes[i],'',f'[Concept](../Art/Concepts/Cities/C{i}_concept.png) · [Mesh study](../Art/Concepts/Cities/C{i}_built.png) · [Manifest](../Art/ExportCities/C{i}.json)','','|Mesh|Triangles|Minimum XYZ|Maximum XYZ|Placement|','|---|---:|---|---|---|'])
    for n,r in data.items():out.append(f"|{n}|{' / '.join(map(str,r['tris']))}|{fmt(r['bounds'][0])}|{fmt(r['bounds'][1])}|{r['note']}|")
    out.extend(['','### Tested clear volumes','','|Mesh|Lane|Centre XYZ|Full XYZ|','|---|---|---|---|'])
    for n,r in data.items():
        for q in r['routes']:out.append(f"|{n}|{q['name']}|{fmt(q['center'])}|{fmt(q['size'])}|")
    out.extend(['','### Collision boxes','','|Mesh|Group|Centre XYZ|Half XYZ|Height|Pitch / yaw °|','|---|---|---|---|---:|---|'])
    for n,r in data.items():
        for q in r['boxes']:out.append(f"|{n}|{q['label']}|{fmt(q['center'])}|{fmt(q['half'])}|{q['height']:g}|{q['pitch']:g} / {q['yaw']:g}|")
    out.append('')
(art.parent/'Docs'/'CITIES-KIT.md').write_text(chr(10).join(out),encoding='utf8')
print(p,len(manifest),'published')
