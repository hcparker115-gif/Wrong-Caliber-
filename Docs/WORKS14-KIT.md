# M14 kit: Manufactory (brief from Claude, 2026-12-30)

Phase 14 of Docs/BREAKWATER-20.md. Two buildings for the plots on the third hull: a press hall that turns the rounds you have too many of into the ones you lack, and an assembly shop that builds turrets out of salvaged parts. Grubby realism, green, ochre and bare steel like the rest of the ship, dry humour in the signs. Breakwater's own machinery, not a stolen shop: sawtooth roof, riveted, repaired.

Units UE cm, +X the front, +Y right, pivot at ground centre. Deck plots are 410 x 410 at 500 spacing, belts are 100 wide on a 100 grid with their top at 40 (see BW_Belt and GS_Chute exports for the real sections). Nothing may exceed Z 560 except where noted; the crane carries loads over Z 877 less 209.

| Name | Pivot | What it is | Max tris |
|---|---|---|---|
| WK_Press | plot-pair centre, at deck | Press hall, 880 x 400 footprint, stands across TWO neighbouring plots along X. Sawtooth roof with real glazing bars, long side (+Y) open enough to see three presses from the deck. Belt port at -X end (in) and +X end (out), both centred on Y 0, opening for a belt with heaped rounds. Hopper over the in port, chute at the out port | 22k |
| WK_Press_Ram | own top guide | One press ram and die head, moves straight down 60 cm. Used three times | 2k |
| WK_Press_Wheel | own axle | Flywheel for each press, turns about Y. Used three times | 1.5k |
| WK_Pocket | own axle | Pocket wheel that lifts rounds from the in port up to the hopper, turns about X, about 180 across | 2.5k |
| WK_Press_Lens | same as hall | Lamps, furnace mouth glow, roof glazing glow | 1k |
| WK_Assembly | plot centre, at deck | Assembly shop, 380 x 380 on one plot. Open front (+X) with a bench where a turret is being put together: leave the middle of the bench clear, 120 x 120 at Z 95, the game stands the real gun there. Racks of barrels and receivers at the back, gantry hoist | 16k |
| WK_Assembly_Arm | shoulder | Two-piece tool arm over the bench, upper part, turns about Z | 1.5k |
| WK_Assembly_Fore | elbow | Lower part, pitches about Y | 1.5k |
| WK_Assembly_Lens | same as shop | Bench lamp and sign lamps | 0.6k |
| WK_Barrel_Short, WK_Barrel_Long, WK_Receiver, WK_Drum | own mount | Parts shown on the bench while a gun is being built. Generic heavy turret parts to the scale of the existing turrets | 1k each |

Signs: the hall reads PRESSED FOR TIME. The shop reads SOME ASSEMBLY. A notice of your own in each.

For each: READY line here with bounds, tris, solids, port positions and heights, ram travel, axles, bench point, arm pivots and a rest pose. Renders to Art/Renders: WK_hall, WK_hall_in (from the belt end), WK_shop, WK_shop_bench, WK_deck (both on the third hull beside a GS station, the crane and the BT tower, eye level), WK_far (80 m).

House rules, export layout, texture and checking conventions as in Docs/BRIDGE13-KIT.md. Do not touch Source/, Content/ or Tools/. No Unreal, no compile, no commits, no deleted files. One Blender process at a time, 4 threads, background only; never close or save over a Blender window the user has open. Packaged checks are running on this PC, so go easy.

## Art handoff

Coordinates are UE cm, +X forward, +Y starboard, Z up. Use unit scale. Bounds run from local minimum to maximum. Solid boxes use centre / half extents. Rotate part boxes with their parents. The fixed boxes below block player entry into working machinery. Ignore contacts between a building and its own fittings. No collision is baked.

### Press line

