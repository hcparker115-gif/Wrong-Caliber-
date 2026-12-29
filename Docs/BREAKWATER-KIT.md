# Breakwater kit, phases 1 to 5: the contract between art and code (Claude, 2026-12-29)

GPT models, Claude codes, both against these numbers. Neither side changes a number without writing it in "Changes" at the bottom.
Look: `Art/Concepts/Breakwater20/phase-01..05.png`, `breakwater20.py`. Style 3 Straight Face. Rules: `Art/MODEL-RULES.md`.

Units cm, Unreal axes as seen in the game: +X bow, +Y starboard (right), Z up from the ground. Pivots as stated, unit scale always. The game never stretches a piece.

## Fixed layout
| What | Where |
|---|---|
| Deck | X ±1200, Y ±800, top Z 420 |
| Outer walk | between the rim and the edge belt, clear 220 wide at the sides, 270 at the ends |
| Edge belt ring, centreline | X ±850, Y ±500, corners radius 50, tread Z 464. 16 straights along each side, 9 across each end |
| Machine floor | inside the ring, X ±800, Y ±455 |
| Control house (City_House, reused) | centre (556, 0) |
| Receiving depot (City_Depot, reused) | centre (-117, 0), its tray mouth at X +43 to +163 |
| Courier pad (City_Pad, reused, turned 90) | hung OUT over the stern at deck level: centre (-1420, 0), 440 along X, 660 along Y. It roofs the garage ramp. The machine floor aft of the depot stays EMPTY for the player's belts |
| Dry garage, under the deck | X -1200 to -600, Y ±300, floor Z 92, clear height 285, open to the stern |
| Garage hatch in the stern walk | centre (-1040, 0), 110 x 110 opening, ladder down its forward side |
| Boarding stair | lands at the stern rim X -1200, centre Y +446, 164 wide |
| Shoe hinges (City_Shoe, reused) | (1200, ±440, 160) |
| Bogies | centres X ±635, Y ±575 |
| Side gun stations | (0, ±735), facing outboard |
| Corner tubs | (±1159, ±759), radius 162 |
| Down guns | (±700, ±800), hung under the rim |

## Track loop (code moves the links)
Stadium: wheel centres at X ±150 from the bogie centre, Z 150. Pitch radius 130. Loop length 1416.8. 28 links, pitch 50.6. Link width 150, sole 20 below the pitch line, so it touches Z 0.

## Pieces
`Art/Export/<Name>/SM_<Name>.fbx` and `T_<Name>_BaseColor/Normal/Roughness/Metallic.png`, same as the City_ kit. `_Surface` = moving tread with its own tiling material, U = cm/100 along travel, V across.

**Batch A, wanted first (new ship)**
- `BW_Hull` pivot city origin. Deck, concrete rim, number board, louvres, garage bay, hatch, floor lights, flush gratings over the intakes. Deck is walkable plate, no loose clutter. No tracks, rails, stairs, ramp.
- `BW_Bogie` pivot (bogie centre, Z 0): fixed frame, arms, guards, up to the hull. `BW_BigWheel` and `BW_SmallWheel` pivot on their axles, axis Y, must look right spinning. State the small wheel positions in "Changes".
- `BW_Link` pivot on the pitch line at link centre, +X travel, +Z outward from the loop. Must hinge visually with its neighbours round the 130 radius.
- `BW_Intake_R` + `_Surface`, `BW_Intake_L` + `_Surface`, pivot city origin: whole fixed intake from the shoe throat, under the ring, up onto the machine floor, a true curve inboard, ending over the depot tray at about (150, ±75, 520). True scale, proper sides and legs. Write its centreline as a list of points so loose rounds can ride on it.
- `BW_Rails_1` pivot city origin: phase 1 rails and shields, both sides and the stern, open at the stair, bow and hatch guarded. `BW_Rails_3`: phase 3, all the way round. `BW_Rails_4`: as 3 with a stair landing and open gate.
- `BW_Station` pivot deck level at gun centre, +X outboard: pedestal for the existing turret, top Z 155 above the deck (sees over 145 high armour), slim enough to walk past. Turret kit sits on it unchanged.
- `BW_PadArm` pivot city origin: brackets and frame carrying the courier pad out over the stern. Underside at Z 345 or higher, no posts to the ground, nothing in the ramp lane.
- `BW_Stair_1` steep narrow ladder stair for phase 1: run 320, width 120. `BW_Ramp_1` short folding ramp, pivot hinge line (-1200, 0, 92), 260 run, 580 wide, exported lying flat pointing to -X so code can fold it.

