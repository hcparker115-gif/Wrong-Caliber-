# Wrong Caliber | Handhelds and rail guns 4B

All offsets below are **Unreal centimetres**. Blender uses metres, +X forward and Z up. The project import convention reverses Blender Y. Each component has one UV set, one opaque material and its own `Art/Export/<stem>/SM_<stem>.fbx` plus `T_<stem>_{BaseColor,Normal,Roughness,Metallic}.png`. Maps are 2048 square except the 4096 set on `EmpWater_Gun`. Use the existing normal and mask packing pipeline. Counts are triangles read back from the FBXs.

## Held weapons

The body, `_Slide` and `_Mag` all have the same zero pivot. Place them at identity under the hand node. The datum is on the bore above the top of the grip, as in the original small arms. Sight Z is the camera line at Y 0. It intersects the front tip or the centre of an open optic. Use a game reticle for the optics. Muzzle is (X, 0, 0), except the side-by-side pair below. Travel is a suggested animation along local −X, in cm. All `_Mag` parts can be hidden or withdrawn downwards.

| Stem | Type | Muzzle X | Sight Z | Travel | Body | Slide | Mag | Total |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| H9_1 | Service pistol | 15 | 2 | 4 | 20,660 | 10,043 | 3,388 | 34,091 |
| H9_2 | Machine pistol with deployed folding grip | 20.35 | 2 | 4 | 38,998 | 10,043 | 5,512 | 54,553 |
| H9_3 | Open-bolt, wire stock | 35.35 | 3.9 | 4 | 45,764 | 1,740 | 3,972 | 51,476 |
| H9_4 | Hooded front sight, curved stick | 37.3 | 4.4 | 4 | 46,648 | 1,740 | 3,992 | 52,380 |
| H556_1 | Carry-handle semi-auto | 60.6 | 6.5 | 3.5 | 52,760 | 1,740 | 3,988 | 58,488 |
| H556_2 | Short carbine | 50.1 | 6 | 3.5 | 45,184 | 1,740 | 3,992 | 50,916 |
| H556_3 | Rail and optic | 55.7 | 6 | 3.5 | 52,336 | 1,740 | 3,992 | 58,068 |
| H556_4 | Box-fed light machine gun | 71.2 | 6 | 3.5 | 49,376 | 1,740 | 3,780 | 54,896 |
| H12_1 | Side-by-side double | 64.2 | 2.7 | Pitch | 38,180 | 10,552 | 1,248 | 49,980 |
| H12_2 | Pump | 65 | 3.5 | 6 | 44,388 | 2,192 | 1,508 | 48,088 |
| H12_3 | Semi-auto | 70.4 | 3.5 | 3.5 | 42,096 | 1,740 | 1,508 | 45,344 |
| H12_4 | Automatic with drum | 67 | 6 | 3.5 | 50,704 | 1,740 | 6,668 | 59,112 |

* `H12_1_Slide` contains both barrels, fore-end and bead. Pitch the muzzles down about Y at **H = (12, 0, −3)**. For a rotation R, set local translation to H − R(H). A −34° Unreal pitch is a suitable opening pose. Muzzle centres at rest are (64.2, ±1.3, 0). `H12_1_Mag` is the pair of shells. Follow the same rotation while seated, then hide or extract for the exchange.
* `H12_2_Slide` is the pump. The pump and semi-auto use a removable carrier of two 12-gauge slugs under the loading port. The light machine gun’s visible 5.56 feed is part of its removable box. The remaining slides are pistol slides or bolt and charging handle assemblies.
* The trigger hand is part of each body. All except the service pistol also have a fixed left hand. This includes the machine pistol. Sleeves narrow behind the first-person view around X −46. They are opaque. Fingers do not follow the pump, opening barrels or magazine during animation. Check these transitions and bucket overlap in game. The machine pistol needs its support hand clear even when using a short camera offset.
* The provisional `GHands` dimensions in `WCPlayer.cpp` differed from these measurements at review time. Use the table above for ADS, flash placement and travel. Keep `HandMag` aligned with the double while the barrels tip or hide the seated rounds for the transition.

## Walkway and emplacement

`Emp_Cart` (27,068 triangles) and `Emp_Rail` (28,584 triangles) share a deck-level datum. Move the cart along Y. Its footprint is 88 × 108, with the mounting surface at Z 20. The push bar, brake and wheel meshes are integral to the cart. The running tread is tangent to Z 5.9. Track centres are X ±30 and the square-cut rail ends are Y ±200. Repeat at 400 along Y. The 84.4-wide sleepers fit under the cart.

Put each `_Mount` and `_Yoke` at the cart top centre. Yaw the latter about Z. Place the pitch node at **(0, 0, 95)** under the yoke, 115 above deck. `_Gun`, `_Belt` and `_Barrel` are local to this pin with zero additional offset. All barrel origins are on the bore or cluster axis. Sight and muzzle values below are relative to the pin.

