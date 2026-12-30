# Milestone 12: gun stations and the neighbours (Claude, 2026-12-30)

Phase 12 of Docs/BREAKWATER-20.md. Two very big guns that stand on the Outriggers' bolt-down plots, and the first other people on the road. User's rules: rivals are either diplomatic (guild rigs) or pirates; big rigs are rare; zombies stay the main enemy; no giant monsters; a gun shows ONLY its own ammunition.
Style: Straight Face. Grubby realism, dry humour in the small print. Must sit beside BW3_ hull, FK_ shops, R2_ street. Look at Art/Renders of those, and Docs/HULL03-KIT.md, FINDERS-KIT.md, RING2-KIT.md for the file route, scale, material slots, 2k maps and round trip check. UE cm, +X front.

## Batch A: gun stations (needed first)
A station fits a 400 x 500 plot. Everything that does not turn stays inside X +-180, Y +-180. Nothing above Z 440 with the barrels level (the crane passes over). Four crane lifting eyes on the drum so the ship's own crane can carry it.
| Name | Pivot | What |
|---|---|---|
| GS_Drum | ground centre | Riveted concrete and steel drum, height 200, access hatch, warning lettering. One belt port in the middle of each of the four sides, opening centre Z 45, 60 wide, 40 high: belts end there |
| GS_50_Yoke | drum top centre, turns about Z | Turntable, shield with rounded shoulders, seat nobody sits in (automatic), sight box |
| GS_50_Gun | trunnion; say where it sits on the yoke | Four .50 barrels, belts of .50 only. Elevates -8 to +65 without touching the yoke |
| GS_50_Barrels | same as GS_50_Gun | The part that recoils, 12 cm travel |
| GS_40_Yoke | drum top centre | Naval turntable, open back, loading tray |
| GS_40_Gun | trunnion | Twin 40 mm, clips of 40 mm only standing in the loaders |
| GS_40_Barrels | same as GS_40_Gun | 28 cm recoil, big flash cones |
Give muzzle points, trunnion position, clearances through full travel, and where spent cases leave.
Triangles: drum 8k, yokes 12k, guns 14k, barrels 5k at most.

## Batch B: the neighbours
One rig, two owners. A tracked land rig much smaller than ours: about 1500 long, 800 wide, deck at 330, highest point 900. Built like somebody else's idea of the same thing, from a bus depot and a grain barge. Must read as friend or trouble from 150 m, in silhouette and colour, before any lettering can be read.
| Name | What |
|---|---|
| RR_Hull | Bare rig: hull, cab, deck, track frames without tracks. Pivot ground centre |
| RR_Guild | Dressing that bolts over it: canvas awnings, crates of sorted rounds by caliber, signal flags, brass scales, clean cream and green paint. HONEST WEIGHT and, smaller, MOSTLY |
| RR_Pirate | Dressing: welded plates, spikes made from road signs, a stolen Breakwater scoop, rust red and black. FREE DELIVERY painted over somebody else's name |
| RR_Turret, RR_Turret_Gun | A small mount for the deck, turns and elevates, used by both. Two mount points per dressing: give them |
| RR_Link, RR_Wheel | One track link and one road wheel, so the tracks can really turn. Give the path: straight length, end radius, link count, wheel positions |
| RR_Wreck | The same rig burnt out and broken backed, to be scooped and stripped. Same footprint |
| RR_Guild_Lens, RR_Pirate_Lens | Lit parts |
Triangles: hull 25k, each dressing 18k, wreck 25k.

## Work rules
Write only under Art/ and this file. Not Source/, Content/, Tools/. No Unreal, no game, no compile, no downloads, nothing bought, no commits, no deletions, no sound. One background Blender at a time, never touch an open Blender window. Look at your renders critically and refine before READY. Write a READY line per piece under Changes as it is finished: bounds, solid boxes, pivots, triangle counts. Finish with one render of each station standing on a plot next to an FK_ shop, and one of both rigs beside the BW3 hull for scale.
Gate lettering, from the last kit: signs read from 40 m or more need their own texture space. DISTRICT 2 looked like DISTRICT 1 in game from the deck because of low texel density. If quick, give R2_Gate's sign panel a larger share of its map, same UV layout otherwise, and write R2_Gate v2 READY here.

## Changes
All coordinates below are UE cm, +X forward, +Y starboard. Bounds are local min to max. Solid proxies are centre / half extents, for code, with no embedded collision. Use unit scale. The detailed brief's twin 40 mm supersedes the 20 mm in the phase overview.

- **GS_Drum READY** | 7,940 tris | ground-centre pivot, bounds (-180,-180,0) to (180,180,200), solid (0,0,100) / (180,180,100). Belt end centres (±180,0,45) and (0,±180,45), clear mouth 60 wide × 40 high, 22 deep before the guides. Lift eyes at (±127.986,±127.986,184), bore radius 8.5 tangential to the drum. Access hatch on -X. Seat the yoke at (0,0,200). FBX and all four throat and eye probes passed.

