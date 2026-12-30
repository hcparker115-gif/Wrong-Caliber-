# Milestone 13: A room with a view (Claude, 2026-12-30)

Phase 13 of Docs/BREAKWATER-20.md. The control house grows into a bridge tower with a survey mast, on the third hull only. In play: longer routes, and a lookout that sees trouble coming.
Style: Straight Face. Grubby realism, dry humour in the small print. It must read as the SAME control house with floors added, not a new building. Look at Art/Renders of City_House, BW3_ hull, GS_ stations, RR_ rigs, and Docs/HULL03-KIT.md and GUNS12-KIT.md for the file route, scale, material slots, 2k maps and round trip check. UE cm, +X front. User rules: no stairs anywhere, folding ladders only; anything drawn as a fence is solid.

The house stands on deck, centre (1756, 0) on the third hull, footprint half X 200, half Y 160. Pivot of every tower piece: deck level, house centre, unless stated. Nothing outside the footprint below Z 300. Above that a gallery may overhang to half X 290, half Y 250. The salvage crane never comes further forward than ship X 830, so height is free: top of the wheelhouse about Z 900, mast top about Z 1700.

| Name | Pivot | What | Tris |
|---|---|---|---|
| BT_Base | deck, house centre | The old control house kept as ground floor, roof cut open, new corner posts bolted through it | 14k |
| BT_Tower | same | Middle floor: cable room and chart room, patched plate, lit windows, washing line. Gallery deck with solid rail at its floor level | 16k |
| BT_Wheelhouse | same | Top room: wraparound angled windows, roof lip, horn, searchlight brackets, name board BREAKWATER, small notice: PLEASE DO NOT LEAN ON THE VIEW. Interior visible through glass: wheel, chart table, a chair with a cushion | 16k |
| BT_Lens | same | All lit parts of the three, emission from base colour | 2k |
| BT_Ladder | foot, on deck, against the house's aft face | Folding ladder from deck to gallery in three sliding sections, separate meshes BT_Ladder_Top/_Mid/_Low like the ship's boarding ladders | 3k |
| BT_Mast | wheelhouse roof centre | Lattice survey mast with crow's nest that nobody is in, stays, aerials | 12k |
| BT_Dish | mast pivot; give its height | Slowly turning survey dish, about Z axis, own mesh | 4k |
| BT_Lamp | bracket pivot | Searchlight that turns and tilts; two are used. Say where the brackets are | 3k |
| BT_Lamp_Lens | same | Its glass | 0.3k |
| BT_Flag | own hoist point | A flag that is mostly repairs | 1k |