| Stem | Feed | Muzzle X | Sight Z | Barrel action | Mount | Yoke | Gun | Belt | Barrel | Total |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| EmpWater | 7.62 | 86.6 | 14.8 | −1.2 X | 20,408 | 7,684 | 52,008 | 7,140 | 2,944 | 90,184 |
| EmpAir | 7.62 | 85.7 | 14.8 | −1.2 X | 8,064 | 6,408 | 40,272 | 7,140 | 2,944 | 64,828 |
| EmpRotary | .50 | 122.2 | 23.2 | Roll X | 8,064 | 6,408 | 34,776 | 7,140 | 28,584 | 84,972 |

* Feed meshes contain only linked cartridges. Hide the belt independently when empty. The box and tray stay with the pitching receiver. For the rotary, muzzle centres lie at radius 8.5 in the YZ plane every 60° from +Z. Use (122.2, 0, 0) for a single central effect.
* Let only `_Barrel` recoil or spin under pitch. The current `BuildEmplacement` hookup at review time also moved the two 7.62 receivers with recoil. Keeping the receivers under pitch holds the pins, spades, box and water fittings in place. The condenser stands on the cart with the fixed mount. Its hose is divided at the yaw swivel and the pitch union. It has no flexible simulation.
* Check yaw and pitch clearance against the push bar, can and walkway in engine. There is no swept-volume or gameplay collision test here. No changes were made to the existing single .50 or railgun.

## Regeneration and checks

Run from the project root, with Blender in background mode and no sound. Supply one or more exact names after the separator. Omit `--final` for procedural drafts. Drafts replace same-name renders.

```powershell
blender -b -noaudio --factory-startup -P Art/Blender/hand2.py -- H9_1 H556_1 H12_1 H9_4 H9_2 H9_3 H556_2 H556_3 H556_4 H12_2 H12_3 H12_4 --final
blender -b -noaudio --factory-startup -P Art/Blender/emplacement.py -- Emp_Cart Emp_Rail EmpWater EmpAir EmpRotary --final
```

The scripts use the shared modeling kit unchanged. Local helpers adapt the original glove surfaces before the turret transform, taper the cuffs, build perforated shrouds, triangulate before baking and reimport each FBX. The final studio views in `Art/Renders` use the baked maps. Look for `<name>.jpg` and `<name>_close.jpg`, plus `_fp.jpg` for handhelds or `_feed.jpg` for heavy guns. The handheld view uses an 80° horizontal field at (−45, −12, 14) in Unreal coordinates.

The disk check reads UV0, material count, local origin, triangles, map dimensions and render sizes. A ray just above the stated sight height checks the rest pose for obstructions. These are Blender checks. Unreal was not launched.

## Visual review notes

Each row records the issues addressed between procedural passes. The final views were checked again with the baked materials.

| Set | First review | Second review | Third review |
|---|---|---|---|
| H9_1 | Reposed index finger, cut slide grooves, reshaped rear cap | Opened the visible chamber side, darkened frame rail, added selector texture | Moved chamber to fixed body, lowered floorplate, warmed front insert |
| H556_1 | Lowered support grip, reinforced stock joint, interrupted guard ribs with vents | Stepped the adjustment dial, padded comb, shortened rear plate | Opened muzzle slots, added sling loop, fitted port cover |
| H12_1 | Cleared glove from sight line, moved bead to barrels, defined hinge | Reworked tang, added stock repair and supported rib | Seated tang, added fore-end catch and shifted shell rims |
| H9_4 / H9_3 | Lowered grip, revised rear aperture or end cap, reinforced butt | Added release paddles, stock or guard ribs and sight supports | — |
| H9_2 | Separated support grip from trigger hand, revised hinge, opened muzzle ports | Added hinge cheeks, ridged catch and sleeve on extended magazine | — |
| H556_2–4 | Corrected fingers through guard, added receiver details, connected belt to box | Added sight hardware, stock fittings and lid fasteners | — |
| H12_2–4 | Corrected fore-end grasp, lowered shell carrier, defined stock transitions | Detailed sight bases, tube or pump collars and drum rims | — |
| Cart / rail | Changed wheel fit and clearance, added brake cable, reinforced tie seats | Recessed buffers to footprint, added deck traction and grip rings, refined clips | — |
| EmpWater | Darkened jacket ribs, strapped can, exposed feed in additional view | Defined feed mouth, added cap retainer and rear fasteners | Reworked hose support, reinforced drain, detailed spades |
| EmpAir | Distinguished top cover, added carry grip and lower tube | Added cover ribs, guide rollers and grip collars | — |
| EmpRotary | Broke up motor casing, added rear fasteners and feed view | Revised .50 proportions, seated cluster collars and added feed guides | — |

