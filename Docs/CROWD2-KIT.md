# Crowd 2 / The last shift

[Interchange manifest](../Art/ExportCrowd2/crowd_rings.json) · [Roster](../Art/Concepts/Crowd2/Z2_Roster.png) · [Heads](../Art/Concepts/Crowd2/Z2_Faces.png) · [Forty walkers](../Art/Concepts/Crowd2/Z2_Forty.png)

The crowd has twelve unarmed adult variants and three independent static meshes per variant. All three carry the same 82 sampled times. Each scene link opens the Hero3 source armature, three skinned levels and three actions. The interchange FBXs contain static geometry only. The table gives triangle counts and actual post-seam VAT widths in LOD0 / LOD1 / LOD2 order. Speeds are centimetres per second at unit scale and rate 1.

| Scene | Role | District | Gait | Speed | Triangles | Width |
| --- | --- | --- | --- | ---: | --- | --- |
| [Z2_Rail](../Art/Blender/Scenes/Z2_Rail.blend) | Rail worker | Industry | shuffle | 95 | 12170 / 3968 / 882 | 8158 / 2826 / 630 |
| [Z2_Docker](../Art/Blender/Scenes/Z2_Docker.blend) | Docker | Industry | drag | 70 | 12284 / 3966 / 882 | 8112 / 2708 / 681 |
| [Z2_Postman](../Art/Blender/Scenes/Z2_Postman.blend) | Postman | Town | lean | 150 | 11812 / 3968 / 882 | 8173 / 2903 / 656 |
| [Z2_Baker](../Art/Blender/Scenes/Z2_Baker.blend) | Baker | Town | shuffle | 95 | 12048 / 3968 / 882 | 8139 / 2886 / 706 |
| [Z2_Gown](../Art/Blender/Scenes/Z2_Gown.blend) | Dressing gown | Town | drag | 70 | 12188 / 3968 / 882 | 8147 / 2846 / 675 |
| [Z2_Shop](../Art/Blender/Scenes/Z2_Shop.blend) | Shop assistant | Industry | lean | 150 | 11602 / 3966 / 882 | 8123 / 2925 / 702 |
| [Z2_Guard](../Art/Blender/Scenes/Z2_Guard.blend) | Shopping-centre guard | Industry | shuffle | 95 | 11730 / 3966 / 880 | 8118 / 2932 / 638 |
| [Z2_Ground](../Art/Blender/Scenes/Z2_Ground.blend) | Ground crew | Military | lean | 150 | 11760 / 3968 / 882 | 8152 / 2929 / 689 |
| [Z2_Clerk](../Art/Blender/Scenes/Z2_Clerk.blend) | Depot clerk | Military | drag | 70 | 12186 / 3968 / 882 | 8185 / 2857 / 665 |
| [Z2_Soldier](../Art/Blender/Scenes/Z2_Soldier.blend) | Unarmed soldier | Military | lean | 150 | 11538 / 3968 / 882 | 8018 / 2891 / 687 |
| [Z2_Hazmat](../Art/Blender/Scenes/Z2_Hazmat.blend) | Hazmat | Glow | shuffle | 95 | 11936 / 3968 / 882 | 8092 / 2890 / 709 |
| [Z2_Bloom](../Art/Blender/Scenes/Z2_Bloom.blend) | Brass bloom | Glow | drag | 70 | 11504 / 3962 / 882 | 8185 / 2946 / 695 |

## Surface revision

[Original and revised cast](../Art/Concepts/Crowd2/Z2_Before_After.png) · [Docker beside Hero3](../Art/Concepts/Crowd2/Z2_Docker_vs_Hero3.png) · [40 cm portrait](../Art/Concepts/Crowd2/Z2_Docker_40cm.png) · [2 m figure](../Art/Concepts/Crowd2/Z2_Docker_2m.png)

Reimport meshes, both EXRs and all four surface maps together. The identifiers, per-role 2K atlas sets, order and animation records match the first manifest. The new topology required new UV coordinates, VAT widths, bounds and QA measurements. The verifier compares each fixed field against the [original manifest](../Art/Blender/Crowd2/first.json). The new triangle limits are 14,000 / 4,000 / 900. The width limit still takes precedence.

