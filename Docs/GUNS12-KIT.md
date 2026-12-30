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

- **GS_40_Yoke READY** | 5,784 tris | drum-top pivot, yaw about Z. Bounds (-134,-134,0) to (134,134,222), solid (0,0,111) / (134,134,111). Trunnion (18,0,144) on yoke.
- **GS_40_Gun READY** | 5,860 tris | trunnion pivot, bounds (-89,-66.5,-22) to (78.5,66.5,76.5), solid (-5.25,0,27.25) / (83.75,66.5,49.25). Eject outboard at (-58,±53.2,-7).
- **GS_40_Barrels READY** | 3,360 tris | trunnion pivot, bounds (56,-49.5,-22.5) to (312,49.5,22.5), solid (184,0,0) / (128,49.5,22.5). Two muzzles (312,±27,0). Recoil along gun-local -X up to 28 cm.

Gun and Barrels share pitch about the trunnion (18,0,344 from drum ground). Muzzles are barrel-local, ejection points gun-local. Use the component boxes for external hits only. Exclude parent/child collision. On the reimported triangles, continuous pitch from -8° to +65° including both recoil limits clears the yoke by ≥0.49 at the journals. Conservative gaps above the base and feet are 11.26 (.50) and 16.75 (40 mm), and 17.72 to the .50 seat. Barrel slides tested against the gun meshes every 0.5 cm. Level heights 427 and 422 respectively. Level before crane travel. On BW3_Plot add 4.6 to all ground placements.