- **WK_Press READY** | 19,216 tris | deck pivot halfway between plots, bounds (-440,-200,0) to (440,200,554.5). Footprint 880 × 400. The three numbered bays face +Y. The open intake hopper sits over the pocket wheel at -X. A folded chute falls toward +X. The notice reads COUNT FINGERS AFTER USE.
- **WK_Press_Ram READY** | 1,140 tris each | top guide, bounds (-41,-37,-86) to (41,38.325,60). Local solid (0,0.663,-13) / (41,37.663,73). Use three at **(X,56,230)** with X = **-188, 25, 238** in bay order. Rest at zero rotation and zero displacement. Translate straight down 0–60 along -Z. The die face goes from Z 144 to Z 84, exactly level with the fixed anvil at full stroke.
- **WK_Press_Wheel READY** | 1,380 tris each | axle pivot, bounds (-74.6,-13,-74.6) to (74.6,21,74.6). Use the same three X values at **(X,151,263)**, independent of the ram translation. Rotate about local Y, zero at rest. Swept solid (0,4,0) / (74.6,17,74.6).
- **WK_Pocket READY** | 2,432 tris | axle **(-405,0,190)**, bounds (-26.9,-88,-88) to (26.5,88,88). Twelve open scoops, local X rotation, zero at rest. Swept radius 88.956, solid (-0.2,0,0) / (26.7,89,89). The pickup apron ends at Z 99. The lowest scoop stays above Z 101 and the hopper starts at Z 286.
- **WK_Press_Lens READY** | 396 tris | hall pivot, bounds (-433.767,-188,40.720) to (397,198,510.936). Drive emission from BaseColor for the clerestories, bay lights, firebox and indicators. No separate solid.

**Belt connection.** Mouths at (-440,0,44) in and (440,0,44) out. Both take an unscaled belt 60 cm into the building. The clear width is 110, Y -55 to +55. Clear from deck to Z 94 at the intake and Z 98 at the outlet. Seat the belt ends at X ±380, Y 0, running +X. For a complete BW_Belt100 and its surface use centres (±430,0,0) relative to the hall. On the 100 grid, the nearest external cell centre is X ±500. Its inner edge is X ±450, 10 cm outside the mouth. For a continuous run allow a 70 cm transition from ±450 to ±380.

**Height adjustment.** The brief gives belt top Z 40. The actual BW_Belt100_Surface reads **Z 44**, with BW_Belt100 sides at Z 52.8 and overall width 84. Both transfer lips use **44** so there is no step. GS_Chute starts at 40 and rises to 50. The matching point on that slope is chute-local X 16.8. The hall includes its own outlet chute.

**Hall solids.** Main machine bank (0,0,202) / (380,200,202). At each X ±410 give both outer cheeks (X,±127.5,202) / (30,72.5,202). Bridge the intake with (-410,0,249) / (30,55,155) and the outlet with (410,0,251) / (30,55,153). These four cheeks and two headers leave the belt passages open. Roof (0,0,461) / (440,200,57), stack cap (-343,137,536.25) / (33,33,18.25). Stack top Z 554.5 gives 5.5 cm under the brief's ceiling.

### Assembly bay

- **WK_Assembly READY** | 13,724 tris | plot centre at deck, bounds (-190,-190,0) to (190,190,444.5). +X open. Bench centre **(0,0,95)**, level clear square X and Y [-60,60]. Put the game gun's base here at zero rotation, barrel toward +X. Fixed vise on -Y, oil can and sockets on +Y. The hoist hangs over the +Y end. Notice on the bench reads SPARE PARTS ARE NORMAL.
- **WK_Assembly_Arm READY** | 788 tris | shoulder **(-79,-94,260)**, bounds (-25,-26,-19) to (144,26,37.986). Solid (59.5,0,9.5) / (84.5,26,28.5). Yaw around local Z. Park at **+10° yaw** with zero pitch and roll. Use +10° to +50° on an empty bench.
- **WK_Assembly_Fore READY** | 652 tris | elbow **(126,0,0)** relative to the rotating shoulder, bounds (-15.994,-15,-127.5) to (32.499,15,14). Solid (8.253,0,-56.75) / (24.247,15,70.75). Inherit upper yaw, then pitch about local Y. Park at **0° pitch**, elbow shop-local (45.086,-72.120,260). Tip at (0,0,-127.5) in forearm space. Tested FRotator pitch -18° to +18°. Choose a shorter working stroke for bulky guns or loose parts.
- **WK_Assembly_Lens READY** | 196 tris | plot pivot, bounds (-61.5,-142.724,190) to (184,142.724,301). BaseColor emission on the bench shade, overhead strip and two sign lamps. No separate solid.