Eleven visible faces have separate jaw, orbit, nose, cheek and mouth profiles. The twelfth wears the cracked shield. Three [original generated reference sheets](../Art/Blender/Crowd2/Reference/) supplied diffuse skin detail. They show invented adults. The projection is registered to eyes, nostrils, mouth and chin. The eye glints, cloudy corneas, stubble, mouth interiors and teeth use the surface maps. The jaw opening, eyelid relief and nose profile are formed in the continuous head surface. No separate eye or jaw rig is required.

[Carve](../Art/Blender/Crowd2/carve.py) evaluates dense parametric surfaces. [Surface transfer](../Art/Blender/Crowd2/surface.py) samples four 1024-square grids per character in millimetres, compares high and low tangent frames and computes local horizon occlusion and signed curvature. The dense grids are generated in memory. The Blender scenes store the three game meshes. Paired limbs share chart detail while their geometry varies by side. The face chart on the hazmat atlas is reassigned to smoked laminate. [AO and curvature proofs](../Art/Blender/Crowd2/Bake/) stay outside the import folder. Chart 0 is the torso, 1 the leg, 5 the head and 15 the sleeve. Occlusion and curvature are folded into BaseColor. The woven repeat uses 80 mm in the broad garment panels. The hat trims, hair, props, hands and boots use lower-resolution shared charts.

The [LOD1 VAT-only review](../Art/Concepts/Crowd2/Z2_VAT_Only.png) uses the final FBXs, decoded moving normals and no tangent normal texture. It follows the same two-row order as the roster. The other Cycles review renders use the fallback tangent normal over the decoded moving normals. The current VAT material reads the moving normal directly, so fine weave relief will be less visible in the game. The atlas still carries fold shading and wear. The measurements below cover positions and normals. Runtime lighting remains untested.

## Resource budget

The 36 mesh files, 72 EXRs and 48 atlas maps occupy about 342.1 MiB on disk. For both animated textures at uncompressed RGBA16F without mips, the combined cost across all twelve variants is 53.4 MiB for LOD1 and LOD2. Keeping LOD0 resident adds 122.1 MiB. These are texel counts only. They exclude platform alignment, mesh storage and the surface atlases.

## Import and phase

Use the [existing crowd material](CROWD-MATERIAL.md) with the replacement manifest. The original graph, four per-instance values and clip IDs stay unchanged. Take speed and distance from each mesh entry. The old global stride of 65.22034 cm/s does not apply to these walkers. Select LOD1 and LOD2 under the current two-level policy. LOD0 is available for the nearest forty when the runtime enables it. Switch mesh, Pos and Nrm together without changing start time, animation index or playback rate.

