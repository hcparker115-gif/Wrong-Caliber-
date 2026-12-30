# Hull 02, act 2 (phases 6 to 10): art and code contract (Claude, 2026-12-29)

Same rules as Docs/BREAKWATER-KIT.md: cm, +X bow, +Y starboard, Z up, pivots as stated, unit scale always, never stretched, same materials and Straight Face look, same export and import route. Read that file first; everything there still holds unless changed here.
The ship must plainly be the same ship: old plates, number and concrete-and-hazard edge stay, the new middle is visibly newer steel with honest welds, and it is a bit funny.

## The idea of the splice
The old hull is cut across the middle. The bow half moves 600 forward, the stern half 600 back, a new 12 m middle goes in, and side sponsons widen the whole deck from 16 to 20 m. Every bow part keeps its shape at +600 X, every stern part at -600 X, so ramp, stair, gate, courier pad, pad arm, ploughs, intakes, scoops, depot and control house are all reused.

## Layout numbers
| Thing | Act 1 | Hull 02 |
|---|---|---|
| Half length, half width | 1200, 800 | 1800, 1000 |
| Deck top Z | 420 | 420 |
| Stern rim, ramp hinge, stair, gate, pad arm, ploughs, pad | X -1200 ... | same art, shifted X -600. Stair stays at Y +446 |
| Garage bay | X -1200..-600, Y +-290, floor Z 92 | X -1800..-1200, same section |
| Hatch | -1040 | -1640 |
| Control house | X 556 | X 1156 |
| Sorting depot | X -117 | X 483 |
| Scoops / intake gratings | shoe pivot X 1200, Y +-440 | X 1800, Y +-440, intake art shifted +600 |
| Edge ring centre lines | X +-850, Y +-500 | X +-1450, Y +-700 |
| Outer walk | outside the ring | same rule, about 300 clear |
| Belt grid | 1 m, centres x = -1150 + 100 i, y = -700 + 100 j | centres x = -1750 + 100 i, y = -900 + 100 j |
| Track units (reuse BW_Bogie, links, wheels) | X +-635, Y +-575 | X -1235, 0, +1235, Y +-775 (six) |
| Corner tubs (reuse BW_Tub) | (+-1159, +-759) | (+-1759, +-959) |
| Guns under the rim (reuse BW_Down_*) | (+-700, +-800) | (+-1300, +-1000), (0, +-1000) |

## Batch E: phase 6, The splice (first, needed soonest)
- `BW2_Hull` pivot city origin. Deck, rim, bay, hatch, gratings, number board, floor lights. The seam at X +-600 and along Y +-800 is visible: thick weld, mismatched plate, one stencil. Deck walkable everywhere, nothing loose on it, flat to 1 cm.
- `BW2_Rails` full rail set with the same gaps as BW_Rails_4 has (stern openings, tub corners), pivot city origin.
- `BW2_Scaffold` stands along the hull during the work, one side, 1200 long, pivot ground centre, inner face at Y 0, outward +Y, top about Z 560. Mirrored by code with a second mesh `BW2_Scaffold_L`.
- `BW2_Section` the new middle as it arrives: a 1200 x 400 slab of deck with ribs and lifting eyes, pivot bottom centre, no more than 500 tall. Four big skiffs carry three of these in.
- `BW2_BigSkiff` + `BW2_BigSkiff_Fan` + `_Lens`: heavy brother of Courier_Skiff, about 900 x 700, open cargo hook in the middle. List the fan and hook positions.

## Batch F: phase 7, Bigger mouth
- `BW2_Intake_M` + `_Surface`: third intake on the centre line, throat at (1800, 0), passing UNDER the control house deck and rising to the depot tray at about (750, 0, 520). It may use an underfloor tunnel with gratings. Write the centreline points like in the first kit.
- `BW2_Nose` heavier bow face that holds three scoops, `BW2_SidePlough_R` / `_L` at the bow corners that push spoil outward.