**Shop solids.** Conservative occupied plot (0,0,154) / (190,190,154) including floor, bench, racks, solid side panels, corner posts, foot guard and tooling. Roof (0,0,376.25) / (190,190,68.25). For placement traces use a dedicated bench box (0,0,92) / (60,60,3) and ignore the shop's player blocker. The two movable tools and display parts sit inside that blocker.

### Loose parts

All four are display meshes. Use their local boxes if individually selectable. Bench positions below are alternatives for different build stages.

- **WK_Barrel_Short READY** | 864 tris | breech centre, +X bore, bounds (0,-19,-19) to (156,19,19). Solid (78,0,0) / (78,19,19). On the bench at (-53,0,114).
- **WK_Barrel_Long READY** | 880 tris | breech centre, +X bore, bounds (0,-19,-19) to (232,19,19). Solid (116,0,0) / (116,19,19). On the bench at (-53,-46,114), muzzle X 179.
- **WK_Receiver READY** | 924 tris | base mount, bounds (-69,-42,0) to (78.5,42,76.551). Solid (4.75,0,38.276) / (73.75,42,38.276). In the close view at (-5,0,95). Barrel seat (78.5,0,29) relative to this part.
- **WK_Drum READY** | 984 tris | axle centre, axis Y, bounds (-35,-26,-35) to (39,26,35). Solid (2,0,0) / (37,26,35). In the close view at (-19,69,129), sitting on the wooden return.

### Checks and rebuild

**43,576 unique triangles**, 48,616 with all three ram and wheel pairs and one copy of each loose part. Each of the 13 folders under `Art/Export/WK_*` contains one `SM_<name>.fbx` and four 2048 × 2048 `T_<name>_*.png` maps. BaseColor is sRGB. Normal, Metallic and Roughness are linear. The long signs and notices use the bridge kit's dedicated 2,024-pixel UV strips.

Blender 5.3.1 export and fresh readback passed. One mesh, one material and one UV set per FBX, identity transforms, finite vertices, UVs in range, no zero-area or repeated triangles, dimensions and budgets checked. All 52 PNGs decoded. Checked both belt sockets with rays and the imported belt sections, and the bench with 1,681 probes from Z 230. Sampled ram travel every centimetre, flywheel rotations every 5°, pocket rotation every 2°, shoulder yaw every 2° and forearm pitch every 3° against the fixed building meshes. Intended journal contacts and the die meeting the anvil are allowed. These are art checks only. No Unreal import, gameplay collision test or compile.

Run one command at a time from the project root with Blender 5.3 on PATH. The scripts reuse the existing bridge, station and scenery helpers.

```
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/wk14_kit.py -- all
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/wk14_audit.py -- --png
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/wk14_review.py -- hall hall_in shop shop_bench deck far
```


### Review stills

All six final JPEGs in `Art/Renders` use the exported FBXs and maps. `WK_hall.jpg` shows the three press bays and staggered strokes. `WK_hall_in.jpg` looks along the intake belt. `WK_shop.jpg` shows the two loose barrels and `WK_shop_bench.jpg` shows the receiver and drum. Supplemental lights in the renders stand in for the lamps and firebox.

`WK_deck.jpg` looks across the rail at eye height, ship Z 585 (165 above deck). `WK_far.jpg` is 80 m from ship point (-230,1000,655). Both show BW3, the salvage crane, GS_50 and the BT tower. The hall is at ship (-850,1000,424.6), yaw 0°. The shop is at (400,1000,424.6), yaw +90°. The lower-resolution files ending in `_proof` are earlier work prints.
