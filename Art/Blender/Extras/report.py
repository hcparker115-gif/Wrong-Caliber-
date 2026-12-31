"""Audit deliverables against the per-character Blender readbacks and publish the kit index."""
from pathlib import Path
import json,struct
home=Path(__file__).resolve().parent
root=home.parents[2]
art=root/'Art'
out=art/'ExportExtras'
proof=art/'Concepts/Extras'
scenes=art/'Blender/Scenes'
def read(f):return json.loads(f.read_text(encoding='utf8'))
def has(f):
 assert f.is_file() and f.stat().st_size>64,f
 return f
def png(f):
 with has(f).open('rb') as fp:return struct.unpack('>II',fp.read(24)[16:24])
audit={}
rows=[];artrows=[]
assert len(read(out/'Skeleton.json'))==53
assert len(read(out/'Clips.json'))==22
clips=read(out/'IdleReadback.json')
for name,n in zip(('Waiting','Leaning','Talking'),(151,181,121)):
 has(out/'Anim'/('A_'+name+'.fbx'))
 assert clips[name]==dict(samples=n,bones=53,fps=30)
for k,n in zip('ABCDEFGH','Trader Loader Toll Gunner Pilot Keeper Diver Hermit'.split()):
 name='EX_'+k+'_'+n
 folder=out/name
 scene=has(scenes/(name+'.blend'))
 meta=read(folder/'Mesh.json');check=read(folder/'Checks.json');lod=read(folder/'Reopen.json')
 assert len(lod)==len(meta['lods'])==4 and len(meta['materials'])==2
 assert max(r['tris'] for r in lod)<=90000
 assert check['idle_frames']==453 and check['views']==1080 and not check['crossings'] and not check['internal_pixels']
 assert not any(check['loop_delta_mm'].values())
 assert len(check['poses'])==45 and all(len(p)==24 and sum(p)==0 for p in check['poses'].values())
 sizes=[]
 for j,r in enumerate(lod):
  f=has(folder/('SK_'+name+('_LOD'+str(j) if j else '')+'.fbx'))
  assert f.stat().st_mtime<=(folder/'Reopen.json').stat().st_mtime and scene.stat().st_mtime<=(folder/'Checks.json').stat().st_mtime
  assert r['ok'] and r['bones']==53 and r['tris']==meta['lods'][j]['tris'] and r['materials']==meta['materials'] and r['weights']<=4
  sizes.append(f.stat().st_size)
 for tag in ['Head','Hands','Fit','Figure','vs_Concept','Details']:
  assert min(png(proof/(name+'_'+tag+'.png')))>400
 materials=[]
 for mat,group,dim in zip(meta['materials'],['Overalls','Foundry'],[4096,2048]):
  dye=mat.removeprefix('EX_'+group).strip('_') or 'BaseColor';materials.append(dye)
  for ch in [dye,'Normal','Roughness','Metallic','Paint']:
   suffix=('Foil_' if dye=='Foil' and ch in ('Roughness','Metallic','Normal') else '')+ch
   assert png(out/'Maps'/group/('T_'+group+'_'+suffix+'.png'))==(dim,dim)
 dims=' / '.join(str(x) for x in meta['bind_dimensions_cm'])
 counts=' | '.join(f"{r['tris']:,}" for r in lod)
 key=f'[{name}](../Art/ExportExtras/{name}/SK_{name}.fbx)'
 rows.append(f'| {key} | {dims} | {counts} | {" / ".join(materials)} |')
 artrows.append(f'| {k} | [{n}](../Art/Blender/Scenes/{name}.blend) | [Figure](../Art/Concepts/Extras/{name}_vs_Concept.png) | [Head, glove and fit](../Art/Concepts/Extras/{name}_Details.png) | [Views and idles](../Art/ExportExtras/{name}/Checks.json) | [FBX](../Art/ExportExtras/{name}/Reopen.json) |')
 audit[name]=dict(mesh_bytes=sizes,triangles=[r['tris'] for r in lod],view_count=check['views'],idle_frames=check['idle_frames'],internal_pixels=0,crossing_frames=0,fbx_reopened=4)