## Batch G: phase 8, Second lane
- `BW2_Edge2_100` + `_Surface_A` + `_Surface_B`, `BW2_Edge2_Turn` + two surfaces: edge belt with two lanes on the SAME 100 wide cell, lanes at +-22 from the centre, low divider, rounds visible in both.
- `BW2_Lift` + `BW2_Lift_Bucket`: bucket elevator lifting rounds from ring height to a gun platform, 200 tall, footprint within one cell. List the bucket path.

## Batch H: phase 9, Savings account
- `BW2_Silo` on legs, about 260 across, 560 tall, with a window strip that shows the fill, a blank label plate and a chute whose mouth ends exactly over a belt cell centre. `BW2_Silo_Fill` a unit tall column for the window, scaled in Z by code (this one may be scaled).
- `BW2_Pad` bigger courier pad for the same arm, 640 x 860.

## Batch I: phase 10, Finders, keepers
- `BW2_Crane_Rail` (100 long, tiles along X above Y +-700, clear height over deck 420), `BW2_Crane_Bridge` spanning Y, `BW2_Crane_Trolley`, `BW2_Crane_Hook`. Travels X -1300..+100. List pivots.

## Budgets
Hull up to 60k triangles, rails 35k, others as in the first kit. Pieces that repeat stay under 3k. Up to 4 material slots each, 2k maps, reuse existing maps where sensible.

## Checks before a batch is called ready
Round trip of the FBX, bounds, budgets, walk width 90 or more everywhere on the outer walk, ring cells free of hull geometry above deck, track links clear of the hull, hatch and ramp still work with the reused parts mounted at -600. Render bow, stern, walk and a before/after of the splice. Save the assembled scene as Art/Concepts/Breakwater20/hull02-kit.blend so the user can open it.
Write READY lines and measurements under Changes below.

## Changes

- **E READY** — 9 FBXs, four maps each. BW2_Hull 52,683 triangles, BW2_Rails 8,400. Both at city origin. All coordinates below are Unreal cm. Reference deck 420, plate skin 419.3, max hatch detail 420.9. 90 cm circuit checked at Y ±813, stern X −1543 and bow X 1558. Station centres (0,±935,420), reversing lamps (−1548,±951,420). Tub corners have actual rail cutouts. Keep stair and gate Y unchanged. Ramp clears stair by 66.
- Extra **BW2_BlankingPlate** at city origin covers X 744..946, Y ±55 for phase 6 only. Remove when fitting the middle intake. All three intakes and the hatch need openings in collision if using detailed collision.
- BW2_Scaffold (right) and BW2_Scaffold_L each 1200 × 160 × 560. Inner faces Y 0, planks Z 240/461. Allow for down guns extending beyond the rim, e.g. Y ±1150 during refit. BW2_Section 1200 × 400 × 126.9, eye centres (±450,±154,105.2).
- BW2_BigSkiff 897.2 × 701.2 × 208.05, pivot skid base centre. Fans (±326,±228,171), spin on Z. Lens (400.7,0,93.8), +X. Open hook seat (0,0,22), throat opens +X. Delivery vignette is a static layout, rigging belongs to code.

- **F READY** — 5 FBXs. BW2_Nose, both BW2_SidePloughs, BW2_Intake_M and its Surface all use city origin, yaw 0. Add City_Shoe at (1800,0,160), keep both outer shoes. Plough toes clear ground by 8.5. Remove BW2_BlankingPlate.
- Art F path, UE cm. Tread 32 wide to fit between the two existing outlet rollers, 1141.519 long, 100 cm/U. Ride to (750,0,540), slide to (678,0,540), then drop. The hopper lip is Z 530, hence the higher outlet. Centre lane tested through 28 cm above the belt.
```
(1800,0,184), (1740,0,196), (1620,0,224), (1500,0,251), (1380,0,278), (1260,0,305),
(1140,0,332), (1020,0,351), (970,0,360), (946,0,366), (930,0,373), (916,0,384),
(900,0,400), (810,0,506), (794,0,522), (780,0,532), (765,0,538), (750,0,540)
```

