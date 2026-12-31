# Eighteen guns (Claude, 2026-12-31)

The user, word for word, on your sheets G1 to G6: "honestly just implement all of it". So every letter on every sheet gets built. Your drawings in Art/Concepts/Guns2 are the target: same outline, same moving part, same colour split. Text of each job: Docs/GUNS2-GPT.md.
Finish: the matched kit (Docs/MATCH-GUNS.md): service enamel, worn edges, bare steel at runners, grease at pivots. Uncovered working faces now, not the sealed study heads: a player must see at 15 m which end works. Fictional machines, no real weapon copied, no real brands. A gun shows ONLY its own ammunition, at the feed.
UE cm, +X outboard (where it fires), +Y right, Z up from the deck. Pivot of the foot: deck level, middle of the footprint.

## Two sorts
**Rail guns** stand on the outer walk with the front edge at the rail. Footprint at most 240 deep (X +-120), width as given (Y). The solid rail stands just past X +120 and is 110 high: arms and pods pass OVER it and drop at least 40 clear beyond, so the drop line is at X 215 or more. Deck to street is 420.
**Plot guns** bolt to a 400 x 500 plot: everything that does not turn inside X +-190, Y +-190. They fire from a metre or more behind the rail guns, so the working end sits at Z 230 or higher. Highest point with everything at rest 440 (the crane passes over).
Belt port on the inboard side (-X), centre Z 45, 60 wide, 40 high, for all of them.

| Name | Sort | Width | Parts, each with its own pivot |
|---|---|---|---|
| GN_Sidestep | rail | 400 | _Rail (fixed), _Cart (slides in Y), _Head (turns, tips down), hose as _Hose at rest plus its two end points |
| GN_Overboard | rail | 240 | _Foot, _Arm (turns about Z), _Pod (hangs, goes down on a rope: give the rope point), _Head in the pod |
| GN_Bookends | rail | 400 | _Bridge, _Head_L, _Head_R (each turns and tips) |
| GN_Parallax | rail | 240 | _Foot, _Yoke, _Gun, _Barrel (recoil), _Eyes (two lenses that toe in) |
| GN_Keel | plot, long axis outboard, 480 long allowed | 200 | _Frame (low legs; raise the whole so the muzzle is at Z 230), _Gun (+-9 degrees), _Barrel |
| GN_HighWindow | rail | 240 | _Foot, _Scissor_A, _Scissor_B (the yellow X), _Table (goes up 170), _Gun, _Barrel |
| GN_Bookmark | plot | | _Foot, _Sector (turns), _Tube (tips), _Pointer (the brass arc) |
| GN_Fling | plot | | _Foot (turns), _Spoon (throws), _Weight |
| GN_PlumbLine | plot | | _Frame, _Swing (carries the tube and the brass bob), _Tube |
| GN_SmallChange | plot | | _Foot, _Head, _Wheel_L, _Wheel_R (spin), window with brass counters |
| GN_BaleOut | plot | | _Press, _Ram, _Skip (tips outboard), _Bale (the cube, also lies in the street: under 1.5k triangles, 110 a side) |
| GN_Confetti | plot | | _Foot, _Head, _Fan (spins), _Horn |
| GN_ChalkLight | rail | 240 | _Foot, _Yoke, _Lamp, _Lamp_Lens |
| GN_SlowLane | rail | 300 | _Foot, _Bar (swings and reaches over the rail), _Valve (turns) |
| GN_RollCall | rail | 220 | _Mast, _Horns (turn), _Reel (spins, used twice), _Lamp_Lens |
| GN_SecondHand | plot | | _Foot, _Ring, _Hand (sweeps), _Bob, _Ring_Lens |
| GN_LowTide | plot | | _Foot, _Arm, _Bell (swings), _Clapper, _Bell_Lens |
| GN_Negative | plot | | _Foot, _Yoke, _Camera, _Shutter, _Camera_Lens |

Give for each: bounds, solid boxes, every pivot in its parent's space, travel limits, muzzle or working point, where cases leave, and a clearance sweep through full travel against its own parts (and the rail, for rail guns).
Triangles per whole gun: rail 14k, plot 18k. The one-off finds (last three) 24k. 2k maps for the big part, 1k for the rest, one material slot. Paint masks (T_<name>_Paint.png) as in the matched kit. Lens parts separate.

## Batches: stop after each and report, so that I can fit them into the game while you go on
1. Sidestep, Overboard, Bookends, Parallax, Keel, HighWindow
2. ChalkLight, SlowLane, RollCall, Bookmark, Fling, PlumbLine
3. SmallChange, BaleOut, Confetti, SecondHand, LowTide, Negative

