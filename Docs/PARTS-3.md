# Spent cases and crowd refresh

## Spent cases

Each case folder under `Art/Export` contains one mesh in two byte-identical filenames, `<Name>.fbx` and `SM_<Name>.fbx`. Import **one** of them. The `SM_` spelling matches the existing live ammo. Bind the four 512 x 512 PNGs in the same directory, `T_<Name>_{BaseColor,Normal,Roughness,Metallic}.png`. The last two are separate linear inputs to the existing packing step. Use sRGB only on BaseColor. Use the same normal convention as the live rounds.

| Folder and mesh | Reference | Length (mm) | Triangles |
|---|---|---:|---:|
| Case_9mm | Ammo_9mm | 19.15 | 352 |
| Case_556 | Ammo_556 | 44.70 | 392 |
| Case_762 | Ammo_762 | 51.20 | 392 |
| Case_12ga | Ammo_12ga | 70.00 | 384 |
| Case_50 | Ammo_50 | 99.00 | 392 |
| Case_40mm | Ammo_40mm | 46.00 | 352 |

Blender units are metres. Use the live round's transform, with the pivot at the centre of the base and +Z pointing out of the case. Each static mesh has one opaque material and UV0. The primer depression, exterior, lip, bore and web form one continuous shell. The fired 12 gauge reaches 70 mm at the unfolded tips, beyond the closed live crimp. Each panel of `Art/Renders/parts3_cases.jpg` uses a common scale for its live and empty pair, with enlarged end views at right. Panels are independently framed. The FBX check measures length, triangle count, winding, manifold edges, material count and UV count after reimport.

## Workers

* `Art/Blender/zombie.py` generates workers A through D. The 55-bone hierarchy, bind pose, variant names and clip keys are retained. The opaque locks have a local coordinate field for strand color and relief. Irregular fringe, damaged lips and missing teeth are geometry. Skin bruising, veins, cuts, collar stains and knee-high mud are baked. Clothing color is limited to 0.44 linear per channel before cavity.
* In `Art/Export/Zombie`, each worker has `Zombie_<V>_Source.blend`, `Zombie_<V>.blend`, `Zombie_<V>_QA.json` and `SK_Zombie_<V>_LOD{0,1,2}.fbx`. The reimport report is `Zombie_roundtrip.json`. The three existing `A_Zombie_*.fbx` files are unchanged.
* Reimport each worker's three meshes and its shared 2048 x 2048 maps together. UV0 changed. The five maps in `Zombie_<V>_LOD0/` are `T_Zombie_<V>_LOD0_{BaseColor,Normal,Roughness,Metallic,Cavity}.png`. BaseColor includes cavity at 62%. Use the tangent normal for the skeletal material, flipping green for a -Y sampler.
* In `Art/Export/Crowd`, replace `crowd.json`, all eight `SM_Crowd_<V>_LOD{1,2}.fbx` files and the sixteen paired `T_Crowd_<V>_LOD{1,2}_{Pos,Nrm}.exr` files as a set. Follow [the crowd material guide](CROWD-MATERIAL.md). Keep full precision UV1 and the dimensions in the new manifest, nearest filtering, no mipmaps, linear signed half floats and the new per-mesh bounds. The VAT shader uses animated normals directly. The same 82 rows cover Shamble, ReachOverWall and Fall at 15 fps.

## Measured triangles

Counts below come from FBX reimport. LOD1 and LOD2 also match the corresponding static crowd meshes. Parentheses give the change from the previous reimport. Duplicate faces removed on import account for small differences from the authoring counts in the QA files.

| Worker | LOD0 | LOD1 | LOD2 | VAT widths LOD1 / LOD2 |
|---|---:|---:|---:|---:|
| A / hard hat | 49,200 (+9.82%) | 7,080 (+18.45%) | 1,329 (+13.78%) | 4,196 / 958 |
| B / plaid | 45,494 (+3.05%) | 7,085 (+18.30%) | 1,305 (+11.83%) | 4,183 / 979 |
| C / yellow vest | 48,332 (+8.12%) | 7,081 (+18.25%) | 1,316 (+12.57%) | 4,232 / 991 |
| D / visitor | 52,696 (+17.64%) | 7,059 (+17.93%) | 1,291 (+11.49%) | 4,337 / 1,060 |

The skeletal reimport checked 15 FBXs, including clip endpoints, the held fall and a skin driven by the separate Fall FBX. All meshes retained at most four weights per vertex. The crowd round trip checked both UV channels and 1,716,752 vertex-frame samples. Worst position error was 0.08817 cm and worst normal vector error was 0.000415 or less. Shamble travel remains 65.22034 cm/s at rate 1.

## Reproduction

Run Blender 5.3.1 from the project root, one command at a time. The refresh command loads each saved worker's actions. The original build mode remains available for generating a set without previous rigs.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$flags = @('-b','--factory-startup','-noaudio','-t','6','--python-exit-code','1')
& $blender @flags -P Art/Blender/cases.py
& $blender @flags -P Art/Blender/zombie.py -- refresh
& $blender @flags -P Art/Blender/zombie.py -- verify
& $blender @flags -P Art/Blender/crowd.py
& $blender @flags -P Art/Blender/crowd.py -- test
& $blender @flags -P Art/Blender/parts3.py
```

## Review

`Art/Blender/parts3.py` renders `Art/Renders/parts3_<V>_LOD{0,1}.jpg` and `parts3_workwear.jpg`. The portraits use identical framing per pair. LOD1 omits the tangent normal sampler to approximate the crowd material. The full-body view shows the clothing. Fabric samples taken inside the baked UV triangles peaked at 0.440 linear in A and C, 0.376 in B and 0.305 in D. This check excludes the visitor badge and other non-fabric details. `crowd_check.jpg` uses reimported FBXs and decoded EXRs.

`Art/Blender/cases.py` builds, bakes and reimports the cases. The initial hull showed the inner wall through the folds. An inner support ring now follows the crimp. Portrait revisions softened a continuous vein pattern, seated the thinning hair, split the long locks and concentrated LOD1 detail around the sockets and mouth. At portrait distance LOD1 still shows some faceting around the hair tips, cheek marks and neck. All checks are offline. No Unreal import, material change or ejection logic change is included.
