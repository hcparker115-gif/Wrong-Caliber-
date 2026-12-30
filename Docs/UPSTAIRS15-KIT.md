# M15 kit: Upstairs (brief from Claude, 2026-12-30)

Phase 15 of Docs/BREAKWATER-20.md, on the third hull (HalfL 2400, HalfW 1600, deck Z 420). Three things: a second gun gallery above the outer walk, a street made of the shops people have salvaged, and a little salvage train that hangs on the stern and goes out for scrap. Same grubby realism, green, ochre, bare steel, dry signs. NO stairs anywhere: folding ladders only, and every fence you draw will be made solid.

Units UE cm, +X forward, +Y starboard, heights above the DECK unless noted. Where things are today: outer rail at Y +-1600, small guns at Y +-1535 (42 half, 190 high, they fire outward over the rail), edge belt centre Y +-1300, crane legs Y +-757, plots Y +-1000 (410 square, 500 apart, X -1550 to 950), side ladders amidships at X 0 (check BW3_Rails for the gate), corner tubs at the four corners with radius about 230, guns under the rim at X +-650 and others. Read BW3_Rails, BW2 bucket lift parts, BT_Tower gallery and the station exports for the real sections before you start.

| Name | Pivot | What it is | Max tris |
|---|---|---|---|
| UP_Gallery | section centre, deck, at Y 1500 (starboard, front is +Y) | One 900 long, 190 wide section of upper gun gallery, floor top at 330, clear height below at least 300. Posts on the inner line and at the rail, nothing between that blocks a man walking along the outer walk, or the guns below from firing outward between -20 and +20 degrees pitch: keep posts at the section ends and wide apart. Open at both ends so sections join. Four round gun seats at X -337.5, -200, 200, 337.5. Same part is turned 180 for port | 9k |
| UP_Gallery_Rail | same | Rails for a section: outer rail low enough (floor + 95) for guns with their eye at floor + 185 to fire over, inner rail with a 100 wide gap for the ladder at X 0 | 4k |
| UP_Gallery_End | end plane, same Y | End rail that closes a run of sections | 1k |
| UP_Lift | base on deck, beside the edge belt | Bucket lift from the edge belt up to the gallery, stands on the inner side of a section, ends in a chute that feeds a trough. Match the reach of the existing BW2 lift and tell me where the buckets run | 5k |
| UP_Trough | section pivot | Feed trough along the back of the gun seats, runs the length of a section, open top so rounds show | 2.5k |
| UP_Ladder_Top, _Mid, _Low | as BT ladder | Folding ladder deck to gallery floor, folds up under the floor. Reuse the existing ladder's action and give me the slide lengths | 2k |
| UP_StreetLamp | base | Salvaged municipal street lamp cut down to 380 high, bolted to the deck. UP_StreetLamp_Lens separate | 2k |
| UP_Bunting | midpoint at 340 | String of washing, flags and bulbs, 500 long, sagging, spans two lamps | 2k |
| UP_Sign | base | Street name post. BREAKWATER ROW, with a second plate that says NO THROUGH ROAD | 1.5k |
| UP_Bench, UP_Planter, UP_PostBox | base | Street furniture for between the plots, each within 160 x 60 | 1.5k each |
| UP_Cradle | ship pivot | Davits and shelf on the stern, port side of the courier pad, for the train to hang on: train lies across the ship, along Y, between Y -480 and Y -1450, behind X -2400. Must not touch BW2_Pad, the ladder notch, the ramp or the corner tub. Two arms separate as UP_Davit, pivot at the hinge | 8k |
| UP_Train_Loco | ground centre, +X forward | Salvage train engine, tracked, about 300 x 170 x 210, a face made of headlamps, plate reading THE 4:15 | 9k |
| UP_Train_Wagon | ground centre | Open wagon, 280 x 160, coupling at both ends, room for crates. Two are used | 6k |
| UP_Train_Claw | shoulder on the second wagon | Small salvage grab, turns about Z | 2k |
| UP_Train_Lens | loco pivot | Headlamps | 0.4k |

For each: a READY line here with bounds, tris, solids, pivots, moving axes, travel and rest pose. Say where the brief's numbers were wrong and what you used instead. Renders in Art/Renders: UP_gallery (outside, with guns on both levels), UP_walk (eye level on the walk beneath), UP_up (eye level on the gallery), UP_street, UP_stern (train hung up), UP_train (on the road), UP_far (80 m, whole ship).

House rules, export layout, textures and checks as in Docs/WORKS14-KIT.md. Do not touch Source/, Content/ or Tools/. No Unreal, no compile, no commits, no deleted files. One Blender process at a time, 4 threads, background only; never close or save over a Blender window the user has open. Packaged checks are running on this PC, so go easy.

## Art handoff

