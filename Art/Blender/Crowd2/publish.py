"""Build only the requested manifest. Keep diagnostics outside the interchange directory."""
from spec import *
import struct,json,re
def read(f):return json.loads(f.read_text(encoding='utf8'))
def png(f):
 with f.open('rb') as fp:
  head=fp.read(24);assert head[:8]==b'\x89PNG\r\n\x1a\n'
  return struct.unpack('>II',head[16:])
def checktex(f,w):
 with f.open('rb') as fp:
  assert fp.read(8)==struct.pack('<II',20000630,2)
  def string():
   v=bytearray()
   while True:
    b=fp.read(1);assert b
    if b==b'\0':return v.decode()
    v+=b
  attrs={}
  while key:=string():
   typ=string();a=fp.read(struct.unpack('<I',fp.read(4))[0]);attrs[key]=a
  assert attrs['compression']==b'\0'
  assert struct.unpack('<4i',attrs['dataWindow'])==(0,0,w-1,81)
  table=struct.unpack('<82Q',fp.read(8*82))
  for j,offset in enumerate(table):
   assert fp.tell()==offset and struct.unpack('<ii',fp.read(8))==(j,6*w)
   fp.seek(6*w,1)
  assert fp.tell()==f.stat().st_size
record=read(here/'readback.json')
assert len(record)==36
ref=read(art/'Export/Crowd/crowd.json')
assert set(ref)==set(read(art/'Export/Crowd/crowd_sv16.json'))=={'meshes'}
old=ref['meshes'][0]
manifest={'meshes':[]};rows=[];proof=[];stats=[]
byname=['Rail worker','Docker','Postman','Baker','Dressing gown','Shop assistant','Shopping-centre guard','Ground crew','Depot clerk','Unarmed soldier','Hazmat','Brass bloom']
for i,k in enumerate(cast):
 key=name(k);data=read(here/(key+'.json'));m=data['meshes'];q=data['checks']
 assert (scenes/(key+'.blend')).is_file()
 assert len(q)==len(m)==3
 for tag in ['Normal','BaseColor','Metallic','Roughness']:assert png(texture(k,tag))==(2048,2048)
 for l,(row,qa) in enumerate(zip(m,q)):
  assert row['mesh']==fbx(k,l).name and (dest/row['mesh']).stat().st_size>512
  assert set(row)==set(old) and set(row['qa'])==set(old['qa'])
  assert row['qa']['triangles']<=[14000,4000,900][l] and row['rows_per_frame']==1 and row['height']==82 and row['width']<8192
  assert row['qa']['checked_vertex_frames']==82*row['width']
  assert record[row['mesh']]['triangles']==row['qa']['triangles']
  assert (here/'readback.json').stat().st_mtime>fbx(k,l).stat().st_mtime
  for tag,field in [('Pos','position'),('Nrm','normal')]:
   assert row[field]==tex(k,l,tag).name
   checktex(dest/row[field],row['width'])
  assert len(row['animations'])==3
  for a,b in zip(row['animations'],old['animations']):
   assert set(a)==set(b)
   for fld in ['name','first_frame','frame_count','fps','loop']:assert a[fld]==b[fld]
  a=row['animations'][0]
  assert a['distance_cm']==[round(speed[cast[k][1]]*j/15,5) for j in range(25)] and a['ground_speed_cm_s']==speed[cast[k][1]]
  assert qa['last_motion_cm']==0 and qa['support_intervals']==24 and qa['vat_max_drift_cm']<.08
  manifest['meshes'].append(row);stats.append(qa)
 for tag in ('Views','Head'):assert min(png(renders/(key+'_'+tag+'.png')))>=700
 def join3(seq):return ' / '.join(str(t) for t in seq)
 rows.append(f"| [{key}](../Art/Blender/Scenes/{key}.blend) | {byname[i]} | {cast[k][0]} | {cast[k][1]} | {qa['speed']} | {join3(a['qa']['triangles'] for a in m)} | {join3(a['width'] for a in m)} |")
 proof.append(f"| {i+1:02} | {byname[i]} | [Three views](../Art/Concepts/Crowd2/{key}_Views.png) | [Head](../Art/Concepts/Crowd2/{key}_Head.png) | [Atlas](../Art/ExportCrowd2/{key}_LOD0/) | [Checks](../Art/Blender/Crowd2/{key}.json) |")
