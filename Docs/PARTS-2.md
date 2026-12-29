# Yard parts and first-person meshes

All distances are in metres. Bounds use Blender local XYZ, with +X forward and +Z up. Convert positions to Unreal centimetres with (100x, −100y, 100z). Negating Y exchanges the Y bounds. Each FBX has one static mesh, one material slot and UV0. Use the same import convention as the matching yard assets.

## Hands

Use identity attachment transforms. These are rigid poses, including the jacket ends. Keep the cut ends below or outside the camera frame. There is no wrist animation or IK. Hide the first-person meshes for external views.

* **Hand_Bucket** shares the Bucket_Handle hinge, on the Y axis at (0, 0, 0.222) on Bucket. The shipped handle mesh already leans −24° about Blender Y. Its grip centre is (−0.069145, 0, 0.155303) in hinge space. The hand follows that actual export. To make the bail vertical, rotate the hand and bail together +24° about Blender Y. Do not apply a correction to the hand alone.
* **Hand_Turret_L** and **Hand_Turret_R** share the ground datum of HeavyGun_Body. Grip centres are (−0.452, ±0.112, 1.209), positive Y on the left. Attach to the moving body, with no independent travel.
* **Hand_Turret762_R** shares the MG762_Gun datum. The palm follows the inclined grip near (−0.139, 0, 0.555). The index curls through the guard in front of the trigger. It has no independent pull.

## Reclaim crane

The seven meshes make one assembly with two instances of the same cable. Coordinates below are relative to the parent in the second column. The full render uses trolley travel X = 6.70 and cable drop D = 2.80. The base, tracks and wheel sets stay fixed together.

| Part | Parent | Origin in parent (m) | Suggested motion |
| --- | --- | --- | --- |
| Crane_Base | Yard | Ground halfway between rails | Fixed |
| Crane_Jib | Base | (0, 0, 4.20) | Full Z slew if the surrounding yard is clear |
| Crane_Trolley | Jib | (X, 0, 3.30) | X from 2.65 to 8.30 |
| Crane_Cable × 2 | Trolley | (0, ±0.18, −0.50) | Top anchored. Multiply only local Z scale by D |
| Crane_GrabTop | Trolley | (0, 0, −0.50 − D) | Translate vertically. Use D from 0.40 to 5.33 |
| Crane_ClawL | GrabTop | (0, 0, −0.68) | Negative X jaw, Blender Y rotation 0 to +36° |
| Crane_ClawR | GrabTop | (0, 0, −0.68) | Positive X jaw, Blender Y rotation 0 to −36° |

Both jaws close at zero. The reimport check sampled 0°, 12°, 24° and 36°. At 36° the opposed cutting edges are about 1.17 m apart. Open by rotating their lower edges away from one another. In Unreal the negative X edge should rise and move toward −X. The trolley datum is at 7.50 above grade and the two cable exits are at 7.00. The lowest closed tooth is at approximately 5.330 − D above grade. Stop descent against the pile or terrain before this reaches zero. Keep D below 2.43 to clear the 2.90 m hopper lip when crossing it, with extra margin for uneven ground. For example, D = 2.1 leaves about 33 cm clearance over the rim. Parent the grab to the trolley so it never inherits cable stretch.

These are suggested kinematic limits. Slew clearance depends on placement. Allow space for a roughly 3.1 m rear sweep and the 9.05 m forward reach. The canopy, dark opaque glazing and lamp reflector share the jib material. A working light, moving drum, hydraulics, cable sag and automatic collision stops are outside these static exports.

## Mud rut and verge

Grass_A, Grass_B and Grass_C use the centre of the root cluster at grade. Use an opaque **two-sided** material in Unreal. Each taper is a geometric blade or seed head with no opacity texture. The thin leaves will disappear from some angles if backface culling stays enabled. The roots extend about 1 cm below zero. B is the tallest and C bends low in the opposite direction.

Rock_A and Rock_B use the footprint centre at grade. The buried skirts extend roughly 45 and 30 mm below grade respectively. Debris_A is one fixed dressing mesh for the mud rut. Its ground pivot is between the dented RECEPTION sign and the boards. The boot, broken timber, nails, loose splinters and sign have no independent travel. These six props are static.

## HoseTube

HoseTube is an open 24-sided shell centred at zero. The two mouth loops are at Z = ±0.5 and the crest diameter is 1.0. Set X and Y scale to 0.16 for a 16 cm duct. Set Z scale to the desired segment length in metres. U wraps once around the duct with the seam at +X. V runs from 0 at the lower end to 1 at the upper end. Use the existing hose material. The rubber finish in the proof is for inspection only. No textures ship with this mesh.

## Reproduction and verification