Also needed: the scaffold look while it is being built is NOT needed (the courier's lifters bring it in three slices), so BT_Base, BT_Tower and BT_Wheelhouse must each look finished on their own underside and sit at the right height with the shared pivot.

Give me for each: READY line here with bounds, tri count, solid boxes, gallery floor height and walkable outline, rail boxes, ladder positions, bracket and dish pivots. Conservative solids. Renders to Art/Renders: BT_deck (eye level from the bow deck, Z 165 above deck), BT_whole (on the third hull with crane, one GS station and an FK shop for scale), BT_far (from 80 m), BT_gallery (standing on the gallery looking forward).

Rules of the house: do not touch Source/, Content/ or Tools/. No Unreal, no compile, no commits. One Blender process at a time, 4 threads, background only; never close or save over a Blender window the user has open. Packaged checks are running on this PC, so go easy. Do not delete files.

## Art handoff

UE cm, +X bow, +Y starboard. Bounds are local minimum to maximum. Boxes use centre / half extents, for placement and collision in code. No collision is baked. Deck (0,0,0) below means ship (1756,0,420). Use unit scale. The three sections of the ladder give 12 FBXs across the ten entries above.

- **BT_Base READY** | 12,035 tris | deck pivot, bounds (-200,-159.2,0) to (198.875,159.95,300). Solid (0,0,150) / (200,160,150). Reuses City_House joinery, side door, wipers, dispatch hatch and instruments. Open roof coaming inside the post frame. The gallery sits on this frame.

- **BT_Ladder_Top READY** | 900 tris | common foot pivot at (-214,106,0), bounds (-4.825,-47,194) to (17.5,47,320), solid (6.34,0,257) / (11.17,47,63). Fixed to the aft face at the gallery cutout. Upper rung Z 314. Approach facing +X.
- **BT_Ladder_Mid READY** | 656 tris | same foot pivot, nested bounds (-15.825,-41,194) to (-6.5,41,320), solid (-11.16,0,257) / (4.67,41,63). Slide -97 Z for full deployment.
- **BT_Ladder_Low READY** | 680 tris | same foot pivot, nested bounds (-26.825,-36,194) to (-17.5,36,320), solid (-22.16,0,257) / (4.67,36,63). Slide -194 Z for full deployment. All three spawn together at ship (1542,106,420), yaw zero, local +X toward the house. Use 0..1 deployment times the stated offsets, both relative to Top. Lower tread Z 16, feet Z 0. The 2,236-triangle assembly nests up out of reach. Its narrowest Y clearance to the centre intake is 4 cm.

- **BT_Tower READY** | 12,288 tris | deck pivot, bounds (-290,-250,300) to (290,250,595). Middle room solid (33,0,451.5) / (136,132,131.5), cap (18,0,589) / (168,135,6). Clothes and wire above the starboard walk are soft dressing at Z 503 and up. Slide the wheelhouse in at its authored Z.

Gallery floor Z **320**, top of 20 cm slab. The walkable outline is X [-290,290], Y [-250,250], less the room, the rails and the open ladder notch X [-290,-202], Y [56,156]. Floor boxes (44,0,310) / (246,250,10), (-246,-97,310) / (44,153,10), (-246,203,310) / (44,47,10). Step onto the landing at (-153,106,320). The narrowest clear passage between notch and room is 99 cm. Thin trim and paint use the same walk plane.

Solid gallery rails, all Z 320..430. Use both long sides (0,±246,375) / (290,4,55), bow (286,0,375) / (4,250,55), split aft (-286,-97,375) / (4,153,55) and (-286,203,375) / (4,47,55), and two returns (-246,52,375) and (-246,160,375), each / (44,4,55). Leave the 100 cm ladder opening clear.

- **BT_Mast READY** | 4,708 tris | pivot on roof centre (0,0,900) above deck. Local bounds (-149,-171,0) to (149,171,639). Mast core (0,0,299.5) / (88,72,299.5), four stayed feet at (±142,±122,4) / (7,7.5,4), empty lookout including solid rail (0,0,375.25) / (109,109,55.75), yard and aerial envelope (-38,0,537) / (106,171,102). Stays join the feet to (±38.31,±31.904,314). All heights here are roof-relative.
- **BT_Dish READY** | 3,232 tris | same mast pivot, no extra translation. Local bounds (-28,-102,599.5) to (97.602,102,810.304). Bearing starts Z 599.5. Bowl axis through (0,0,698), fixed +18° elevation, yaw rotates about mast Z. Use swept solid (0,0,705) / (116,116,106). Total tower height 1710.304 above deck.
- **BT_Flag READY** | 848 tris | attach by upper hoist at mast-local (-141,0,581), trailing along -X. Bounds (-146,-21.214,-89.779) to (6,14.803,0). Cloth, no solid. Two faces modelled with separate hems.
- **BT_Lamp READY** | 2,388 tris each | centre pivot at either deck-relative (190,±187,951). Local +X shine axis. Bounds (-35,-31.325,-33) to (31.2,31.325,31.614), local solid (-1.9,0,-0.69) / (33.1,31.325,32.31). Yaw Z, tilt around local Y, rotate solid with lamp. Ignore mounting socket contact.
- **BT_Lamp_Lens READY** | 144 tris each | same transform as its lamp, bounds (22.3,-21,-21) to (28.4,21,21). Base colour emission. Use the lamp solid. Optical centre at (28.4,0,0), place beam just forward of grille at (32,0,0).

- **BT_Wheelhouse READY** | 12,316 tris | deck pivot, bounds (-224,-205,570) to (224,205,957). Floor and cabin solid (0,0,721) / (208,172,126), roof (0,0,874) / (224,188,28), notice (180,0,586) / (5,92,16), horn pair (-95,±86,931) / (45,23,26), bracket feet (185,±173,885) / (23,32,34), navigation lights (148,±165,900) / (11,11,14). The hollow sill surrounds a floor at Z 621, checked with four probes after reimport. The mast seats at (0,0,900). Angled smoked transoms, fixed corner panes and lowered sashes give direct sight lines into the cabin with one opaque material. No transparency shader needed.
- **BT_Lens READY** | 1,072 tris | deck pivot, bounds (-198.75,-173,209.65) to (166.75,173,910). Base colour emission for base lights, chart room windows, ceiling tubes, instruments and navigation lights. No independent collision. Show once the three lifts are installed.

### Checks and rebuild

51,267 triangles across 12 unique meshes, 53,799 with both lamp assemblies installed. Each BT_ folder in Art/Export contains one `SM_<name>.fbx` and four 2048 × 2048 `T_<name>` PNGs. BaseColor uses sRGB and Normal, Metallic and Roughness use the same linear conventions as G12. The long name and notice use separate 2,024-pixel-wide UV strips. A second copy of the notice faces the starboard walk from the inside of the bow rail.

Blender 5.3.1 round trip passed. One mesh, one material, one UV set, unit transform, finite vertices and UVs in range, no zero-area or repeated triangles, budget and bounds checked, all 48 maps decoded and checked. Readback probes covered 7,678 floor positions on a 5 cm grid outside the obstacles, the seven rail runs and the ladder cutout. Ladder tracks have disjoint X ranges through the entire slide. The full rotating dish remains within radius 113.367, clear of the aerials. Both lamp bodies were checked against the wheelhouse from yaw −90° to +90° every 10° and pitch −30° to +45° every 5°, allowing contact on the mounting pin. These are art checks. No engine import, gameplay collision or live animation test.

From project root, run sequentially with Blender 5.3 on PATH.

```
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/bt13_kit.py -- all
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/bt13_audit.py -- --png
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/bt13_review.py -- deck whole far helm inside lookout
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/bt13_review.py -- gallery bow-only
```

### Review stills

Art/Renders/BT_deck.jpg is at bow eye height (ship Z 585), BT_gallery.jpg at gallery eye height (ship Z 905) looking forward, BT_whole.jpg on BW3 with the crane, GS_50 and FK_Gunsmith, and BT_far.jpg at 80 m from the tower midpoint. BT_helm.jpg, BT_inside.jpg and BT_lookout.jpg show the cabin and mast details. Cabin light sources in the stills supplement the emissive tubes. The files ending in _proof are earlier work prints.

## Opening gate

Use the three pieces together in place of the single R2_Gate v2 instance. The original export is intact. All coordinates are UE cm, +X forward, +Y starboard. Bounds and boxes are mesh-local, boxes given as centre / half extents. Pivots are in the gate frame. Use unit scale and no additional yaw or pitch. No collision is baked.

- **R2_Gate_Piers READY** | 15,740 tris | ground-centre pivot (0,0,0), bounds (-400,-3280,0) to (400,3280,1387). Keep both original pier solids (0,±3040,550) / (400,240,550). Above them, each pier has two fixed drive and beacon boxes at X -286 and +174, Y matching the pier at ±3040, Z 1243.5, each / (75,200,143.5). Booths, traffic lights, gear cases and bearing cheeks stay fixed.
- **R2_Gate_Leaf_L READY** | 6,612 tris | hinge (0,-2960,1100), axis X, bounds (-300,-45,-45) to (188,2960,500). Unreal FRotator Roll **−78°** open, mechanical limit **−90°**. Truss solid (-56,1470,250) / (244,1490,250), shaft and bosses (-56,0,0) / (191,45,45).
- **R2_Gate_Leaf_R READY** | 6,620 tris | hinge (0,2960,1100), axis X, bounds (-300,-2960,-45) to (188,45,500). Unreal FRotator Roll **+78°** open, mechanical limit **+90°**. Truss solid (-56,-1470,250) / (244,1490,250), shaft and bosses (-56,0,0) / (191,45,45).

Rotate the local boxes with each leaf. Ignore contact between the gate's own proxies. Remove the old fixed overhead proxy for this assembly. Both rolls start at 0°. For FQuat constructed directly from +X and an angle in radians, reverse the FRotator Roll signs. The inboard tips must rise. The 90° stop is first contact at the rubber pads, with free travel below it. Use 78° for service.

Closed bounds are (-400,-3280,0) to (400,3280,1600). The clear rectangle remains 5600 × 1100. At 78° the closest leaf vertex is at |Y| 2344.58, the highest at Z 4099.27. **Nothing enters |Y| < 1700 at any height**, including below Z 2300. The centred 3200-wide hull has 744.58 cm to spare per side at the narrowest projection. The 11 m signs remain on both faces. Both halves of DISTRICT 2 meet at Y 0 and each uses 803 × 377 px per face, retaining the full v2 strip. Opposed enamel end plates read THE OTHER 11 m when the leaves part.

**28,972 tris total**. Each `Art/Export/<name>/` contains `SM_<name>.fbx` and four 2048² `T_<name>` PNGs. BaseColor is sRGB, Normal, Metallic and Roughness linear as in R2. Blender 5.3.1 readback checked one mesh, material and UV set per FBX, identity transforms, finite coordinates, UV bounds, nonzero triangle areas, duplicates, sign UVs and the passage. The 12 maps were decoded and compared with v2, allowing only the spare tile for the new plates. Triangle sweeps ran at 1° intervals plus 89.9°, 89.99° and 90.1° to check the stop. No Unreal or gameplay test.

Art/Renders/GATE_closed.jpg, GATE_half.jpg and GATE_open.jpg show BW3 with the BT tower approaching at 0°, 39° and passing at 78°. GATE_deck.jpg looks forward at the reverse sign from gallery eye height, ship Z 905. GATE_plate.jpg and GATE_bearing.jpg show the split and drive details.

Rebuild from project root in order, one background process at a time.

```
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/gate13.py -- maps build audit
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P Art/Blender/gate13_review.py -- closed half open deck plate bearing
```