- FBXs follow `SM_Z2_<role>_LOD<n>.fbx`. Preserve file axes, +X forward, +Z up, the floor pivot and the frame-zero pose. Disable Nanite, automatic reduction and lightmap UV generation. Keep full precision UVs. UV0 addresses the shared role atlas and UV1 named VAT addresses column centres. UV1.y stays at 0.5.
- The four 2048-square images in `Z2_<role>_LOD0/` serve all three levels. Use sRGB only on BaseColor. Use linear Roughness and Metallic. The fallback tangent normal uses Blender's green-channel convention. Invert green once for DirectX. During VAT playback use the signed animated instance normal from Nrm.
- Both EXRs are signed uncompressed RGB half-float scanlines. Preserve dimensions, nearest filtering, clamp, linear sampling and no mips. Use the original HDR import settings. Pos is a signed centimetre displacement from Shamble row 0. Nrm is a unit vector. Both already negate Blender Y. Use the absolute local bounds from each record, plus a small margin. The largest vertex offset was 207.52 cm at unit scale.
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
| 01 | Rail worker | [Three views](../Art/Concepts/Crowd2/Z2_Rail_Views.png) | [Head](../Art/Concepts/Crowd2/Z2_Rail_Head.png) | [Atlas](../Art/ExportCrowd2/Z2_Rail_LOD0/) | [Checks](../Art/Blender/Crowd2/Z2_Rail.json) |
| 02 | Docker | [Three views](../Art/Concepts/Crowd2/Z2_Docker_Views.png) | [Head](../Art/Concepts/Crowd2/Z2_Docker_Head.png) | [Atlas](../Art/ExportCrowd2/Z2_Docker_LOD0/) | [Checks](../Art/Blender/Crowd2/Z2_Docker.json) |
| 03 | Postman | [Three views](../Art/Concepts/Crowd2/Z2_Postman_Views.png) | [Head](../Art/Concepts/Crowd2/Z2_Postman_Head.png) | [Atlas](../Art/ExportCrowd2/Z2_Postman_LOD0/) | [Checks](../Art/Blender/Crowd2/Z2_Postman.json) |
| 04 | Baker | [Three views](../Art/Concepts/Crowd2/Z2_Baker_Views.png) | [Head](../Art/Concepts/Crowd2/Z2_Baker_Head.png) | [Atlas](../Art/ExportCrowd2/Z2_Baker_LOD0/) | [Checks](../Art/Blender/Crowd2/Z2_Baker.json) |
| 05 | Dressing gown | [Three views](../Art/Concepts/Crowd2/Z2_Gown_Views.png) | [Head](../Art/Concepts/Crowd2/Z2_Gown_Head.png) | [Atlas](../Art/ExportCrowd2/Z2_Gown_LOD0/) | [Checks](../Art/Blender/Crowd2/Z2_Gown.json) |
| 06 | Shop assistant | [Three views](../Art/Concepts/Crowd2/Z2_Shop_Views.png) | [Head](../Art/Concepts/Crowd2/Z2_Shop_Head.png) | [Atlas](../Art/ExportCrowd2/Z2_Shop_LOD0/) | [Checks](../Art/Blender/Crowd2/Z2_Shop.json) |
| 07 | Shopping-centre guard | [Three views](../Art/Concepts/Crowd2/Z2_Guard_Views.png) | [Head](../Art/Concepts/Crowd2/Z2_Guard_Head.png) | [Atlas](../Art/ExportCrowd2/Z2_Guard_LOD0/) | [Checks](../Art/Blender/Crowd2/Z2_Guard.json) |
| 08 | Ground crew | [Three views](../Art/Concepts/Crowd2/Z2_Ground_Views.png) | [Head](../Art/Concepts/Crowd2/Z2_Ground_Head.png) | [Atlas](../Art/ExportCrowd2/Z2_Ground_LOD0/) | [Checks](../Art/Blender/Crowd2/Z2_Ground.json) |
| 09 | Depot clerk | [Three views](../Art/Concepts/Crowd2/Z2_Clerk_Views.png) | [Head](../Art/Concepts/Crowd2/Z2_Clerk_Head.png) | [Atlas](../Art/ExportCrowd2/Z2_Clerk_LOD0/) | [Checks](../Art/Blender/Crowd2/Z2_Clerk.json) |
| 10 | Unarmed soldier | [Three views](../Art/Concepts/Crowd2/Z2_Soldier_Views.png) | [Head](../Art/Concepts/Crowd2/Z2_Soldier_Head.png) | [Atlas](../Art/ExportCrowd2/Z2_Soldier_LOD0/) | [Checks](../Art/Blender/Crowd2/Z2_Soldier.json) |
| 11 | Hazmat | [Three views](../Art/Concepts/Crowd2/Z2_Hazmat_Views.png) | [Head](../Art/Concepts/Crowd2/Z2_Hazmat_Head.png) | [Atlas](../Art/ExportCrowd2/Z2_Hazmat_LOD0/) | [Checks](../Art/Blender/Crowd2/Z2_Hazmat.json) |
| 12 | Brass bloom | [Three views](../Art/Concepts/Crowd2/Z2_Bloom_Views.png) | [Head](../Art/Concepts/Crowd2/Z2_Bloom_Head.png) | [Atlas](../Art/ExportCrowd2/Z2_Bloom_LOD0/) | [Checks](../Art/Blender/Crowd2/Z2_Bloom.json) |

## Verification

The [independent readback](../Art/Blender/Crowd2/readback.json) reopened the twelve saved Blender scenes and sampled their actions again. The test reimported all 36 FBXs, checked the two UV channels at every corner and reconstructed all 82 rows with the 72 on-disk EXRs. It compared 11,502,468 vertex-frames. Maximum position error was 0.08759 cm. Maximum normal-vector difference was 0.0004212. The largest loop endpoint difference was 0.000000 cm. The widest texture was 8185 × 82.

The [UV0 check](../Art/Blender/Crowd2/charts.json) found no out-of-bounds coordinates or collapsed UV triangles after correction of the cap seams. The individual LOD0 portraits and turnarounds were rendered before the final UV correction on small end caps. The later distance sheets and independent readback use the final files.

Across 864 planted step intervals, including cycle wraps, the largest world-space displacement of a rigid support-boot sample was 0.000075 cm in the source and 0.02084 cm after half-float conversion. The test applies the specified forward travel at unit scale. No Unreal session was launched.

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