## Work rules
Export to Art/ExportGuns18/<part>/ in the usual six-file layout (SM_<part>.fbx, T_<part>_BaseColor, Normal, Roughness, Metallic, Paint). Write only under Art/ and this file. Not Source/, Content/, Tools/. No Unreal, no game, no downloads, nothing bought, no commits, no deletions, no sound. One background Blender at a time, idle priority, three threads (another one may be running for the finale). Never touch an open Blender window. Use your 3D modelling skill. Look hard at your renders and refine before READY. One contact sheet per batch with a 1.8 m figure and a stretch of rail: Art/Concepts/Guns18/batch<n>.png.

## Changes

### Batch 1 · G1 and G2 · 31 December 2026

[Mounted and inboard contact sheet](../Art/Concepts/Guns18/batch1.png) · [Part bounds, maps and triangles](../Art/Concepts/Guns18/gn1-parts.json) · [Travel samples](../Art/Concepts/Guns18/gn1-fit.json)

Use unit scale and the full **GN_Name_suffix** file names below. Coordinates are Unreal centimetres, +X outboard, +Y right, +Z up. Every root is (0,0,0) at deck level. Each child position is local to the named parent. Apply positive yaw toward +Y, positive pitch upward, zero roll. For a two-axis head, pitch about the yawed local Y. The rail crossing is above the coaming. Keep the space beyond it clear, including below deck on Overboard.

Each box below is **local centre / half extents**, both XYZ, in the named part’s pivot space. These are simplified gameplay blockers. Move them with the part. A ± sign means duplicate the box at both signs, with independent signs on different axes. Use the full measured envelope for neighbour checks. Leave glass, loose cables and small fittings out of walk collision. Keep shots and cases clear of their own carrier.

All six ports face −X. Clear width 60, height 40, centre Z 45. Box the fixed feed housing with two cheeks at (X+16,±33,45)/(16,3,20) and two lips at (X+16,0,22 and 68)/(16,36,3), using the inlet X given per station. Leave the centre open to the belt. The visible rounds are the depicted load only. Sidestep and Bookends have the 9 mm fit, Overboard has the 12 ga fit. The feed samples are part of the fixed mesh. A future caliber changeover would need an alternate inlet depiction. No loose rounds elsewhere on a gun.

#### G1 · Rail clearance

READY GN_Sidestep — 13,408 triangles, rail width 400, 9 mm, inlet (−118,0,45).

- **Pivots and motion.** Rail → Cart (0,d,0), d = −120…+120. Cart → Head (232.8,0,205), yaw ±25°, pitch −78…−8°. Park centred at −8°. Rail → Hose (0,0,0) at rest only. The right-hand service stop is d = +120.
- **Hose.** Fixed tip in Rail (−68,170,94.25), moving tip in Cart (−68,0,124.25). Hide the rigid rest hose when driving the run. Extend each tip 20 vertically, then join the tops by a cubic with controls (−68,170,172) and (−68,d,180) in Rail space. Keep radius ≤8.65. This is a guide for a runtime cable.
- **Working points.** Head exits (172,±12,±12), all along local +X. Centre (172,0,0). Cases leave (64,47,0) toward +Y.
- **Solids.** Rail (12,0,30)/(89,198,30), port X −118. Cart (12,0,92)/(57,53,32), (57,0,148)/(51,23,23), (155,0,187)/(56,24,36). Head (85,0,2)/(53,45,42), (153,0,0)/(20,35,35).

READY GN_Overboard — 13,124 triangles, rail width 240, 12 ga, inlet (−118,0,45).

- **Pivots and motion.** Foot → Arm (0,0,106), yaw ±41°. Arm → Pod (310,0,169−d), payout d = 0…430 straight down, inherit yaw and keep the pod upright. Pod → Head (0,0,−99), pitch −88…−18°. Rest at zero payout and −18°. The pod waits while the cable is running.
- **Line.** Join Arm (310,0,184) to Pod (0,0,0) with a runtime rope, length 15+d. The iron eyes are built in. The proof uses a temporary line. At ±41° the line stays at X ≥233.95. Limit yaw to 41° because 42° leaves only 38.26 cm from the outer face of the test rail to the nearest part of the hanging assembly.
- **Working points.** Head (82,±15,0), along +X. Centre (82,0,0). Cases at (24,46,0) toward +Y. Lowest point about −337, with 83 cm left to the street.
- **Solids.** Foot (0,0,53)/(86,86,53), port X −118. Arm (0,0,49)/(51,51,49), (39,0,127)/(55,28,56), (130,0,196)/(62,24,40), (246,0,228)/(80,31,32). Pod (0,0,−25)/(20,57,19), (0,±55,−77)/(20,6,40). Head (−3,0,0)/(44,46,46), (60,0,0)/(22,36,35).

READY GN_Bookends — 13,584 triangles, rail width 400, 9 mm on both sides, inlet (−118,0,45).