for name in ['EX_Cast','EX_Idles','EX_Silhouettes','EX_40m']:png(proof/(name+'.png'))
(out/'Validation.json').write_text(json.dumps(audit,indent=2))
text="""# Wrong Caliber / Eight travellers

Each adult has one skinned mesh at each distance, with integrated equipment, a closed face covering and two material slots. The exports use the [53-bone Hero3 hierarchy](../Art/ExportExtras/Skeleton.json). The native scenes contain all 22 actions. The armature is selected and the scene opens on Waiting.

[Full cast](../Art/Concepts/Extras/EX_Cast.png) · [Three idle poses](../Art/Concepts/Extras/EX_Idles.png) · [Front and side silhouettes](../Art/Concepts/Extras/EX_Silhouettes.png) · [40 m camera strip](../Art/Concepts/Extras/EX_40m.png) · [Original drawing](../Art/Concepts/Characters/extras.png)

Read A through H from left to right. The idle rows show Waiting, Leaning and Talking. The silhouette rows use the same stance at the same orthographic scale. The 40 m view is a 3,840-pixel-wide horizontal strip with a 90-degree horizontal field of view.

## Meshes

The name links to the main FBX. Import the three sibling files ending in `_LOD1`, `_LOD2` and `_LOD3` as reductions of the same mesh. All dimensions include gear in the bind pose. Values are depth X, width Y and height Z in centimetres. The last column gives the body and equipment colour maps.

| Character | X / Y / Z | LOD0 | LOD1 | LOD2 | LOD3 | Overalls / Foundry |
| --- | --- | ---: | ---: | ---: | ---: | --- |
"""+'\n'.join(rows)+"""

## Materials

Use the [Overalls atlas](../Art/ExportExtras/Maps/Overalls/) at 4096 square in slot 0 and the [Foundry atlas](../Art/ExportExtras/Maps/Foundry/) at 2048 square in slot 1. One UV channel serves both slots. Use `T_<atlas>_<colour>.png` from the table as sRGB base colour. The default material names are `EX_Overalls` and `EX_Foundry`. Dye variants append an underscore and the colour name.

Use linear `Normal`, `Roughness` and `Metallic` from the same atlas. The hermit's Foundry slot uses `Foil_Normal`, `Foil_Roughness` and `Foil_Metallic`. The normals follow Blender's tangent convention. In a DirectX material invert green once. The optional Paint masks are black. Equipment colours are fixed. The smoky glass and amber tint are opaque. Texture links in the native scenes rely on the relative project folders.

## Idle loops

The [animation folder](../Art/ExportExtras/Anim/) adds three in-place clips at 30 fps. Associate these with the same skeleton as the [existing nineteen clips](../Art/ExportHero3/Anim/). Each file includes the repeated end pose. The [clip list](../Art/ExportExtras/Clips.json) gives intervals and travel speed in cm/s. The [FBX readback](../Art/ExportExtras/IdleReadback.json) records samples including the endpoint.

| Clip | Seconds | Samples | Staging |
| --- | ---: | ---: | --- |
| A_Waiting | 5 | 151 | Weight shift and a glance, hands free |
| A_Leaning | 6 | 181 | Right wrist near local X +26, Y -45.9, Z 106.6 cm. Start with a rail about 100 cm high and allow for gauntlet thickness. Supply the support in the level. |
| A_Talking | 4 | 121 | Alternating open gestures with the head following the beat |

## Review files

| ID | Blender scene | Drawing comparison | Close-ups | Skin checks | Reopen |
| --- | --- | --- | --- | --- | --- |
"""+'\n'.join(artrows)+"""

## Validation

All eight native scenes reopened with one skinned mesh, 22 actions and their image files present. All 32 mesh FBXs and all three animation FBXs reopened in fresh Blender scenes with the expected bone names and parents. Mesh readback matched the triangle counts, UV channel and material order. The maximum number of influences was four. Counts were zero for unweighted or unnormalised vertices, boundary edges, non-manifold edges and vertices, inconsistent winding, reversed closed shells and zero-area triangles. Each mesh combines multiple closed shells, including the fittings.

The LOD0 probe used backface culling at 608 × 704 across eight bearings and three elevations. The 45 poses were bind and two samples for each of 22 clips. Across 8,640 views, zero pixels exposed the internal probes in the head, throat, torso, waist, shoulders, elbows, wrists, knees or ankles. The test distinguishes the world behind a real opening, such as a sieve hole, from an exposed body probe. It samples these regions and poses only.

The separate triangle-intersection sweep evaluated all 453 samples of the new idles on each character. Across 3,624 character frames, the tagged hands, lower free hems and hanging equipment had zero crossings against the legs and boots. Loop closure measured 0 mm at the head, wrists as tracked by the hand bones, and pelvis. The test excludes sewn contacts, the inside of the waistband and arbitrary prop-to-prop contact. The nineteen shared action clips received the sampled daylight test only. No Unreal import or in-game validation was performed.

## Differences from the drawings

The trousers, boots and glove patterns recur across the crew. Most of the distinction comes from the headgear, outerwear and carried tools. The group idle sheet predates a UV adjustment on the diver's brass collar. The individual comparisons and full cast sheet use the final mapping.

- A wears a measuring balance on a bracket so both hands can gesture. Its pans do not swing independently.
- B carries the lunch pail on the harness. The rear springs and the wide yoke give the strongest profile.
- C parks the crank and ledger at the body. The vented coat follows the thighs. Check the lower panels when seated or climbing.
- D uses a reinforced sack vest. The stitched sacks are firmer and the reflector glass is darker than in the drawing.
- E has a fixed, wind-swept scarf and dispatch case. The scarf retains its silhouette indoors. The profile is more distinctive than the straight-on outline at 40 m.
- F uses sculpted locks instead of fine flyaway hair. One drawer on each wrist stays open. The shoulder straps are stiffer than in the drawing.
- G has rigid, perforated scoop mitts. Finger animation stays inside the scoops. Weapon grips and hand props would require a separate fitting pass.
- H has wider arm openings for gestures. The strainer and spoon fringe follow the garment. The foil, chains and long apron have no secondary simulation, so check clearance before using deep crouches or seated poses.

## Rebuilding

The [scripts](../Art/Blender/Extras/) read the existing Hero3 scenes, maps, motion solver and daylight rasterizer. The build needs Blender 5.3, Python with NumPy and OpenCV, Windows PowerShell with System.Drawing and the Hero3 probe executable built from [raster.cpp](../Art/Blender/Hero3/raster.cpp) at `%TEMP%/wc3/probe.exe`. Run these commands in the Extras script directory. The launcher waits for Blender to be idle and uses a silent five-thread background process at idle priority.

```powershell
python -B run.py maps maps_sacking maps_foil library Aall Call reopenAC Ball Dall Eall Fall Gall Hall reopenBDEFGH line
powershell.exe -NoProfile -ExecutionPolicy Bypass -File plates.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File index.ps1\npython -B report.py
```

The [validation index](../Art/ExportExtras/Validation.json) contains the actual mesh file sizes in bytes, triangle counts and test totals.
"""
(root/'Docs/EXTRAS-KIT.md').write_text(text,encoding='utf8')
print('Validated',len(audit),'characters,',sum(a['fbx_reopened'] for a in audit.values()),'mesh FBX and',len(clips),'clips')