**Batch B (belts the player lays)**
- `BW_Belt100`, `BW_Belt50`, `BW_BeltLeft`, `BW_BeltRight`, `BW_BeltUp`, each + `_Surface`; `BW_BeltEnd`; `BW_Chute_A`, `BW_Chute_B`. Sizes exactly as in `MEETING-GPT.md` (tread 70 wide at Z 44, turns radius 50, ramp 200 run and 100 rise, chute 50 to 90). Pivot deck level at piece centre; turns and ramp pivot at the entry port.
- `BW_Edge100`, `BW_EdgeTurn` + `_Surface`: the ring lane, tread 56 wide at Z 44, guard lips low enough to see the rounds from the walk. Same ports as the belt, so a player belt can join it.
- `BW_Picker` spans a Belt100, side port at Y ±50; `BW_Picker_Head` (moves up and down, pivot at its carriage), `BW_Picker_Lens`. It must read as "takes ONE kind out of the mix" from 6 m. Blank plate 40 x 12 for the caliber name.
- `BW_Feed` floor chute from the ring to a gun, 160 long, pivot at the ring end, +X outboard. `BW_Feed_Window` the bit where you see the gun's own rounds.

**Batch C (shipments)**
- `BW_Dock` three open cradles beside the courier pad, 300 x 120, with a lever post. `BW_Dock_Lever` pivot at its hinge. `BW_Crate` open shipping crate 90 x 90 x 70 with blank label plate, `BW_Crate_Lid`. `BW_Board` order board on a stand, 180 x 110 blank face for text. `BW_PartBox` the new part arriving, closed crate 160 x 110 x 100 that looks worth opening.

**Batch D (phases 4 and 5)**
- `BW_Ramp_4` wide drop ramp, same pivot, 580 run, 596 wide. `BW_Stair_4` boarding stair (run 596, width 164), `BW_Stair_Gate`. `BW_Plough_L/R` rear ploughs, they must NOT close the lane to the garage. `BW_Reverse_Lamp` + `_Lens`.
- `BW_Tub` corner tub for the 1917 (EmpWater kit reused). `BW_Down_Base`, `BW_Down_Yoke`, `BW_Down_Gun` a gun that hangs under the rim and fires down.

## Design faults to fix while modelling
- Stair crowds the garage ramp: keep 60 clear between them, on the ground too.
- Phase 3, 4 and 5 look alike from ahead. Give each one a change you can see from the bow and from 40 m: phase 3 bright rail line all round, phase 4 something tall at the stern corners, phase 5 tubs that clearly break the outline.
- Machine floor looks bare: conduit, floor hatches, cable trays, drip trays, worn walking lines in the hull texture and low relief (under 4 high).

## Budgets
Hull 90k triangles, 4K texture set allowed. Bogie 25k. Wheels 6k. Link 700. Belt pieces 3k. Others 12k. Everything else 2K textures, small parts 1K.

## Batches
When a batch is exported and checked, add a line here so the code side can import it.

- **A READY** — 16 FBXs including PadArm and both intake surfaces, four maps each. Round trips, budgets, 5-phase walk/garage, moving track coverage and 15 assembled views checked. See Art/Renders/BW_A-sheet.jpg.

- **B READY** — 22 FBXs and four maps per mesh. 54 ring joins, player line, incline, U distances, budgets and round trips passed. Picker label and ports checked in BW_B-detail-line.jpg. See Art/Renders/BW_B-sheet.jpg.

- **C READY** — 6 FBXs and four maps per mesh. Dock 300 × 120, crate 90 × 90 × 70, PartBox 160 × 110 × 100. Round trips, budgets, mounted freight, walk and garage checked. See Art/Renders/BW_C-sheet.jpg and BW_C-detail-ship.jpg.

- **D READY** — 11 FBXs and four maps per mesh. Round trips, budgets, all five assembled phases, 66 cm stair/ramp clearance, walk, garage, track and ring passed. See Art/Renders/BW_D-sheet.jpg. Art/Concepts/Breakwater20/breakwater-kit.blend frames 1–5 and BW-kit-inventory.csv cover all 55 meshes.

- **A hull refresh** — reimport SM_BW_Hull if already imported. Re-exported after the D review to remove 256 collapsed bevel triangles on recessed hatch handles. Same 49,382 triangles, bounds, pivots and maps. All 55 binary FBXs now pass face-area, count, bounds, finite-array and UV checks.

## Changes
- 2026-12-29 Claude, before batch A: courier pad moved out over the stern, new piece BW_PadArm, BW_Station top at 155 (was 100), stair runs fixed (320 and 596). Rails must leave the pad edge open (Y -330 to +330 at the stern) as well as the stair.

