# Hull 03, act 3 (phase 11, Outriggers): art and code contract (Claude, 2026-12-30)

Everything in Docs/BREAKWATER-KIT.md and Docs/HULL02-KIT.md still holds (Unreal cm, +X bow, +Y starboard, Z up, city origin pivots, unit scale, four-map materials, same FBX export and round trip route) unless changed here. Read both, then Art/Blender/bw_kit_k.py for the crane as it is today. Look at Art/Concepts/Breakwater20 for how phase 11 looked when the user liked it.
It must plainly be the same ship: Hull 02 stays whole in the middle with its number, old plates and hazard edge. What is new is wider, heavier, concrete-flanked, and was obviously somebody's sea wall last week. Dry, a bit funny, grubby realism.

## User's rules for every deck (binding)
- The edge belt belongs to the player: it can be removed and laid again. NO edge belt, bed, trough or bracket in the hull mesh. Bare flat deck in the ring lane.
- Every fence, plate and tub you draw is solid in game. So: no fence with a gap a person could seem to fit through, none that is only decoration, no holes in the floor. List every rail run, plate and tub as a box or a line with height and thickness, so collision matches the art exactly.
- NO stairs. Only ladders, which fold away when nobody is on them.
- No belts that look stretched. No giant monsters, no soldiers, nothing bought.

## The idea
Hull 02 is not cut lengthwise. Two outriggers, 600 wide, are bolted along its sides. It gets a new 600 long slab before the bow group and another behind it, so every bow part moves +600 X again and every stern part -600 X. The old outer walks become the inside of the ship: a strip each side for buildings lifted aboard by the crane.

## Layout numbers
| Thing | Hull 02 | Hull 03 |
|---|---|---|
| Half length, half width | 1800, 1000 | **2400, 1600** (32 m, not 33: keeps every laid belt on the grid) |
| Deck top Z | 420 | 420 |
| Bow group: house, depot, scoops, intakes, nose, side ploughs | X | X +600. Nose and side ploughs may need wider replacements |
| Stern group: ramp, gate, garage, hatch, pad arm, pad, rear ploughs | X | X -600. Boarding is a folding ladder |
| Edge ring centre lines (left bare) | X +-1450, Y +-700 | X +-2050, Y +-1300 |
| Outer walk | about 300 outside the ring line | same |
| Belt grid | x = -1750 + 100 i, y = -900 + 100 j | x = -2350 + 100 i, y = -1500 + 100 j |
| Building strips | none | Y +-(750..1250), X -1900..+1300, flat, clear, load bearing look |
| Corner tubs (reuse BW_Tub) | (+-1759, +-959) | (+-2359, +-1559) |
| Guns under the rim (reuse BW_Down_*) | | (+-1900, +-1600), (+-650, +-1600) |
| Crane legs | y +-757, x -1350 + 500 i | same line and rhythm, continued so travel becomes X -1900..+700. The legs now stand inside the ship |
| Crane reach | Y +-1800 | Y +-2400, so it still picks up from the street |

## Batch L, first and needed soonest
- `BW3_Hull`: deck, rim, garage bay, hatch, gratings, number board, floor lights. Visible heavy weld along Y +-1000 and at the two new slabs. Deck flat to 1 cm. Openings where Hull 02 has them, moved with their groups.
- `BW3_Rails`: whole rail set, with openings only at the tubs, stern gate, pad arm and gun stations that need them.
- `BW3_Flank_R`, `BW3_Flank_L`: concrete cheek plates over the long tracks, reaching no lower than Z 60. Old harbour paint, rebar where it was broken off, one tide mark that makes no sense inland.
- `BW3_Crawler`: one long side crawler frame, about 3,600 long, pivot at its ground centre, for Y about +-1330. Reuse the existing links and wheels. Give the closed link path as points, link pitch, and every wheel position and radius so code can turn them. Hull 02's six units stay where they are, moved if the groups move them.
- `BW3_Nose`, and side ploughs if the old ones no longer cover the width: the ship must clear a lane as wide as its new tracks.

## Batch M, the refit itself
- `BW3_Outrigger`: half of one side as delivered, 2400 x 600, lifting eyes listed, folded flat for the flight if that looks better. Four BW2_BigSkiffs carry them.
- `BW3_Scaffold`, `_L` only if BW2_Scaffold cannot be repeated.
- `BW3_Plot`: a low deck frame, 420 x 420, max 6 high, four twist locks at the corners, painted plot number. It shows where a lifted building stands on the strips.

## Batch N, the crane reaches further
- `BW3_Crane_Boom_Tip`: an inner section sliding out of the present boom, so the reach is 2400 with believable overlap. State its travel. The present head and hook move to its end.
- More jack legs if the present mesh is a fixed set, as single-leg pieces code can repeat.

## Budgets
Hull 80k triangles, rails 45k, crawler 25k without links, flanks 12k each, repeated pieces under 3k. Four 2k maps each, share maps where sensible.