UE cm, +X bow, +Y starboard, +Z up. Bounds below are mesh-local min to max. Solids are centre / half extents, in the same frame unless marked ship. No baked collision. Use unit scale. Fixed pieces have zero travel and rest at zero local rotation unless a placement below specifies yaw. Transform all their boxes with them. Use the lens maps as BaseColor emission.

### Gallery and feed

Use the section frame at ship **(X,1500,420)**, yaw 0. For port put it at **(X,-1500,420)**, yaw 180. Apply that transform to all section-local positions, including the ladder and lift. Four joined sections in the review use ship X **-1350, -450, 450, 1350**. The rim of the nearest tub is well beyond either run end.

- **UP_Gallery READY** | 8,880 tris | section pivot, bounds (-450,-95,0) to (450,95.655,331.62). Deck top **330**. Floor solids (±250,0,315) / (200,95,15) and (0,44.5,315) / (50,50.5,15). This leaves the ladder recess X -50..50, Y -95..-6 open. Four full-height post boxes (±370,-35,150) and (±370,63,150) / (15,13.5,150). Walkable flat steel, with thin paint and hold-downs. Seat centres **(X,25,331)** at X **-337.5, -200, 200, 337.5**. Place BW_Station at a seat, yaw +90, then Auto_Base and Auto_Yoke at seat +155 Z and the gun at seat +185 Z. The 1 cm seat is included in that 331.
- **UP_Gallery_Rail READY** | 3,040 tris | section pivot, bounds (-450,-94.725,330) to (450,94.725,440). Solid outer rail (0,90,377.5) / (450,5,47.5). Inner pair (±250,-90,385) / (200,5,55). Solid ladder returns (±55,-46,385) / (5,44,55). Opening **100** wide, clear down the middle. Leave the ends open.
- **UP_Gallery_End READY** | 412 tris | pivot in end plane, bounds (-4.5,-85,330) to (4.725,85,425). Solid (0,0,377.5) / (5,85,47.5). One at each exposed run end (±450,0,0) in the last section's frame. Yellow strip faces +X at yaw 0, turn 180 at the -X end.
- **UP_Trough READY** | 1,168 tris | section pivot, bounds (-450,-137.5,314) to (450,-89.25,376.5). Channel solid (0,-118,362.25) / (450,19.5,14.25). Brackets at X ±150, ±275, ±400, each (X,-113,331) / (7,24.5,17). Trough runs along X on the inboard **outside** of the rail. Use Y **-118**, bed top **352.5**, open width 28, lip **376.5**. Put the bottom of each loose round just above the bed. Neighbouring troughs meet at ±450. Clear the ladder from below, between the trough and the last rung.
- **UP_Lift READY** | 3,264 tris | own base on deck. Bounds (-52.5,-49.5,0) to (46,85,458). Replace **one straight belt cell** at (X,-200,0) in section space, same yaw as section. The review uses section-local X -200 or +200. Keep the moving belt logically continuous but omit that cell's frame and skins. Pickup at 44. Solid tower (0,0,232) / (46,50,232) includes moving buckets. Chute solid (-29,60,400) / (24,25,39), outlet (-29,85,383), just above trough centreline at lift Y 82. Keep the chute away from the ladder opening.

**Bucket motion.** Reuse unscaled BW2_Lift_Bucket. The local Y axle and 24 radius are unchanged. Lower and upper axle centres (0,0,44) and (0,0,420). Start (24,0,44), zero pitch, rise to (24,0,420). Then (24 cos θ,0,420 + 24 sin θ) for θ 0..π, descend at X -24 to 44, then (24 cos θ,0,44 + 24 sin θ) for θ π..2π. FRotator pitch in degrees follows θ, held at 0 and 180 on the straights. Length **902.796**, 28 buckets at **32.243** spacing. Swept Z about 0.97..463.03. Release at the top turn toward the side chute. The game supplies the rounds and buckets.

- **UP_Ladder_Top READY** | 684 tris | foot pivot **(0,-18,0)** section local, yaw **+90** relative to section. Bounds (-4.825,-47,204) to (13,47,330). Solid (4.09,0,267) / (8.92,47,63). Fixed, upper rung 324. Face +Y in section space to climb. Step off onto (0,40,330).
- **UP_Ladder_Mid READY** | 528 tris | same foot and yaw, bounds (-15.825,-41,204) to (-6.5,41,330). Solid (-11.16,0,267) / (4.67,41,63). Translate **-102 Z** at full extension.
- **UP_Ladder_Low READY** | 552 tris | same foot and yaw, bounds (-26.825,-36,204) to (-17.5,36,330). Solid (-22.16,0,267) / (4.67,36,63). Translate **-204 Z**. Both slides are relative to Top, each multiplied by deployment 0..1. At rest all three nest at Z 204..330 inside the lip. Deployed feet Z 0, first tread Z 16. Use climb interaction in place of blocking the climber with the rungs.