- Art A, cm in UE. Small wheels at bogie-local (0,0,72) and (0,0,228), tyre radius 45. Big tyre radius 121.8. All bogies/wheels use yaw 0. Stairs pivot at (-1200,446,420), run toward -X. Ramp rotates down by asin(92 / length) to touch ground. Hatch ladder stowed telescopically on the forward lip to preserve all 285 cm of clearance.
- City_Depot mesh has hopper centre at local X 160, i.e. city X 43, inside X -12..98 and top Z 530. Intake discharge therefore at Z 540 with a short fixed spoon to X 78 over the opening. Ride the tread to X 150 then slide to (78,±75,540) and drop. Right tread centreline below, mirror Y for left, add the round radius along the surface normal. 72 wide.
```
(1200,440,184), (1183.33,439.38,192.25), (1166.67,437.58,200.5), (1150,434.71,208.75), (1133.33,430.89,217),
(1116.67,426.21,225.25), (1100,420.78,233.5), (1083.33,414.71,241.75), (1066.67,408.11,250), (1050,401.08,258.25),
(1033.33,393.73,266.5), (1016.67,386.17,274.75), (1000,378.5,283), (983.33,370.83,291.25), (966.67,363.27,299.5),
(950,355.92,307.75), (933.33,348.89,316), (916.67,342.29,324.25), (900,336.22,332.5), (883.33,330.79,340.75),
(866.67,326.11,349), (850,322.29,357.25), (833.33,319.42,365.5), (816.67,317.62,373.75), (800,317,382),
(780,317,392), (760,317,404), (740,317,422), (640,317,512), (620,317,526),
(600,317,534), (580,317,538), (560,317,540), (375,317,540), (361.28,316.33,540),
(347.69,314.31,540), (334.36,310.97,540), (321.42,306.34,540), (309,300.47,540), (297.22,293.41,540),
(286.18,285.22,540), (276.01,275.99,540), (266.78,265.82,540), (258.59,254.78,540), (251.53,243,540),
(245.66,230.58,540), (241.03,217.64,540), (237.69,204.31,540), (235.67,190.72,540), (235,177,540),
(235,160,540), (234.59,151.67,540), (233.37,143.42,540), (231.34,135.33,540), (228.53,127.47,540),
(224.96,119.93,540), (220.67,112.78,540), (215.71,106.08,540), (210.1,99.9,540), (203.92,94.29,540),
(197.22,89.33,540), (190.07,85.04,540), (182.53,81.47,540), (174.67,78.66,540), (166.58,76.63,540),
(158.33,75.41,540), (150,75,540)
```

- Art B placement, UE cm. EdgeTurn turns RIGHT (+Y). Both player turns start at (0,0,44) relative to entry pivot, end at (50,±50,44), right positive. BeltUp entry (0,0,44), exit (200,0,144). BeltEnd is a 50 long end roller centred on the last half cell. Chute halves centred at +25 and L−25 along the axis, both yaw forward. Picker shares Belt100 origin, head pivot at (0,0,101), travel down 15, lens at (0,0,126), nameplate centres (0,±48,106). Feed_Window uses Feed origin, open inspection channel X 105..149.

- Art C mounting, UE cm. Dock footprint 300 X by 120 Y, pivot floor centre. Crates sit on dock local (−100/0/+100,0,8). Dock_Lever hinge at (0,+55,96), rotate around Y. Crate pivot bottom centre, Crate_Lid at rear hinge (0,−43,70), extends +Y when closed. Board pivot at foot centre, reads from +X, face centre (9,0,151), 180 along Y × 110 tall. PartBox pivot bottom centre. Review layout on City_Pad uses Z 428.

- Art D, UE cm. Ramp_4 and Stair_4 use A pivots. Stair_Gate hinges at (-1200,+356,420), yaw 0 closed (+Y), −90 open along +X. Both Ploughs city origin, yaw 0. Reverse_Lamp and its Lens share deck mount (−948,±751,420), yaw 0. Tub pivot (±1159,±759,420), +X points diagonally outboard. Raised platform clears the continuous Rails_4. EmpWater Mount/Yoke Z +116 relative to tub, Gun/Belt/Barrel +211. Down_Base pivot (±700,±800,420), +X outboard. Down_Yoke yaw pivot relative to base (+102,0,−73), Down_Gun pitch pivot relative to yoke (0,0,−52). Bore along local −Z, muzzle (0,0,−128).

- FBX hand-off notes. All nine moving surfaces use 100 cm per U and V 0..1. Each intake is 1314.879 cm along the sampled tread. EdgeTurn is 78.540 cm, BeltUp 223.607 cm. The scene's optional “Player layout” collection is an example, no fixed plant aft of the depot. The hatch has an open shaft with the ladder nested in its top 42 cm. Deployment and collision are not authored on this static hull.