- **Pivots and motion.** Bridge → Head_L (232.8,−130,205) and Head_R (232.8,130,205). Each has independent yaw ±32° and pitch −72…−10°. Rest both at −10°. The two reach envelopes remain separated even at opposing inward stops.
- **Working points.** Each Head (169,y,−13), y = −15, 0 or +15, along +X. Cases leave L (129,−37,−6) toward −Y and R (129,37,−6) toward +Y.
- **Solids.** Bridge (0,0,20)/(36,130,20), (15,±130,60)/(84,68,60), (58,±130,146)/(51,32,24), (155,±130,187)/(56,24,36), port X −118. In each Head (80,0,3)/(43,42,39), (144,0,−10)/(25,35,26).

#### G2 · Long watch

All three use the .50 feed. Rest level, zero yaw, zero recoil. The recoil variable r is positive travel inward along the pitched local −X axis. Muzzle and ejection points stay relative to their moving parents. The orange pair on each feed is protected from paint.

READY GN_Parallax — 12,940 triangles installed including both eye and glass instances, rail width 240, inlet (−118,0,45).

- **Pivots and motion.** Foot → Yoke (0,0,118), yaw ±52°. Yoke → Gun (0,0,102), pitch −12…+25°. Gun → Barrel (201−r,0,0), r = 0…12. Use **two** copies of Eyes under Gun at (0,−39,93.25) and (0,39,93.25). Toe left +0…3° and right −3…0° in yaw. Place one Eyes_Lens under each Eyes at (42,0,0).
- **Working points.** Barrel (118,0,0) along +X. Gun (41,40,0) toward +Y for cases.
- **Solids.** Foot (0,0,59)/(88,88,59), port X −118. Yoke (0,0,14)/(55,64,14) and (0,±54,70)/(30,9,50). Gun (68,0,0)/(132,38,38), (0,0,51)/(23,52,11). Each Eyes (−8,0,0)/(54,28,28). Barrel (64,0,0)/(53,20,20).

READY GN_Keel — 17,528 triangles, 400 × 500 plot, inlet (−188,0,45).

- **Pivots and motion.** Frame → Gun (0,0,295.5), yaw ±9° and pitch −5…+12°. Gun → Barrel (178−r,0,0), r = 0…9. The fixed frame occupies X −189.13…189 and Y ±94. The turning upper body uses the long-axis allowance. Rest length 477.6.
- **Working points.** Barrel (62,0,0) along +X, level Z 295.5. Gun (41,47,0) toward +Y for cases.
- **Solids.** Frame feet (±155,±65,56)/(34,29,56), trusses (0,±65,145)/(175,18,40), bed (0,0,177)/(124,65,11), bearing (0,0,215)/(51,51,32), dock (−138,0,37)/(39,45,37), port X −188. Gun (−24,0,0)/(184,43,38), (−218,0,0)/(19,24,23), (181,0,0)/(25,25,25). Barrel (40,0,0)/(22,16,16).

READY GN_HighWindow — 13,884 triangles, rail width 240, inlet (−118,0,45).

- **Pivots and motion.** u = lift in cm, 0…170. Let h = 32+u and α = asin(h/210) in degrees. Both Scissor_A and Scissor_B are children of Foot at (0,0,80+h/2). Apply pitch +α on A and −α on B. Never scale the arms. The rollers slide along X at ±√(105²−(h/2)²). Foot → Table (0,0,112+u), no rotation. Table → Gun (0,0,111), yaw ±35°, pitch −15…+18°. Gun → Barrel (198−r,0,0), r = 0…15.
- **Working points.** Barrel (102,0,0) along +X, centred inside the open petals. The guards reach X 121 in Barrel space. Cases at Gun (41,40,0) toward +Y. Lower fully for travel under the crane. Maximum Z with full lift and elevation is about 518, above the 440 travel limit. Rest at u = 0 is 276.2.
- **Solids.** Foot (0,0,33)/(89,89,33), guides (0,±76,79)/(119,6,15), port X −118. Scissor_A (0,±49,0)/(116,8,12), Scissor_B (0,±27,0)/(116,8,12). Table (0,0,20)/(117,76,7), (0,±76,0)/(119,6,14), (0,0,41)/(44,44,15). Gun (68,0,0)/(132,39,39), (0,0,42)/(46,34,9). Barrel (34,0,0)/(18,15,15), (84,0,0)/(37,34,36).

#### Measured bounds and clearance

Minimum → maximum in root space, rounded out to centimetres. The sweeps include the overhanging equipment. Keep neighbouring guns and the truck out of those volumes. The bounds are sampled envelopes, so allow extra space around them.

| Station | Parked | Sweep | Poses | Exit rays |
|---|---|---|---:|---:|
| Sidestep | (-120,-198,0) → (407,198,253) | (-120,-198,0) → (408,198,253) | 1696 | 6784 |
| Overboard | (-120,-86,0) → (393,86,367) | (-120,-277,-337) → (393,277,367) | 2842 | 5684 |
| Bookends | (-120,-198,0) → (399,198,238) | (-120,-241,0) → (400,241,238) | 1057 | 6342 |
| Parallax | (-120,-88,0) → (320,88,342) | (-120,-261,0) → (320,261,370) | 1594 | 1594 |
| Keel | (-237,-94,0) → (241,94,335) | (-238,-94,0) → (241,94,360) | 152 | 152 |
| HighWindow | (-120,-89,0) → (319,89,277) | (-120,-198,0) → (321,198,518) | 1265 | 1265 |