**Clearances and placement corrections.** The BW3 marked lower walk is |Y| **1355..1445**. Even the deployed ladder stops at 1455.175 and the inboard feet at 1451.5. The structural underside starts above Z 300. The stock side rail actually has a **closed** 130 cm span between posts at X ±65. The BW3 stern ladder cutout is at positive Y 356..536. The run layout above also keeps X ±65 free of new posts at the side seam. Do not put a lower gun under a ladder or a leg. Sample lower guns are at section X ±220, Y +25, deck Z 0, facing +Y. Keep lower gun centres at least 80 cm from the post lines at section X ±370 and 115 cm from the ladder centre.

BW_Station is wider than a 42 half box. Its true half spans after yaw are **63.365 along the ship and 57 across**, and the turret pin is 155 + 30 = **185** above the mounting plane. I used |Y| **1525** for the lower review guns so their feet sit inboard of the rail centre. The new gallery clears rays from 1525 and 1535 through the required pitch range. At very oblique angles the old 145-high BW3 shield is the limit. At 1525, yaw 50° off normal and pitch -20°, the ray from ship X -670 hits that shield. All sampled rays within ±44° of normal cleared both. The upper walk behind a full-size BW_Station is only about 53 cm wide at its base. If through passage for a larger capsule is required, use the game's slimmer gun collision and keep the two mounts next to the ladder free where players need to pass around the solid returns.

### Breakwater Row

Use deck-level pivots except for the clothesline. The signs, seat and mail slot face local +Y. The street lamp projects in +X. For the review, plot centres follow the brief at X -1550 to 950 in 500 increments. **BW3_Plot itself is 420 square**, not 410. That leaves 80 between neighbouring frames. Turn the 160-class furniture 90° to run it lengthwise down these gaps. The older HULL03 art review uses a different X origin, 50 cm aft. Follow the game's centres for placement.

- **UP_StreetLamp READY** | 1,728 tris | foot pivot, bounds (-22,-29,0) to (105,29,379.806). Solid foot (0,0,4.5) / (22,22,4.5), column (0,0,162) / (19,19,153), neck and head (49,0,342.5) / (56,29,37.5). Nominal 380 height. Line ties off at Z 340.
- **UP_StreetLamp_Lens READY** | 72 tris | same foot and rotation, bounds (61,-15,308) to (91,15,328). No separate solid. Light centre (76,0,318).
- **UP_Bunting READY** | 1,350 tris | pivot midway between ties at deck +340, bounds (-250.241,-13.742,-90.275) to (250.241,4.507,0.792). Along local X, 500 between posts. Soft washing, pennants and festoon bulbs, no solid. Lowest point 249.7 above deck.
- **UP_Sign READY** | 1,292 tris | foot pivot, bounds (-96,-19,0) to (96,19,291). Post (0,0,145.5) / (20.5,19,145.5), two-sided plates (0,0,222) / (96,11,40). BREAKWATER ROW above NO THROUGH ROAD.
- **UP_Bench READY** | 1,368 tris | foot pivot, bounds (-78,-29.458,0) to (78,27,93.546). Solid (0,-1.23,46.78) / (78,28.24,46.78). Slats at Z 48.5.
- **UP_Planter READY** | 1,464 tris | foot pivot, bounds (-75.5,-27.5,0) to (75.5,29.855,79.444). Solid case and plate (0,1.18,22) / (75.5,28.68,22). Soft foliage. PLEASE KEEP OFF THE GRASS.
- **UP_PostBox READY** | 1,020 tris | foot pivot, bounds (-30,-30,0) to (30,30,129). Solid (0,0,64.5) / (30,30,64.5). Slot Z 89.

### Stern and road train

All cradle and parked positions in this section are **ship coordinates**, including Z. The paired davits and fixed shelf together cost **7,200 triangles**. The shelf supports the parked vehicles. The davits end in open-centred hoist eyes above the two couplings. If animating a tackle, draw the moving lines in code between each eye and its coupling.

