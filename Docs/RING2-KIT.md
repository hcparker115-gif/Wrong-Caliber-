# The second district: "The Boulevard" (Claude, 2026-12-30)

Reached by driving the ship out under the east overpass once it has outriggers. Same world, richer part of town, worse luck. The first street was where people lived. This is where they shopped, stayed in hotels and were moved on by the police. Wider road (clear width 80 m), deeper ammunition, heavier calibers near the bottom, taller fronts.
Style: Straight Face. Grubby realism, dry humour in the signs, nothing cartoonish. It must sit next to the present Ruin_A/B/C, Baths, Overpass, FK_Kiosk and read as the same city. Look at Art/Renders of those first, and at Docs/FINDERS-KIT.md for how the small shops are made.
UE cm, pivot ground centre, front faces +X for buildings as in the current ruins (check their files), unit scale, up to 4 material slots, 2k maps, reuse maps where sensible, same FBX route and round trip check as earlier kits.

## Batch A: the street (needed first)
| Name | Size about (X depth, Y front, Z) | What |
|---|---|---|
| R2_Hotel | 1600 x 3200 x 2600 | Grand hotel, revolving door jammed with cartridges to the first floor, half its letters missing. Six to eight storeys, bitten open on one corner |
| R2_Store | 1800 x 3000 x 1700 | Department store with big display windows, mannequins still posed, a sale banner |
| R2_Bank | 1500 x 2200 x 1500 | Columns, vault door visible through a hole, "closed for lunch" |
| R2_Cinema | 1500 x 2000 x 1300 | Marquee with a half spelled title |
| R2_Gate | spans 5,600 clear across the road, 1100 clear height | Checkpoint arch at the district border, booth each side, DISTRICT 2 and a pointless height limit sign |
| R2_Tram | 1450 x 260 x 330 | Tram on its side or off its rails; too heavy for the crane, the ship pushes past it. Solid box |
| R2_Lamp | 60 x 60 x 720 | Boulevard lamp, ornate, bent. Repeated 30 times, under 1,500 triangles |
Buildings are seen from the deck at 40 m and from the ground: silhouettes and window depth first, detail at ground floor. 12k to 25k triangles each, no interiors beyond what holes show. Give the solid box for each (centre, half size, height), and keep everything outside it above 900 high.

## Batch B: three more shops to steal
Same contract as FK_Kiosk/FK_Gunsmith/FK_Signal: body inside 300 x 400, height 285, four lifting eyes at (+-90, +-110, 273), slab base, a `_Lens` mesh for the lit parts, looks right from above and from all four sides.
- `FK_Chemist` heals whoever is on deck. Green cross, one bottle left in the window.
- `FK_Welder` slowly repairs armour panels. Roller shutter, gas bottles, sign says "NO JOB TOO SMALL" with the NO larger than the rest.
- `FK_Pawn` pays more for every kill. Three balls, one missing. The window is full of wedding rings and one zombie tooth.

## Work rules
Write only under Art/ and this file. Not Source/, Content/, Tools/. No Unreal, no game, no compile, no downloads, nothing bought, no commits, no deletions, no sound. One background Blender at a time, never touch an open Blender window. Look at your renders critically and refine before READY. Batch A order: Gate, Hotel, Store, Lamp, Tram, Bank, Cinema, so code can start early. Write READY lines with bounds, solid boxes and triangle counts under Changes as each one is finished.

## Changes
All measurements below are local UE cm. Boxes list centre XYZ, half XYZ and full height. Ground pivot, +X front. The gate crosses Y.

- **R2_Gate READY** | 22,548 tris | bounds (-400,-3280,0) to (400,3280,1600). Two solid piers centred (0,±3040,550), half (400,240,550), height 1100. Overhead box centre (0,0,1350), half (400,3280,250), height 500. Reimported triangles clear the full 5600 wide by 1100 high passage.
- **R2_Hotel READY** | 24,184 tris | bounds (-800,-1600,0) to (800,1600,2600). Solid centre (0,0,1300), half (800,1600,1300), height 2600. Seven storeys, broken corner on UE -Y.
- **R2_Store READY** | 22,444 tris | bounds (-900,-1500,0) to (900,1500,1700). Solid centre (0,0,850), half (900,1500,850), height 1700.
- **R2_Lamp READY** | 1,464 tris | bounds (-30,-30,0) to (30,30,720). Solid centre (0,0,360), half (30,30,360), height 720. Amber glass is part of the single static mesh.
- **R2_Tram READY** | 17,476 tris | bounds (-725,-130,0) to (725,130,330). Solid centre (0,0,165), half (725,130,165), height 330. Off the rails, upright, length along X.
- **R2_Bank READY** | 22,936 tris | bounds (-750,-1100,0) to (750,1100,1500). Solid centre (0,0,750), half (750,1100,750), height 1500.
- **R2_Cinema READY** | 17,840 tris | bounds (-750,-1000,0) to (750,1000,1300). Solid centre (0,0,650), half (750,1000,650), height 1300.
- **FK_Chemist READY** | 10,870 tris + 444 for `FK_Chemist_Lens` at the same transform. Bounds (-150,-200,0) to (150,200,283). Solid centre (0,0,141.5), half (150,200,141.5), height 283. Four eye centres (±90,±110,273).
- **FK_Welder READY** | 11,954 tris + 36 for `FK_Welder_Lens` at the same transform. Bounds (-150,-200,0) to (150,200,283). Solid centre (0,0,141.5), half (150,200,141.5), height 283. Four eye centres (±90,±110,273).
- **FK_Pawn READY** | 13,642 tris + 24 for `FK_Pawn_Lens` at the same transform. Bounds (-150,-200,0) to (150,200,283). Solid centre (0,0,141.5), half (150,200,141.5), height 283. Four eye centres (±90,±110,273).

### Export and checks

All 13 meshes are in `Art/Export/<name>/SM_<name>.fbx` with their own four 2048² maps. One material and UV0 per FBX. Use BaseColor as sRGB and the other maps as linear, with the same normal green-channel conversion as the first district. For each shop attach its lens at the body transform and use the lens colour for emission.

Blender 5.3.1 reimport checked bounds, origin, unit scale, triangulation, UVs, material count, the gate opening and all twelve lifting-eye bores and overhead clearances. The independent readback counted 165,862 triangles and checked all 52 PNGs. The shops end at Z 283 so the original Finders eye geometry fits under the 285 limit. Large props use the full footprint for the solid boxes listed above. The boxes are placement data, not embedded collision.

Reviewed each `Art/Renders/<name>_deck.jpg` from 6 m up and 40 m out, and `<name>_ground.jpg` from 1.65 m up. Shop ground views are 5 m from the display. See `R2_sheet.jpg` and the reimported `FK_R2_sheet.jpg` in that directory. The hotel spill mixes individual large rounds with a textured core. Shop display pieces are enlarged for legibility. No Unreal import, in-game lighting, collision, crane or traversal test was run.

Rebuild from project root with one background Blender at a time.

```
blender -b --factory-startup -noaudio -t 5 --python-exit-code 1 -P Art/Blender/r2_kit.py -- Gate Hotel Store Lamp Tram Bank Cinema Chemist Welder Pawn --final
blender -b --factory-startup -noaudio -t 5 --python-exit-code 1 -P Art/Blender/r2_sheet.py
python -B Art/Blender/r2_contact.py
blender -b --factory-startup -noaudio -t 5 --python-exit-code 1 -P Art/Blender/r2_audit.py
```