assert len(list(dest.glob('*.fbx')))==36 and len(list(dest.glob('*.exr')))==72 and len(list(dest.glob('*/*.png')))==48
prior=read(here/'first.json')
assert list(prior)==list(manifest) and len(prior['meshes'])==len(manifest['meshes'])
for a,b in zip(prior['meshes'],manifest['meshes']):
 assert list(a)==list(b)
 for field in ('mesh','position','normal','height','rows_per_frame','animations'):assert a[field]==b[field],(a['mesh'],field)
chart_stats=read(here/'charts.json')
assert len(chart_stats)==36 and not any(a['degenerate_uv_faces'] for a in chart_stats.values())
assert len(list((here/'Bake').glob('*/*_AO.png')))==48
assert len(list((here/'Bake').glob('*/*_Curve.png')))==48
path=dest/'crowd_rings.json';path.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
assert read(path)==manifest
print('Validated',len(manifest['meshes']),'records')
def worst(k):return max(a[k] for a in record.values())
def drift(k):return max(a[k] for a in stats)
highest=max(a['width'] for a in manifest['meshes']);wpo=max(a['max_offset_cm'] for a in manifest['meshes'])
print(highest,wpo,worst('max_error_cm'),drift('vat_max_drift_cm'))
docs=f"""# Crowd 2 / The last shift

[Interchange manifest](../Art/ExportCrowd2/crowd_rings.json) · [Roster](../Art/Concepts/Crowd2/Z2_Roster.png) · [Heads](../Art/Concepts/Crowd2/Z2_Faces.png) · [Forty walkers](../Art/Concepts/Crowd2/Z2_Forty.png)

The crowd has twelve unarmed adult variants and three independent static meshes per variant. All three carry the same 82 sampled times. Each scene link opens the Hero3 source armature, three skinned levels and three actions. The interchange FBXs contain static geometry only. The table gives triangle counts and actual post-seam VAT widths in LOD0 / LOD1 / LOD2 order. Speeds are centimetres per second at unit scale and rate 1.

| Scene | Role | District | Gait | Speed | Triangles | Width |
| --- | --- | --- | --- | ---: | --- | --- |
"""+'\n'.join(rows)+f"""

## Surface revision

[Original and revised cast](../Art/Concepts/Crowd2/Z2_Before_After.png) · [Docker beside Hero3](../Art/Concepts/Crowd2/Z2_Docker_vs_Hero3.png) · [40 cm portrait](../Art/Concepts/Crowd2/Z2_Docker_40cm.png) · [2 m figure](../Art/Concepts/Crowd2/Z2_Docker_2m.png)

Reimport meshes, both EXRs and all four surface maps together. The identifiers, per-role 2K atlas sets, order and animation records match the first manifest. The new topology required new UV coordinates, VAT widths, bounds and QA measurements. The verifier compares each fixed field against the [original manifest](../Art/Blender/Crowd2/first.json). The new triangle limits are 14,000 / 4,000 / 900. The width limit still takes precedence.

Eleven visible faces have separate jaw, orbit, nose, cheek and mouth profiles. The twelfth wears the cracked shield. Three [original generated reference sheets](../Art/Blender/Crowd2/Reference/) supplied diffuse skin detail. They show invented adults. The projection is registered to eyes, nostrils, mouth and chin. The eye glints, cloudy corneas, stubble, mouth interiors and teeth use the surface maps. The jaw opening, eyelid relief and nose profile are formed in the continuous head surface. No separate eye or jaw rig is required.

[Carve](../Art/Blender/Crowd2/carve.py) evaluates dense parametric surfaces. [Surface transfer](../Art/Blender/Crowd2/surface.py) samples four 1024-square grids per character in millimetres, compares high and low tangent frames and computes local horizon occlusion and signed curvature. The dense grids are generated in memory. The Blender scenes store the three game meshes. Paired limbs share chart detail while their geometry varies by side. The face chart on the hazmat atlas is reassigned to smoked laminate. [AO and curvature proofs](../Art/Blender/Crowd2/Bake/) stay outside the import folder. Chart 0 is the torso, 1 the leg, 5 the head and 15 the sleeve. Occlusion and curvature are folded into BaseColor. The woven repeat uses 80 mm in the broad garment panels. The hat trims, hair, props, hands and boots use lower-resolution shared charts.

The [LOD1 VAT-only review](../Art/Concepts/Crowd2/Z2_VAT_Only.png) uses the final FBXs, decoded moving normals and no tangent normal texture. It follows the same two-row order as the roster. The other Cycles review renders use the fallback tangent normal over the decoded moving normals. The current VAT material reads the moving normal directly, so fine weave relief will be less visible in the game. The atlas still carries fold shading and wear. The measurements below cover positions and normals. Runtime lighting remains untested.

## Resource budget

The 36 mesh files, 72 EXRs and 48 atlas maps occupy about {sum(p.stat().st_size for p in dest.rglob('*') if p.suffix.lower() in {'.fbx','.exr','.png'})/1048576:.1f} MiB on disk. For both animated textures at uncompressed RGBA16F without mips, the combined cost across all twelve variants is {sum(x['width']*82*16 for x in manifest['meshes'] if '_LOD0.' not in x['mesh'])/1048576:.1f} MiB for LOD1 and LOD2. Keeping LOD0 resident adds {sum(x['width']*82*16 for x in manifest['meshes'] if '_LOD0.' in x['mesh'])/1048576:.1f} MiB. These are texel counts only. They exclude platform alignment, mesh storage and the surface atlases.

## Import and phase

Use the [existing crowd material](CROWD-MATERIAL.md) with the replacement manifest. The original graph, four per-instance values and clip IDs stay unchanged. Take speed and distance from each mesh entry. The old global stride of 65.22034 cm/s does not apply to these walkers. Select LOD1 and LOD2 under the current two-level policy. LOD0 is available for the nearest forty when the runtime enables it. Switch mesh, Pos and Nrm together without changing start time, animation index or playback rate.

- FBXs follow `SM_Z2_<role>_LOD<n>.fbx`. Preserve file axes, +X forward, +Z up, the floor pivot and the frame-zero pose. Disable Nanite, automatic reduction and lightmap UV generation. Keep full precision UVs. UV0 addresses the shared role atlas and UV1 named VAT addresses column centres. UV1.y stays at 0.5.
- The four 2048-square images in `Z2_<role>_LOD0/` serve all three levels. Use sRGB only on BaseColor. Use linear Roughness and Metallic. The fallback tangent normal uses Blender's green-channel convention. Invert green once for DirectX. During VAT playback use the signed animated instance normal from Nrm.
- Both EXRs are signed uncompressed RGB half-float scanlines. Preserve dimensions, nearest filtering, clamp, linear sampling and no mips. Use the original HDR import settings. Pos is a signed centimetre displacement from Shamble row 0. Nrm is a unit vector. Both already negate Blender Y. Use the absolute local bounds from each record, plus a small margin. The largest vertex offset was {wpo:.2f} cm at unit scale.
- At 15 fps, Shamble loops rows 0–23, ReachOverWall loops rows 24–53 and Fall clamps rows 54–81. The last three Fall rows are identical. Reach and Fall have no forward travel.

| Shamble | Speed | Travel per 24 rows | Timing |
| --- | ---: | ---: | --- |
| Shuffle | 95 | 152 cm | Two slow steps with both arms searching |
| Lean | 150 | 240 cm | Four quicker steps, one arm hanging low |
| Drag | 70 | 112 cm | Unequal strides with a trailing right foot |

Translate by speed × elapsed seconds × rate × forward scale, or interpolate the 25 cumulative distance samples including the wrap. The stance ankle retreats linearly in local space so forward motion cancels its travel. The lean uses two gait cycles in the same 1.6 seconds. The reach animation assumes a generic wall. Specific wall heights and gameplay contacts still need an engine check.

## Playback and review

The [front and side outlines](../Art/Concepts/Crowd2/Z2_Outlines.png) and [30 m perspective strip](../Art/Concepts/Crowd2/Z2_30m.png) use LOD1 at Shamble row 0. The strip has a 90-degree horizontal field of view at 3840 pixels. The group render uses 40 LOD1 instances with individual phases in four ranks, a 1.62 m camera and the leading rank centred 15 m away. The individual views show LOD0. Each image comes from imported FBX geometry displaced by the decoded EXRs.

The [first four](../Art/Concepts/Crowd2/Z2_Playback_1.png), [middle four](../Art/Concepts/Crowd2/Z2_Playback_2.png) and [last four](../Art/Concepts/Crowd2/Z2_Playback_3.png) follow the table order. Each row shows Shamble 6, Reach 36 and Fall 81 at LOD1, then the same three file rows at LOD2. Fallen figures are scaled down for the sheet.

| Order | Walker | Front, side, back | Close-up | Maps | Per-level data |
| --- | --- | --- | --- | --- | --- |
"""+'\n'.join(proof)+f"""

## Verification

The [independent readback](../Art/Blender/Crowd2/readback.json) reopened the twelve saved Blender scenes and sampled their actions again. The test reimported all 36 FBXs, checked the two UV channels at every corner and reconstructed all 82 rows with the 72 on-disk EXRs. It compared {sum(a['checked_vertex_frames'] for a in record.values()):,} vertex-frames. Maximum position error was {worst('max_error_cm'):.5f} cm. Maximum normal-vector difference was {worst('max_normal_vector_error'):.7f}. The largest loop endpoint difference was {max(max(a['loop_error_cm']) for a in record.values()):.6f} cm. The widest texture was {highest} × 82.

The [UV0 check](../Art/Blender/Crowd2/charts.json) found no out-of-bounds coordinates or collapsed UV triangles after correction of the cap seams. The individual LOD0 portraits and turnarounds were rendered before the final UV correction on small end caps. The later distance sheets and independent readback use the final files.

Across {sum(a['support_intervals'] for a in stats)} planted step intervals, including cycle wraps, the largest world-space displacement of a rigid support-boot sample was {drift('source_max_drift_cm'):.6f} cm in the source and {drift('vat_max_drift_cm'):.5f} cm after half-float conversion. The test applies the specified forward travel at unit scale. No Unreal session was launched.

## Limits

The shared adult skeleton is most visible in the length of the limbs. The docker's ears, strap edges and boot laces are less refined than the Hero3 close-ups. The side of the head has less skin detail than the frontal projection. At close range the smaller charts soften seams and hardware, and some headgear and cuffs show flat edges. The three gait families repeat at crowd scale. At distance, broad hats, carried equipment and hems do most of the work. The postman and depot clerk can look similar head-on at 30 m. Check the postman's peaked cap, opposite-side mail bag and faster lean against the clerk's visor, case and dragging step. Small straps, teeth and lettering simplify or disappear. At LOD2 the apron and narrow harness lose detail and the hazmat hose looks angular. Use LOD1 for readable uniform details. The coat and apron panels follow thigh weights. The shoulder rope, flag, tie, papers and air hoses have no separate physics. Their contacts can shift or overlap in the more extreme poses. The eccentric brass growths are opaque metal. The hazmat fractures are baked into an opaque visor.

## Rebuild

Run the following from [the Crowd2 script folder](../Art/Blender/Crowd2/). The launcher waits for existing Blender processes, then runs one silent, five-thread, low-priority background job at a time. Dependencies are Blender 5.3, Python with NumPy and OpenCV, and PowerShell with System.Drawing. The scripts reuse the Hero3 primitives, shared rig and original crowd interchange helpers in read-only mode.

```powershell
python -B run.py Docker
python -B batch.py Rail Postman Baker Gown Shop Guard Ground Clerk Soldier Hazmat Bloom
python -B run.py audit pair line vat_only
powershell.exe -NoProfile -ExecutionPolicy Bypass -File sheets.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File compare.ps1 full
python -B publish.py
```
"""
doc=art.parent/'Docs/CROWD2-KIT.md'
links=re.findall(r'\]\(([^)]+)\)',docs)
missing=[p for p in links if not (doc.parent/p).exists()]
assert not missing,missing
doc.write_text(docs,encoding='utf8')
print('Verified',len(links),'document links.')