- **UP_Cradle READY** | 4,712 tris | **ship origin**, yaw 0. Bounds (-2856.855,-1435,188) to (-2381,-495,416.514). Fixed shelf (-2750,-965,364.5) / (107,470,21). Train plane **Z 385**. At Y -816 and -1116 use support boxes (-2611,Y,271) / (231,38,83) and hinge housings (-2510,Y,380) / (52,36,37). Two diagonal end stays run from (-2400,-816,291) to (-2749,-542,348) and (-2400,-1116,291) to (-2749,-1390,348), section 17 × 18. Plate anchors intentionally overlap the stern skin. The courier pad ends at Y -430, leaving 65 to the shelf. The stern ladder is on the opposite side.
- **UP_Davit READY** | 1,244 tris each | hinge **(-2510,Y,385)** at both Y values. Local bounds (-264.422,-18,-28) to (50,18,305.974). Upright (-16,0,108) / (67,18,136), crown (-109,0,264) / (156,18,42). Rotate both boxes around the hinge with the mesh. Hoist eye (-240,0,242). Rest yaw, roll and pitch 0. FRotator pitch about Y, positive swings out aft. **0..15° parked**, **0..35° empty**. At 18° the forward arm reaches the parked train. Do not run the empty stroke through stationary vehicles. Ignore the pin and bearing contact.
- **UP_Train_Loco READY** | 8,608 tris | ground centre, +X forward. Bounds (-158,-85.325,0) to (161.775,85.325,207.5). Lower solid (2,0,42) / (160,85.33,42), upper (3,0,145.75) / (145,74,61.75). Rear coupler **(-158,0,45)**. Rest on shelf **(-2750,-658,385)**, yaw **+90**, nose toward the pad. Rigid vehicle, move along local +X and steer about Z. THE 4:15 is 319.8 long including drawgear and pilot.
- **UP_Train_Lens READY** | 272 tris | loco pivot, bounds (-133,-56.2,110) to (152,56.2,145.2). No separate solid. Forward lights (152,±46,135), red tail pair (-133,±46,115).
- **UP_Train_Wagon READY** | 5,952 tris each | ground centre. Bounds (-150,-81,0) to (150,81,146). Lower solid (0,0,37) / (131,81,37), couplers (±136,0,45) / (14,14,9). Use side walls (0,±73.5,110) / (131,7.5,36) and ends (±126,0,104.5) / (8,66,30.5). Cargo floor Z **74**, clear rectangle X ±120, Y ±65. Two BW_Crate bases fit at (-57,0,74) and (50,0,74) on the first wagon. The couplers at **(±150,0,45)** make the wagon 300 long overall. Park at **(-2750,-966,385)** and **(-2750,-1266,385)**, yaw +90. Follow the loco at centre offsets **-308, -608 X** on a straight. Articulate about Z at the shared coupling points.
- **UP_Train_Claw READY** | 1,882 tris | shoulder foot **(-85,0,74)** on the second wagon, ship (-2750,-1351,459) at rest. Bounds (-28,-33.923,0) to (154.923,33.923,144.449). Solid (63.47,0,72.23) / (91.47,33.93,72.23), rotate with the arm. Zero local yaw points toward the front of the wagon. Use **-14°..+14° about Z** while grabbing inside the empty bed. Finger centre (121,0,26). The low fingers prevent free spinning through the side walls. The grab is a single rigid mesh.

Parked train Y **-1416..-496.23**, wholly aft of X -2400. The preserved pad, ladder notch, ramp and port tub need no changes. The engine and both wagons move as game actors. No separate track or wheel animation is required by these FBXs.

### Checks and rebuild

**49,492 unique triangles in 21 FBXs**, 84 maps. Each `Art/Export/UP_*` folder has `SM_<name>.fbx` and four 2048 × 2048 `T_<name>_*.png` maps. BaseColor sRGB, Normal, Metallic and Roughness linear. The street and train use the bridge enamel strips. Imported each FBX again in Blender 5.3.1. One triangulated mesh, one material, one UV set, identity transform, finite positions, UVs in range, no duplicate or zero-area triangles. Checked budgets individually and combined for the ladder, lamp and two-arm cradle. Decoded all 84 maps.

Geometry checks include a 5 cm floor grid, the rail opening, longitudinal lower-walk rays, the moving ladder guides, stock station fit at all four upper seats, lower firing rays every 1° of pitch and 2° of yaw, 560 bucket poses against the lift excluding drive contact, adjacent belt sections, trough clearance, parked train bounds, pad, ramp and corner tub, the arm sweep in 1° steps, two real crates and the rotating grab. These are Blender checks. Gameplay collision, navigation, animation and Unreal import remain untested.

Run sequentially from the project root with Blender 5.3 on PATH. The bake uses the same local Windows fonts, system Python, bridge, station and scenery helpers as WK14.

```
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/up15_kit.py -- all
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/up15_audit.py -- --png
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/up15_review.py -- train street gallery walk up stern far
```

### Review stills

`Art/Renders/UP_seats.jpg` shows all four BW_Station bases from above at the revised seat centres.

`Art/Renders/UP_gallery.jpg` shows both gun levels. `UP_walk.jpg` is at ship Z 585 on the marked walk. `UP_up.jpg` is at ship Z 915 on the gallery. `UP_street.jpg` shows the shopfronts before fitting the edge conveyor and gallery. `UP_stern.jpg` shows the shelf and empty wagons. `UP_train.jpg` shows the loaded road train. `UP_far.jpg` is 80 m from ship point (0,0,700). The review uses the exported meshes and maps, with extra scene lights for the lamps. Files ending in `_proof` are earlier work prints.