- **G READY** — 8 FBXs. Edge2_100 pivot at deck cell centre, Edge2_Turn at entry. Right turn as before. Both surfaces share frame pivot, Z +44, width 39.4 each. A = local Y −22, outside radius 72, turn length 113.097. B = Y +22, inside radius 28, turn length 43.982. Both use 100 cm/U. Right turn exits at (72,50,44) and (28,50,44). 28 straight cells per side, 13 per end. 172 lane joins passed. Keep A outboard. With the wider ring the stern walk centre moves to X −1539.75 to preserve 90 cm past the hatch.
- Lift pivot deck centre. Frame 92 × 99.185 × 200. Bucket pivot on axle, local +X outward, +Z along travel. Circle centres (0,0,44) and (0,0,156), radius 24, axis Y. Rise on X +24 from Z 44 to 156, follow (24 cos θ,0,156 + 24 sin θ) for θ 0..π, descend on X −24, then (24 cos θ,0,44 + 24 sin θ) for θ π..2π. Orient radial +X by θ, with 0 and π on straights. Loop 374.796, 12 buckets at pitch 31.233. Bucket envelope Z 0.97..199.03, tested at 384 positions. Sample loads are separate original ammo meshes in the review scene.

- **H READY** — 3 FBXs. BW2_Silo at foot centre, 263.4 across, height 559.95. Local +X discharge floor ends (200,0,59.4), over a belt at +200. Blank plates at (±125.85,0,348.4), faces 119 × 48. Sight strip on local +Y. Place BW2_Silo_Fill at local (0,129.6,226), same yaw. It is 1 cm high, use Z scale 240 × fraction and hide at zero. Review mounts (450,500,420) yaw 0 and (450,−500,420) yaw 180 keep the crane path clear.
- BW2_Pad 640 X × 860 Y, place (−2120,0,420), **yaw 0**, on the unchanged arm. Top nominal Z 428. The forward starboard side stops at Y 322.5 from X −2226.67 to −1800 for the stair. 204 cm headroom passed at all 24 steps. Review board moved to (−2374,−247,428) and part box to (−1934,−324,428) to clear the landing mark.

- **I READY** — 5 FBXs. BW2_Crane_Rail pivots at the centre of the underside. Place 16 per side at (−1350 + 100 i, ±700, 840), i = 0..15, yaw 0. Each is 100 long, 37 high. Add the extra stationary **BW2_Crane_Stands** once at city origin for the eight supports and end stops. Clear height on the rail centre lines is 420 above deck.
- BW2_Crane_Bridge pivot (X,0,877), travel −1300..100. BW2_Crane_Trolley pivot (X,Y,877), travel Y ±541. BW2_Crane_Hook at (X,Y,902) stowed, pivot at rope entries (±23.1,0,0) relative to their midpoint. Lowest point Z −227.9, load seat near (2,0,−209) local. For lowering, translate hook down and draw two lines from trolley local (±23.1,0,25) to the rope entries. All yaw 0, all unit scale. Unloaded sweep checked at stowed height.

- **Art hand-off** — Art/Concepts/Breakwater20/hull02-kit.blend reopens with all 30 new meshes and 584 referenced image entries resolved. Frames 0–4 show delivery hardware, 5 is the old hull, 6–10 are the refits. See Art/Renders/BW2_Review.jpg and Art/Concepts/Breakwater20/Hull02-kit-inventory.csv for the renders and exact UE bounds. The FBXs have one material each and use the four-map Breakwater convention.
- Blender checks passed on all five refits, including the 90 cm walk, hatch, deployed ramp, garage, ring clearance and six moving link envelopes. The five moving ribbons use U = distance in metres. The only scalable component is Silo_Fill. Engine collision, gameplay motion, crane payloads and shipping rigging remain untested here.