## Checks before READY
FBX round trip, bounds and budgets; walk of 90 clear all the way round outside the ring; ring lane and strips free of anything above the deck; link envelope clear of hull, flanks and ground; ramp, hatch and garage work at their new places; boom tip clears the rails and tubs with the crane jacked up; renders of bow, stern, side, walk, one strip with FK_Kiosk and FK_Gunsmith standing on it, and before/after. Save the assembly as Art/Concepts/Breakwater20/hull03-kit.blend with each part named, for the user to walk around in. Look at your own renders and fix what looks cheap before writing READY.

## Work rules
Only write under Art/ and this file. Do not touch Source/, Content/, Tools/ or Docs of other kits. Do not start Unreal or the game. One Blender at a time, in background mode, and never close a Blender window that is open. Do not commit. No sound.
Write READY lines with exact measurements under Changes, batch by batch, so code can start on L while M and N are being made. If a number above cannot work, choose the nearest one that does and say so there.

## Changes

- **L READY** — Eight FBXs and four 2048 maps each. In UE cm, unit scale, yaw 0, city origin for BW3_Hull, BW3_Rails, BW3_Flank_R/L, BW3_Nose and BW3_SidePlough_R/L. Replace both old bow ploughs. Toes Z 8.5, overall sweep to Y ±1616, beyond the outer links at ±1405. Flank inner limit |Y| 1452.3, bottom Z 119.83. No fixed ring parts.
- Deck X ±2400, Y ±1600, Z 420, plate skin 419.3, hatch paint max 420.9. Main joints X ±1200 and Y ±1000. Keep the whole ring removable at X ±2050, Y ±1300. For BW2_Edge2 use 40 straight cells along each side and 25 across each end, four unchanged turns. The 90 cm walk centre follows Y ±1400, X −2140/+2158. Fit BW_Station at (0,±1523,420), no rail break required. Reverse lamps (−2148,±1532,420). Down bases at (±650 and ±1900,±1600,420), yaw ±90 outboard, yoke and gun offsets per kit D.
- Translate BW2_Intake_M and its surface +600 X, both BW_Intake pairs +1200 X. Deck penetrations X 1344..1546 Y ±55 and X 1800..1984 |Y| 255..380. Grates start X 2000. House X 1756, depot 1083, shoe hinges (2400,0 and ±440,160). Move BW_PadArm and BW_Plough_R/L −1200 X, BW2_Pad (−2720,0,420) yaw 0. Ramp_4 hinge (−2400,0,92), garage X −2400..−1800, Y ±300, floor 92, ceiling 377. Hatch centre (−2240,0), opening 110 × 110, forward ladder recessed. BW_Ladder_Top/Mid/Low at (−2400,446,420) yaw 180, nested, deploy Mid −137 Z and Low −275 Z per J. Only the moving gate reuses a Stair-named part.
- **Rail collision** — all runs start at Z 420. Regular rail height 111.7, solid width 13.2 incl. post feet at up to 185 centres (7.2 rail body). End posts extend 7.05 along run past endpoints. Shield runs height 145, width 19.4 (24.4 over bolt heads), on the same post bases. Endpoints in plan:
  - Both sides Y ±1588.4, X −2208..2208 continuous. Shield intervals |X| 532..768 and 1782..2018, regular elsewhere. Bow X 2389, Y −1408..1408. Stern X −2389, Y −1408..−337, 337..356 and 536..1408. Pad mouth |Y| <337.
  - Boarding shields Y 356 and 536, X −2400..−2305.6 (hazard tabs extend 15.55 past both endpoints at Z 523.25..532.95). BW_Stair_Gate pivot (−2400,356,420) yaw 0 closed, −90 open. Gate local bounds X ±8.65, Y −6.7..173, Z 15.55..111.7. Hatch side rails Y ±63.2, X −2302..−2193.5. Aft return X −2301.2, Y ±63.2. Open forward end for ladder.
  - Four BW_Tub pivots (±2359,±1559,420), yaw diagonally outward. Solid base radius 162, local Z −62.15..116. Shield local segments j = −5..5 at angle 0.285 j radians from +X. Centre radius 148.8, tangential length 43.1, radial thickness 16.9, local Z 114..214.4, lower the top by 25.7 for |j| ≤1 and by 10.4 for |j| =2. Rear grab rails local X −153.8 Y ±33.4, diameter 7.4, Z 12.2..148.5.
- **Drive** — BW3_Crawler at (0,±1330,0), yaw 0, one each, frame 3554 long. All wheel and path Y local 0. Set A = (146 × 50.6 − 260π) / 4 = 1642.6964775. Closed X,Z pitch path (−A,280.3) → (+A,280.3) → (+A+130,150.3) → (+A,20.3) → (−A,20.3) → (−A−130,150.3) → start. Exact semicircles of radius 130 at the ends, straight runs between, local +Z outward. 146 BW_Link instances at 50.6, loop 7387.6. BW_BigWheel radius 121.8 at (±A,150.3). BW_SmallWheel radius 45 at X = (i−13.5) × 106.4, i=0..27, Z 72.3 and X = (i−5) × 266, i=0..10, Z 228.3. All axes Y. Original six bogies X −1835,0,1835 Y ±775, unchanged local gear. Raise those complete groups 0.3 above nominal ground too. The 0.3 cm allowance prevents link corners dipping 0.1892 cm into the ground on bends.
- L verification on the reimported assembly passed 23,192 walk probes, hatch, deployed ramp, garage, ring, strips and all eight link envelopes. Binary FBX audit passed 131,713 triangles total after the rail refresh. See Art/Concepts/Breakwater20/Hull03-kit-inventory.csv for exact mesh bounds.