Reimported 26 FBXs, all single-slot UV0 with a local zero origin, and checked 130 matching maps. The Parallax count includes both eyes and both lenses. Total 84,468. No external load or temporary proof rig is included.

The imported triangles passed 8,606 poses without cross-part intersections. Checked opposing Bookends by the reach of each head as well as mirrored poses. Tested angular grids up to 2° apart with end stops, translations and recoil every centimetre, and toe every 0.25°. The 21,821 exit rays clear the station and its rail. Rail test volume X 120…136, all Y, Z 0…110. Closest inward X of the moving drop groups was 201.76, 178.45, 211.80 for Sidestep, Overboard and Bookends respectively. Overboard therefore retains 42.45 cm beyond the outer face. The closest piece to the rail at rest is HighWindow’s guide, ending at X 119.

This is a sampled single-station fit check. It excludes neighbouring stations, the moving crane, crew, truck and in-game rope simulation. The rigid hose was tested at rest and the separate cable guide checked along all 241 carriage positions. The contact sheet uses the same imported FBXs, a 1.8 m masked worker and a 110 cm rail.


### Batch 2 · G5 and G3 · 31 December 2026

[Mounted and inboard contact sheet](../Art/Concepts/Guns18/batch2.png) · [Per-part local bounds, texture sizes and triangles](../Art/Concepts/Guns18/gn2-parts.json) · [Clearance samples](../Art/Concepts/Guns18/gn2-fit.json)

Same UE centimetres and attachment convention as batch 1. The root pivot is always (0,0,0). Positions after an arrow belong to the parent. Apply yaw about Z toward +Y and pitch about local Y lifting +X. Solids are **local centre / half extents**, moving with their named part. Duplicate ± entries. Ignore glass, pointers, lines and trim for walking collision. Keep the entire travel envelope free around a mount.

All inlets face −X with a 60 × 40 opening at Z 45. At port X = q add cheeks (q+18,±33,45)/(18,3,20) and lips (q+18,0,22 and 68)/(18,36,3) to the root. The three rail stations use service inserts. They eject no cases. The three plot mounts show 40 mm only at the inlet. Return empties through the same dock at (q,0,54), along −X, with Fling centred before transfer. Flexible lines in the proofs are temporary. Draw them at runtime with the radii below.

#### G5 · Crowd service

READY GN_ChalkLight — 10,824 triangles, rail width 240, chalk, inlet (−118,0,45).

- **Pivots and motion.** Foot → Yoke (45,0,130), yaw ±80°. Yoke → Lamp (177,0,143), pitch −106…+28°. Lamp → Lamp_Lens (66,0,0), rigid. Park both axes at 0°. Give only Lamp_Lens the light material.
- **Working point.** Lamp (74,0,0), along local +X. At yaw zero the axis crosses X 170 at deck height near −101° pitch. Use the downward sight limit below so a low beam cannot hit the rail. For pitch p < 0 and yaw y in degrees, allow only `45 + (177 + 273 / tan(−p)) × cos(y) ≥ 139`. At −106° use about ±17°. The lamp can pitch past vertical. Do not clamp at −90°.
- **Lead.** Yoke (−11,57,34) to Lamp (−72,40,−29), radius 3.5. Feed slack from the yoke and route around the back of the slide box. The yaw joint has a slip ring.
- **Solids.** Foot (14,0,34)/(98,101,34), (45,0,99)/(54,54,31). Yoke (0,0,14)/(36,94,14), (62,±87,45)/(62,10,28), (154,±87,113)/(40,11,47). Lamp (4,0,0)/(66,64,64), (−83,0,0)/(32,43,41), (85,0,57)/(25,46,13).

READY GN_SlowLane — 11,168 triangles, rail width 300, soap, inlet (−118,0,45).

- **Pivots and motion.** Foot → Bar (82,0,162), yaw ±9°, park centred. Foot → Valve (71,130,100), turn about Y, 0…360° from shut to open. The restricted yaw keeps the inner spray outside the rail at both stops. The nozzles set the depression.
- **Working points.** Two rows in Bar space. Use y = −84 to +84 every 14. Inner row starts at (156,y,20), direction normalize(−0.416 + 0.00115 × |y|,0,−1). Outer row starts at (197,y,20), direction normalize(0.145,0,−1). Move each origin 22 along its direction to clear the tip. The neutral centre jets cross deck height at X 162.3 and 305.4. These are the initial directions for the effect. Let the inner stream fall vertically once it reaches the hull-side edge at X 160.
- **Hose.** Foot (20,−53,174.6) to Bar (−30.6,0,24), radius 4.4. Start vertically, loop above the tanks and enter the back of the pump along local +X.
- **Solids.** Foot (12,0,33)/(96,132,33), (−24,±54,115)/(80,47,47), (82,0,112)/(30,30,46). Bar (43,0,24)/(70,24,22), (151,±99,23)/(54,9,9), (104,0,23)/(8,99,8), (156,0,13)/(12,99,16), (197,0,13)/(9,99,16). Valve (0,4,0)/(35,9,35).