- **GS_50_Yoke READY** | 6,452 tris | drum-top pivot, yaw about Z. Bounds (-159.16,-143.20,0) to (134,143.20,227), solid (-12.58,0,113.5) / (146.58,143.20,113.5). Trunnion (18,0,144) on yoke.
- **GS_50_Gun READY** | 12,156 tris | trunnion pivot, bounds (-89,-66.5,-35) to (78.5,66.5,45.74), solid (-5.25,0,5.37) / (83.75,66.5,40.37). Eject outboard at (-58,±44.2,12) and (-58,±44.2,-26).
- **GS_50_Barrels READY** | 3,296 tris | trunnion pivot, bounds (42,-34.3,-29.3) to (235,34.3,29.3), solid (138.5,0,0) / (96.5,34.3,29.3). Four muzzles (235,±24,±19). Recoil along gun-local -X up to 12 cm.

- **GS_40_Yoke READY** | 5,776 tris | drum-top pivot, yaw about Z. Bounds (-134,-134,0) to (134,134,222), solid (0,0,111) / (134,134,111). Trunnion (18,0,144) on yoke.
- **GS_40_Gun READY** | 5,860 tris | trunnion pivot, bounds (-89,-66.5,-22) to (78.5,66.5,76.5), solid (-5.25,0,27.25) / (83.75,66.5,49.25). Eject outboard at (-58,±53.2,-7).
- **GS_40_Barrels READY** | 3,360 tris | trunnion pivot, bounds (56,-49.5,-22.5) to (312,49.5,22.5), solid (184,0,0) / (128,49.5,22.5). Two muzzles (312,±27,0). Recoil along gun-local -X up to 28 cm.

Gun and Barrels share pitch about the trunnion (18,0,344 from drum ground). Muzzles are barrel-local, ejection points gun-local. Use the component boxes for external hits only. Exclude parent/child collision. On the reimported triangles, continuous pitch from -8° to +65° including both recoil limits clears the yoke by ≥0.49 at the journals. Conservative gaps above the base and feet are 11.26 (.50) and 16.75 (40 mm), and 17.72 to the .50 seat. Barrel slides tested against the gun meshes every 0.5 cm. Level heights 427 and 422 respectively. Level before crane travel. On BW3_Plot add 4.6 to all ground placements.

### The neighbours

- **RR_Hull READY** | 13,792 tris | ground-centre pivot, bounds (-750,-400,55) to (750,400,645.5). Assembled chassis including tracks solid (0,0,165) / (750,400,165), cab (465,0,479) / (225,255,149), exhausts (232,±178,488) / (20,20,158). Deck at 330. Both owners have forward turret base (470,0,628), yaw 0, and aft (-558,0,336), yaw 180.
- **RR_Link READY** | 356 tris | pitch-centre pivot, +Z out, +X tangent. Bounds (-16.5,-74,-8.5) to (16.5,74,14.9), solid (0,0,3.2) / (16.5,74,11.7).
- **RR_Wheel READY** | 1,744 tris | axle-centre pivot, Y axis, bounds (-100,-68,-100) to (100,68,100), solid (0,0,0) / (100,68,100). Rolling radius 100.

Drives on Y ±320 each have 76 links at pitch 39. A = (2964 − 220π)/4 = 568.212404. Top straight (-A,236) to (A,236) in X,Z, semicircle radius 110 about (A,126), bottom straight (A,16) to (-A,16), same return bend about (-A,126). Each straight is 1136.424808 long. Six wheels per side at X = A × (2i/5 − 1), i=0..5, Z 126. With the FBX shapes, 16 phases per pitch cleared adjacent shoes and the hull on the mirrored drive layout, minimum sampled ground clearance 0.75. The inner shoe runs 1.5 outside the wheel radius.

- **RR_Turret READY** | 2,032 tris | pivot at either mount centre above, yaw about Z. Bounds (-83,-83.881,0) to (83,83.881,138.5), solid (0,0,69.25) / (83,83.881,69.25).
- **RR_Turret_Gun READY** | 1,524 tris | trunnion (0,0,82) in RR_Turret, pitch about Y. Bounds (-41.5,-28,-18) to (156,28,24.5), solid (57.25,0,3.25) / (98.75,28,21.25). Muzzle (156,0,0), closed feed. Use both turrets on either dressing.

- **RR_Guild READY** | 11,216 tris | hull ground pivot, bounds (-754.66,-406.5,249) to (759,406.5,894.5). Additional solids for stall (-100,0,520) / (284,385,190), poles (-354,±328,752) / (10,10,143), skirt (2,0,290) / (757,407,41). Flags are cloth. Mounts (470,0,628), (-558,0,336).
- **RR_Guild_Lens READY** | 1,024 tris | same pivot and transform as hull, bounds (-754.5,-410.5,300.5) to (685.5,410.5,529.5). Use body collision only, no independent solid. Base colour drives emission.