- **M READY** — Two FBXs, four 2048 maps each. BW3_Outrigger 2,968 triangles, 2400 × 600 × 145.438, pivot underside centre. Four copies, skiff per half. Eye centres local (±888,±223,123.6), bore radius 11.5 along Y. Marked walk goes outboard, yaw 180 for starboard, 0 for port. Nominal fitted centres (±1200,±1300,322.2). Retire delivery models and slings when switching to BW3_Hull. BW2_BigSkiff hook seat local (0,0,22). Stagger or separate loads for flight, skiffs span 701.2 across Y. Reuse BW2_Scaffold and _L at X −1800,−600,600,1800 each side, inner faces |Y| 1800 outside guns and tubs during work.
- BW3_Plot 1,774 triangles, pivot deck centre, 420 × 420 × 6, corner locks (±193.7,±193.7). Removable markers only. Review positions X −1600,−1100,−600,−100,400,900 and Y ±1000, Z 420. Place FK_Kiosk and FK_Gunsmith at plot centre Z 424.6 with their lenses, yaw ±90 towards the outer walk. Their slabs clear the locks. The painted P / 11 is a fixed stencil shared by the frames.

- **N READY** — Five FBXs with four 2048 maps each. Use BW3_Crane_Sleeve in place of BW2_Crane_Boom. K's two solid transverse end plates blocked the sliding tip. The new 1540-long through sleeve has separate end cheeks. Reuse BW2_Crane_Bridge2, Head, Hook and Rail. Do not add the old Stands, Jacks or Rods.
- Place BW3_Crane_Leg and BW3_Crane_Rod pairs at X = −1850 + 500 i, i = 0..5, Y ±728, Z 420, yaw 0 on starboard and 180 on port. The old ±757 line falls inside the reserved building strips. This 29 cm shift keeps even the controls at |Y| ≤745.3. Each leg solid box is 83.5 along X by 31.3 across Y, Z 420..830.7, centred 1.65 outboard of pivot. Rods move up H = 0..400, with 37.1 recessed below deck when stowed. Each rail saddle is 63.9 × 56.6, centre Y 14.8 inboard of pivot, top 840 + H.
- BW2_Crane_Rail at X = −1950 + 100 i, i = 0..27, Y ±700, Z 840 + H. BW3_Crane_Stop at X −1997 and +797, Y ±700, Z = R = 877 + H. All yaw 0. Bridge2 pivot (X,0,R), X −1900..700. Jack up before sweeping over buildings.
- **Reach** — in world cm, all yaw 0. Sleeve (X,B,R), |B| ≤1100. BW3_Crane_Boom_Tip (X,B+T,R), |T| ≤600. Head (X,B+T+D,R), |D| ≤700. Hook at same X,Y, Z = R + 25 minus payout. At full throw to either side use the same sign for B,T,D. Hook centre reaches |Y| 2400, inner runner overlap 940. Keep rope entries ±23.1 along X per kit I. Review pose H 400, X −600, B 1100, T 600, D 700. Stowed hook bottom is 1074.1 above ground in the raised pose.
- N sweep on FBX triangles sampled the bridge, sleeve, tip and head in 50 cm steps, both signs and travel limits, with no intersections. Verified jack footprint against strip, elevated hook and rail/tub clearance. Static assembly only, no engine motion or load test.

- **Final art hand-off** — If L was imported before final review, refresh SM_BW3_Rails and SM_BW3_Crawler. Removed duplicate rail posts, backed the short boarding stripes, and corrected the axle supports where a road wheel and a return roller share X. Same bounds, pivots, collision lines, maps and wheel schedule. All 41 axle centres per crawler verified against the binary geometry. Final totals 15 FBXs, 143,623 triangles and 60 maps. No zero-area or duplicate triangles in the new exports.
- Art/Concepts/Breakwater20/hull03-kit.blend opens at frame 11. Frame 9 shows the four deliveries with illustrative slings, 10 the previous hull, 11 the refit at full reach. All 360 linked image references resolved on reopen. The separate Player ring collections can be hidden. Comparison and review sheets are Art/Renders/BW3_Comparison.jpg and Art/Renders/BW3_Review.jpg. Keep Art/Export in its relative location.
- Rebuild from project root with `python -B Art/Blender/bw2_run.py build L_build L` and likewise M and N, one at a time. Run `python -B Art/Blender/bw3_metrics.py`, then `python -B Art/Blender/bw2_run.py outriggers N_assembly N audit save`, then `python -B Art/Blender/bw2_run.py outproof N_reopen bow before tip stern side walk strip plot yard cheek` and `python -B Art/Blender/bw3_sheet.py`. Blender geometry and static poses checked. Unreal import, collision, ladder and payload animation, gameplay and performance remain untested.