READY GN_RollCall — 10,968 triangles including both reels, rail width 220, tape, inlet (−118,0,45).

- **Pivots and motion.** Mast → Horns (0,0,275), continuous 360° yaw. Instance Reel twice directly under Mast at (−22,77,166) and (24,77,166). Spin each on its local Y axle, varying the speeds with spool fill and reversing on rewind. Mast → Lamp_Lens (64,49,169), rigid amber reading lamp. Park yaw and reel phases at 0°.
- **Working points.** Use Horns (18,0,85) plus 130 along normalized (1,0,0.03) for the red bell. Cream bells start at (−17,0,88) and (0,16,26). Advance 90 along normalized (−1,0.27,0.13) and 86 along normalized (0.17,1,0.095) respectively. Use the red bell for targeting.
- **Lead.** Mast (−58.4,49,168) to Mast (−43.4,0,254), radius 3. Bow toward −X. Power crosses inside the slip ring so the lead never winds round the shaft.
- **Solids.** Mast (2,0,24)/(87,84,24), (0,0,98)/(68,60,50), (0,0,208)/(45,42,63), (4,55,151)/(61,19,49). Each Reel (0,7,0)/(21,7,21). Horns (0,0,55)/(30,25,54), (85,0,86)/(63,43,44), (−62,13,94)/(44,30,30), (10,57,31)/(27,45,27).

#### G3 · Over the roofs

READY GN_Bookmark — 11,196 triangles, plot, 40 mm, inlet (−187,0,45).

- **Pivots and motion.** Foot → Sector (0,0,99), yaw ±65°. Sector → Tube (0,0,161), pitch +42…+76°. Sector → Pointer (0,117,161), copy Tube pitch exactly. Its rearward index sweeps the engraved quadrant. Park yaw 0°, pitch +42°. Return to park to clear the crane.
- **Working point.** Tube (214,0,0), local +X. The side locker and toothed scale yaw with Sector.
- **Solids.** Foot (0,0,38)/(152,130,38), (0,0,88)/(124,124,11). Sector (0,0,10)/(110,110,10), (−5,±67,87)/(63,13,72), (92,0,72)/(32,114,54), (−120,91,158)/(38,13,100), (−61,91,53)/(65,13,38). Tube (−10,0,0)/(49,43,41), (126,0,0)/(87,38,38).

READY GN_Fling — 10,008 triangles, plot, 40 mm, inlet (−187,0,45).

- **Pivots and motion.** Foot yaws ±24° at deck centre. Foot → Spoon (−48,0,158), pitch +19…+68°. Spoon → Weight (−91,0,0), counter-pitch by minus the full Spoon angle so the weight stays level. Park yaw 0°, pitch +19°, weight −19°. Reload only in this pose. Sweep up fast, trigger once while crossing the chosen release angle +38…+68°, then winch down slowly. The high arc needs crane clearance.
- **Working point.** Spoon (315,0,0) inside the bowl. Spawn there and take the trajectory from the game’s arc preview. The open cup normal is local (0.32557,0,0.94552).
- **Winch fall.** Foot (141,0,129) at the guide roller to Spoon (188,0,−27) in the ring, radius 2. Pay out on the throw. Pull taut for the slow return.
- **Solids.** Foot (0,0,14)/(175,117,14), (0,0,5)/(150,150,5), (18,±67,78)/(106,19,51), (−48,±67,150)/(32,23,39), (51,±84,78)/(51,18,50), (112,0,77)/(32,51,32). Spoon (99,0,0)/(152,22,23), (−69,±37,0)/(34,6,18), (315,0,0)/(78,80,44). Weight (0,0,0)/(33,30,33).

READY GN_PlumbLine — 10,788 triangles, plot, 40 mm, inlet (−187,0,45).

- **Pivots and motion.** Frame → Swing (0,0,378), roll ±26° about X. In UE positive roll moves the hanging bob toward −Y. Swing → Tube (122,0,−111), fixed pitch +40° about local Y, inheriting the full roll. Park the swing vertical. The bob, hanging locker and trunnions travel together. Aim across the street by choosing the release phase.
- **Working point.** Tube (103,0,0), local +X. At neutral the outlet sits near (201,0,333). Bob centre in Swing (65,0,−232). Supply runs inside the left pier and bridge.
- **Solids.** Frame (0,±159,18)/(68,31,18), (0,±159,96)/(50,26,63), (0,±159,271)/(33,22,113), (0,0,378)/(32,184,25), (−135,0,38)/(26,40,38), (−135,−80,45)/(14,80,14), (−66,−162,45)/(66,14,14). Swing (65,0,−116)/(9,9,109), (65,0,−127)/(38,45,38), (65,0,−232)/(34,34,33). Tube (47,0,0)/(55,21,21).