- **RR_Pirate READY** | 12,960 tris | hull ground pivot, bounds (-752.66,-408.8,10.113) to (926.049,408.8,892.013). Extra solids for plated hold (-98,0,446) / (299,375,116), two blade rows (-122,±324,716) / (341,18,177), stacks (-169,±191,666) / (100,38,146), skirt (-8,0,290) / (745,409,52), scoop (829,0,182) / (98,406,172). Teeth extend 176.05 beyond the common bow. Mounts (470,0,628), (-558,0,336).
- **RR_Pirate_Lens READY** | 1,000 tris | hull ground pivot and transform, bounds (-754.5,-410.5,300.5) to (685.5,410.5,517.516). No separate solid, use body collision and emissive base colour.

- **RR_Wreck READY** | 15,628 tris | ground-centre pivot, bounds (-750,-400,0) to (750,400,567.56), solid (0,0,160) / (750,400,160), collapsed cab (465,0,443.78) / (225,255,123.78), torn hold (-90,0,315) / (345,330,148). One static salvage mesh with broken tracks already included. Replace the entire live assembly.

### Added by Claude while you work (small)
- `GS_Chute`: belts stop 70 cm short of the drum. A short open trough that bridges it. Pivot on the deck at the drum's belt port plane, +X outward: from X -20 (inside the port) to X 72, 60 wide, floor sloping from Z 50 at the outer end down to Z 40 inside, side lips, one bracket foot. Belt top is about Z 50. Under 700 triangles.

- **GS_Chute READY** | 588 tris | deck pivot at the port plane, local +X out. Bounds (-20,-30,0) to (72,30,65). Trough solid (26,0,50) / (46,30,15), bracket (33,0,21) / (15.5,26.5,21). Fit at (180,0,0) yaw 0, (-180,0,0) yaw 180, or (0,±180,0) yaw ±90 from drum centre. The floor is Z = 40 + (X+20) × 10/92, bridging into the belt by 2 cm. Reimported floor probes and drum clearance passed. See GS_Chute_fit.jpg.

The final GS_40_Yoke joins the two half crosshairs on each sight into one continuous wire, removing hidden coincident caps. Same pivots, envelope and travel.

### Gate and final checks

- **R2_Gate v2 READY** | 22,548 tris | unchanged ground-centre pivot, bounds (-400,-3280,0) to (400,3280,1600). Same pier solids (0,±3040,550) / (400,240,550), header (0,0,1350) / (400,3280,250). Both DISTRICT 2 faces now use a 1,606 × 377 px strip in four previously empty cells, up from 377 × 377. The numeral is wider on a yellow field. Reimport verified the geometry, 5600 × 1100 passage and all 67,572 non-sign UV corners unchanged. Refresh the gate FBX and its four maps together. Reviewed at 40 m and 60 m in Blender.

The 18 new GS and RR assets total 106,704 triangles, counting each unique mesh once. Art/Export/<name>/SM_<name>.fbx with one UV set, one material and four 2048² T_<name> maps per mesh. BaseColor is sRGB, Normal, Roughness and Metallic linear, same normal convention as R2. Independent Blender 5.3.1 readback and PNG audit passed, including pivot, unit scale, triangle areas, duplicate triangles, UV bounds, budgets and the RR gun pivot sweep (-8° to +65° in 1° steps). Proxies above are conservative placement data. No Unreal import, live motion, gameplay or engine mip test performed by art.

Review under Art/Renders/ with GS_50_plot.jpg, GS_40_plot.jpg, GS_Chute_fit.jpg, RR_Breakwater.jpg, RR_150m_wide.jpg, RR_150m.jpg, RR_Wreck.jpg, R2_Gate_deck.jpg, R2_Gate_v2_reverse.jpg and R2_Gate_v2_sign.jpg. The BW3 comparison uses a stripped loadout with bare plots.

Rebuild from project root with one background process at a time. Run the following commands with Blender 5.3 on PATH.

```
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/g12_kit.py -- GS_Drum GS_50_Yoke GS_50_Gun GS_50_Barrels GS_40_Yoke GS_40_Gun GS_40_Barrels GS_Chute view50test view40test view50 view40 viewChute view50plot view40plot
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/g12_kit.py -- RR_Hull RR_Wheel RR_Link RR_Turret RR_Turret_Gun RR_Guild RR_Guild_Lens RR_Pirate RR_Pirate_Lens RR_Wreck viewHull viewGuild viewPirate viewWreck viewdistance viewwide viewscale
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/g12_audit.py -- --png
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/g12_gate_check.py -- Gate
```