Run Blender 5.3.1 headless from the project root, one process at a time. Use the same command for each generator, substituting the script name. Omit `--final` for unbaked previews. A preview overwrites that generator’s proof images.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --factory-startup -t 8 --python-exit-code 1 -P Art/Blender/hands.py -- --final
```

The generators are `hands.py`, `crane.py`, `grass.py` and `hosetube.py`. All use `wckit.export`. The local helper `parts2.py` checks reimported bounds and triangles during export. Run that helper with `-- --all` for a separate disk audit of the FBXs, PNG dimensions, handle grip, cable endpoints and jaw movement. The hose generator also checks its reimported open boundary edges, winding and UVs. No Unreal content import is part of these scripts.

## Measured exports

These bounds come from fresh FBX imports and are rounded to 0.01 mm. Map size is the side length of each square BaseColor, Roughness, Metallic and Normal PNG.

| Asset | Triangles | Map size | Min XYZ (m) | Max XYZ (m) |
| --- | ---: | ---: | --- | --- |
| Hand_Bucket | 19894 | 4096 | -0.33611 -0.17699 0.05803 | -0.03408 0.05094 0.20484 |
| Hand_Turret_L | 19786 | 2048 | -0.72261 0.06433 1.05611 | -0.41070 0.26685 1.25994 |
| Hand_Turret_R | 19906 | 2048 | -0.72261 -0.26685 1.05611 | -0.41070 -0.06433 1.25994 |
| Hand_Turret762_R | 19746 | 2048 | -0.42005 -0.15485 0.40212 | -0.06201 0.04767 0.60594 |
| Crane_Base | 23016 | 2048 | -2.22500 -1.24750 0.00000 | 2.22500 1.19359 4.20000 |
| Crane_Jib | 18140 | 4096 | -2.87200 -1.79265 0.00000 | 9.05200 1.22738 5.43100 |
| Crane_Trolley | 6900 | 2048 | -0.51700 -0.69686 -0.51450 | 0.51700 0.69686 0.27900 |
| Crane_GrabTop | 6820 | 2048 | -0.41555 -0.56851 -0.78900 | 0.41555 0.56851 0.02200 |
| Crane_ClawL | 4940 | 2048 | -0.88850 -0.53657 -0.98989 | 0.11100 0.53657 0.11100 |
| Crane_ClawR | 4940 | 2048 | -0.11100 -0.53657 -0.98989 | 0.88850 0.53657 0.11100 |
| Crane_Cable | 2640 | 2048 | -0.01240 -0.01169 -1.00000 | 0.01240 0.01169 0.00000 |
| Grass_A | 672 | 1024 | -0.38911 -0.27282 -0.00974 | 0.31889 0.36501 0.39526 |
| Grass_B | 658 | 1024 | -0.23161 -0.48405 -0.00960 | 0.61239 0.32236 0.49240 |
| Grass_C | 693 | 1024 | -0.48211 -0.32663 -0.00957 | 0.16640 0.32337 0.30043 |
| Rock_A | 2908 | 2048 | -0.46189 -0.32653 -0.04536 | 0.46178 0.32650 0.45113 |
| Rock_B | 2908 | 2048 | -0.30900 -0.27317 -0.02953 | 0.30900 0.27318 0.29454 |
| Debris_A | 4972 | 2048 | -0.65607 -0.40814 -0.00400 | 0.50200 0.48548 0.23042 |
| HoseTube | 2976 | FBX only | -0.50000 -0.50000 -0.50000 | 0.50000 0.50000 0.50000 |


## Render review

| Set | First review | Second review | Final adjustments |
| --- | --- | --- | --- |
| Hands | The studio floor cropped the pail. The cuff looked pale and the trigger finger stopped too far back. Included the reference meshes in framing, darkened the leather and moved the finger. | Added a snap tab, broke up the cuff fibres and raised the three back seams. | Seated the edge cords in the rolled hem, narrowed the ridges and checked the baked views. |
| Crane | The opening test exposed loose fasteners on the mirrored jaw. The cheek plates had gaps and the windows looked like flaked paint. Repositioned the bolts, extended the cheeks and changed the glazing. | Fixed the hanging ends of the new braces, added the drive covers and fitted the inventory plate. | Clamped the lamp conduit to the roof, adjusted warning bands and checked both jaw poses. |
| Verge and debris | The stones repeated a silhouette, grass clumps looked alike and the boot lacked construction detail. Cut new fracture planes, varied wind direction and added a welt. | Moved the channel away from the lettering, softened overly regular mineral bands and leaned the seed stalks. | Curved the boot tongue, adjusted the lace height and reframed the low grass. |
| Hose | The first rendering had thin end edges and a uniform sinusoidal wall. Added collars and reshaped the ribs. | Broadened both end lands, sharpened the valleys and adjusted the shoulder radii. | Checked the open bore, side profile and UV seams on the reimport. |

The studio proofs in `Art/Renders` include the matching handle or gun for context. Those reference meshes are excluded from the hand exports. Crane detail views show the connected assembly so the pins and cable endpoints can be inspected in place. These Blender checks do not test Unreal camera clipping, in-game lighting, runtime collision or material settings.