#### Batch 2 · Reimport and clearance

Bounds below are root-space minima → maxima rounded outward to whole centimetres. Parked heights fit the 440 cm crane limit. Bookmark and Fling exceed it during use. Interlock both with the travelling crane. The widest sweep is ChalkLight’s far end. Reserve adjacent space or limit yaw when another station is occupied.

| Station | Parked box | Sampled operating box | Poses | Exit rays |
|---|---|---|---:|---:|
| ChalkLight | (-120,-111,0) → (334,111,362) | (-120,-306,0) → (355,306,392) | 9816 | 9816 |
| SlowLane | (-120,-132,0) → (289,150,232) | (-120,-137,0) → (300,150,232) | 380 | 9880 |
| RollCall | (-120,-84,0) → (149,105,412) | (-155,-155,0) → (155,155,412) | 722 | 2166 |
| Bookmark | (-189,-130,0) → (188,131,435) | (-193,-176,0) → (188,193,478) | 2311 | 2311 |
| Fling | (-189,-150,0) → (331,150,292) | (-202,-183,0) → (331,183,532) | 1251 | 1251 |
| PlumbLine | (-189,-190,0) → (215,190,433) | (-189,-190,0) → (215,190,433) | 54 | 54 |

Blender reimported 21 FBXs with one slot, UV0 and zero local origin each. Checked 105 maps, including paint channel exclusivity and both unpainted lenses. The six assembled mounts total 64,952 triangles including the second reel.

The 14,534 sampled poses had no triangle intersections between separate rigid parts. Tested the yaw and pitch combinations at intervals of at most 2° and 1° respectively, including end stops. Checked PlumbLine roll, the handwheel and both reel angles at 1° intervals. The separated reel axles are 46 cm apart with 21 cm reel radii. They cannot touch even at unrelated phases. The rail test used X 120…136, all Y, Z 0…110. Minimum conservative separations were 1 cm on ChalkLight, 8 cm on SlowLane and 31 cm on RollCall.

All 25,478 working rays cleared the reimported station. Checked the light’s downward centre ray against the deck limit. SlowLane tip origins remain past X 215 and the nearest inner jet crosses deck height at X 161.3. The plot working points stay above Z 230. Fling’s ray measures the clear path out of the bowl. These checks cover one station at a time. They exclude neighbour placement, flexible-line simulation, crew, projectile flight, spread, and crane movement in the game.


### Batch 3 · G4 and G6 · 31 December 2026

[Mounted and inboard contact sheet](../Art/Concepts/Guns18/batch3.png) · [Part bounds, map sizes and triangles](../Art/Concepts/Guns18/gn3-parts.json) · [Clearance samples](../Art/Concepts/Guns18/gn3-fit.json)

These are plot mounts. Use centimetres, root (0,0,0) on deck, +X outboard, +Y right and Z up. Positions after an arrow belong to the parent. Apply yaw toward +Y about Z, pitch lifting +X about local Y and UE roll taking +Y down about local X. Park all channels at zero. All rotations below are degrees. Attach each mesh at unit scale with zero additional rotation. Solids are **local centre / half extents**, parented to the named part. Duplicate ± entries. Keep trim, leads and lit surfaces out of walk collision.

Every belt port faces −X at (−187,0,45), clear width 60 and height 40. Add root cheeks (−169,±33,45)/(18,3,20) and lips (−169,0,22 and 68)/(18,38,3) at each dock. The belt only displays the local service stock. No live cartridges or case outlets on these six. Scrapped brass is spent once. The last three mounts each circulate one dark charge ring with an ivory seam. Return it through the dock toward −X. Only the named **_Lens** mesh takes the charge emissive. The three lenses have black paint masks. The contact sheet shows temporary wiring and suspension chain. No flexible line is baked into an FBX.

#### G4 · Wrong Caliber

READY GN_SmallChange — 17,948 triangles, plot, pressed brass counters.

- **Pivots and motion.** Foot → Head (0,0,323), yaw ±55°, pitch −40…+12° about the yawed Y axis. Head → Wheel_L (0,−48,0) and Wheel_R (0,48,0). Spin on their individual local Y axles through 360°. The proof uses equal and opposite pitch phases. Both have a marked rim. The coin window is on the +Y cheek.
- **Working point.** Head (122,0,0), along local +X through the centre of the brass trough. Keep the terminal clear of the climber rail. The counter feed comes through the centre bearing.
- **Solids.** Foot (0,0,39)/(152,129,39), (0,0,127)/(117,117,49), (0,0,192)/(78,78,19). Head (−100,0,0)/(15,92,67), (0,±90,0)/(48,14,70), (−85,108,4)/(46,25,46), (0,0,−91)/(40,83,6), (52,0,−7)/(70,13,8). Each wheel (0,0,0)/(84,30,84).

READY GN_BaleOut — 12,724 triangles including the separate 1,284-triangle Bale, plot, pressed scrap.

- **Pivots and motion.** Press → Ram (−53,0,298−d), stroke d = 0…110 downward. Press → Skip (158,0,180), pitch 0…−58°. Skip → Bale (−63,0,72), inherit tilt. Compress, retract the ram, then tip. The root stays fixed. The pivot of the loose Bale is at its centre, with all six faces detailed. Put it at street Z +55 when upright.
- **Working point and release.** The loaded centre starts at (95,0,252) in Press. At −58° the centre is near (185.7,0,271.6). Move the cube straight out along **Press +X**, retaining the tilt for the first 200 cm. Hand off to street physics once clear of the deck edge. Sliding along the inclined Skip axis instead would aim the cube into the rail. The operating envelope below includes the retained cube through the tip. Reserve the discharge lane separately.
- **Solids.** Press (−60,0,70)/(94,118,70), (−60,±96,236)/(91,20,102), (−132,0,242)/(17,81,101), (−57,0,340)/(81,93,14), (−58,0,395)/(111,116,42), (99,±93,105)/(74,14,78). Ram (0,0,−5)/(68,76,29). Skip (−60,0,8)/(75,72,8), (−60,±66,36)/(74,5,32), (−129,0,38)/(5,61,29). Bale (0,0,0)/(55,55,55).

READY GN_Confetti — 14,636 triangles, plot, inert brass flakes.

- **Pivots and motion.** Foot → Head (0,0,173), yaw ±45°. Head → Fan (−77,0,139), continuous roll around X. Head → Horn (84,0,139), rigid. The curved throat and the wide mouth set the spread. The exposed impeller is on the inboard side. The cage on +Y protects the flake supply.
- **Working points.** Horn (144,y,−76), y = −104, 0, +104. Start along normalized (0.848048,0,−0.529919), giving a 32° downward centreline. Steer the flake effect after the mouth for different distances. The return pipe is fixed to Head at both ends.
- **Solids.** Foot (0,0,39)/(152,124,39), (0,0,126)/(112,112,47). Head (0,0,10)/(101,101,9), (−4,±48,53)/(58,9,37), (−8,0,139)/(64,93,91), (−106,129,140)/(42,43,72). Fan (0,0,0)/(17,81,81). Horn (24,0,−7)/(26,57,55), (91,0,−41)/(44,94,43), (139,0,−72)/(21,136,28).

#### G6 · The last find

The three relics share a foundation. Include Foot (0,0,38)/(152,136,38) and (0,0,97)/(108,108,21) plus the common port. For LowTide extend the upper block to (0,0,101)/(108,108,25). The deck sockets and return ring are fixed. The caller provides the charged state and emissive fade.

READY GN_SecondHand — 23,284 triangles, unique dial, plot.

- **Pivots and motion.** Foot → Ring (0,0,286), yaw ±45°. Ring → Hand (65,0,0), continuous 360° roll about local X. At zero the long tip points along +Y. Start at −90° roll for twelve o’clock if desired. Ring → Bob (−49,0,0), independent roll ±9° about X. The alternating captive links move with Bob. Ring → Ring_Lens (0,0,0), rigid. Light the inner glass tracks and hour inlays pale turquoise.
- **Working points.** Hand (20,0,0) along +X for the time field. Needle tip in Hand (0,139,0). Pendulum centre in Bob (0,0,−73). Recessed feed through the turntable. The hand sweeps in front of the dial and the bob hangs behind the bearing bridge.
- **Solids.** Ring (0,0,−157)/(99,99,9), (0,±83,−97)/(45,23,62), (0,±116,−127)/(47,22,34). Approximate the broken dial with arc boxes in Ring space. For each interval 14…81°, 104…196°, 206…356° divide into equal segments of at most 15°. At midpoint a use (0,118 cos a,118 sin a)/(25,29,17), UE roll −a. Hand (0,29.5,0)/(5,109.5,12). Bob (0,0,−73)/(19,19,19).

READY GN_LowTide — 20,252 triangles, unique bell, plot.

- **Pivots and motion.** Foot → Arm (0,0,127), yaw ±38°. Arm → Bell (180,0,230), pitch b = −24…+24°. Bell → Clapper (0,0,−38), relative pitch −1.75b. This leaves the tongue swinging oppositely at −0.75b in Arm space, up to 18°. Bell → Bell_Lens (0,0,0), rigid. All four barred windows share one amber glass mesh.
- **Working points.** Mouth centre in Bell (0,0,−126). Use (0,50,−126) along local −Z for a clear effect origin beside the tongue. The tested centre plane stays at Z ≥231. The tilted lip and clapper extend below that plane.
- **Suspension.** Two runtime chains, same sign at each end. Arm (252,±36,248) to Bell (60,±58,−77.7). Use radius 2.8 for a simple line or 1.7 rod radius and 8 cm link spacing. Feed the changing length through the upper sheaves. The proof bows the midpoint approximately (5,±7,0) in Arm space.
- **Solids.** Arm (0,0,11)/(96,96,10), (−34,0,132)/(43,48,112), (37,0,244)/(79,46,23), (54,0,277)/(207,34,19), (−132,0,182)/(34,38,44). Bell (0,0,−34)/(57,57,30), (0,0,−76)/(79,79,21), (0,0,−111)/(106,106,15). Clapper (0,0,−98)/(14,14,25). Ignore the shell blocker for the internal clapper.

READY GN_Negative — 21,668 triangles, unique camera, plot.

- **Pivots and motion.** Foot → Yoke (0,0,119), yaw ±58°. Yoke → Camera (0,0,213), pitch −32…+18°. Camera → Shutter (108+4t,0,0), roll 45t° around local X, t = 0…1. Reverse both channels on reset. The eight leaves form one rigid moving carrier. Camera → Camera_Lens (100,0,0), rigid. Scale emission by the lens colour to preserve the dark glass around the blue-white centre.
- **Working point.** Camera (127,0,0), along local +X through the aperture. The dark slide and return stay beneath the bellows. The rear cabinets rotate with Yoke.
- **Leads.** Two runtime leads of radius 3.4, same sign at each end. Yoke (−140,±147,184) to Camera (−112,±76.2,33). Route over Yoke (−140,±145,237) and Camera (−117,±102,49) to clear the rear stays.
- **Solids.** Yoke (0,0,11)/(106,106,11), (−43,0,35)/(116,118,15), (0,±122,125)/(36,12,91), (−158,±135,85)/(40,39,60). Camera (−11,0,0)/(105,74,74), (−115,0,0)/(14,65,65), (107,0,0)/(17,90,90), (123,±99,0)/(25,5,67). Shutter (0,0,0)/(3,65,65).

#### Batch 3 · Reimport and clearance

Root-space XYZ minima and maxima rounded outwards to centimetres. The working column measures the lowest tested emission point, or the retained cube centre for BaleOut. All fixed meshes fit ±190 in X and Y. Rotating parts need the operating box. Negative’s moving dynamo covers extend back to X −202 even at park. All six fit below 440 at rest. **Park SmallChange and Negative before moving the crane** as they reach 441.3 and 460.3 respectively.

| Station | Parked box | Sampled operating box | Min working Z | Poses | Exit rays |
|---|---|---|---:|---:|---:|
| SmallChange | (-189,-134,0) → (152,136,435) | (-189,-150,0) → (152,188,442) | 244.58 | 3382 | 3382 |
| BaleOut | (-189,-138,0) → (184,138,437) | (-189,-138,0) → (261,138,437) | 252 | 430 | 430 |
| Confetti | (-189,-140,0) → (244,173,411) | (-211,-269,0) → (280,269,411) | 236 | 408 | 1224 |
| SecondHand | (-189,-149,0) → (152,148,430) | (-189,-150,0) → (152,156,430) | 286 | 1254 | 1254 |
| LowTide | (-189,-142,0) → (290,142,438) | (-189,-248,0) → (330,248,438) | 231 | 1912 | 1912 |
| Negative | (-202,-177,0) → (152,177,422) | (-260,-260,0) → (195,260,461) | 264.7 | 3056 | 3056 |

Blender reimported 27 FBXs with one material slot, UV0, local zero origin and matching bounds. Checked all 135 maps for dimensions, normal orientation and paint-channel separation as applicable. The six mounts total 110,512 triangles, including one cube. Each is below its group limit.

The final pass checked 10,442 poses and 11,258 exit rays with no intersections between separately moving meshes or blocked exits. Yaw samples were at most 2° apart with the end stops included. Pitch and spin channels used 1° steps. The shutter travels 4 cm over its 45° stroke. Independent spins were checked in their parent space. The ram and cube discharge were sampled every centimetre. At full tip, moving the cube 200 along Press +X puts its bounds at (311.21,−55,197.12) → (460.14,55,346.04). Its underside stays 87.12 cm above a 110 cm rail through the horizontal release.

These are individual station checks on imported triangles. The short exit probes on BaleOut and LowTide check the first 25 and 60 cm respectively. The other probes run 10 m. They do not simulate crane travel, neighbouring stations, player clearance, chain or wire dynamics, or the subsequent trajectory and landing. Set the cube’s release distance from the actual rail position if the plot is farther inboard.

