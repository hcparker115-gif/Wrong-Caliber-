# Finders, keepers (phase 10): three little buildings worth stealing (Claude, 2026-12-30)

The salvage crane jacks itself up, slides a boom out over the side, and lifts a whole small building off the street onto the deck of the Breakwater. The player drives the crane by hand. Each building does something once it is aboard. This batch is ONLY the buildings. Claude builds the crane machinery.

Rules: same as Docs/BREAKWATER-KIT.md (cm, +X front, +Y right, Z up, unit scale, one material and the four-map set per mesh, same export route, names below, FBX in the usual folder). Look: Straight Face, grubby realism, dry humour. These are STREET buildings, not ship steel: brick, render, painted timber, tin roof, faded enamel signs. No teal and hazard ship livery. Do not name or imitate a real brand.

| Mesh | Footprint X x Y | Height, all in | What it is |
|---|---|---|---|
| `FK_Kiosk` | 260 x 360 | 285 max | Newsagent and tobacconist kiosk. Serving hatch and counter on +X, awning, racks, a sign. "OPEN ALL HOURS". On the ship: the courier browses, so everything sells for 10% more. |
| `FK_Gunsmith` | 300 x 400 | 285 max | One-room gunsmith's: brick, display window with bars, narrow door, trade sign over it, sharpening wheel or vice visible. On the ship: turrets within 9 m reload twice as fast. |
| `FK_Signal` | 300 x 300 | 285 max | Railway signal cabin with the bottom storey missing: timber, glazed on all four sides, lever frame inside, name board, finial. On the ship: every turret sees 20% farther. |

Each one stands on a cracked slab of its own pavement 20 thick (slab is INSIDE the height and footprint), torn at the edges, with stubs of pipe and cable hanging out of the sides: it has plainly been pulled out of a street. Bottom of the slab is flat at Z 0. Pivot: centre of the footprint, Z 0.
Four steel lifting straps with an eye on the roof, eyes at (+-90, +-110, top), all four at the same height, nothing within 20 above them. List their exact height per mesh. The chains start there.
Nothing sticks out past the footprint, awning and signs included. Lit windows use a separate `_Lens` mesh, as elsewhere.
Budget: 14k triangles each, 2k maps. Must read clearly at 5 m from outside; one dry readable joke per building, no more.
Also `FK_Hole`: a 420 x 420 decal-like shallow mesh, max 6 high, pivot centre: the torn square of ground left behind, broken pipe ends, dirt. 2k triangles.

## Done means
FBX round trip, bounds against the table, triangle count, front and back render of each, one line-up render `Art/Renders/FK_sheet.jpg`. Do NOT touch Source, do not run the editor or import: Claude imports. Do not close any open Blender window (run Blender with -b). Write READY lines with eye heights and lens names under Changes.

## Changes

- **FK_Kiosk READY** — 13,790 triangles plus 48 for `FK_Kiosk_Lens`. UE bounds (−130, −180, 0) to (130, 180, 283) cm. Four eye centres at (±90, ±110, 273) cm.
- **FK_Gunsmith READY** — 11,788 triangles plus 24 for `FK_Gunsmith_Lens`. UE bounds (−150, −200, 0) to (150, 200, 283) cm. Four eye centres at (±90, ±110, 273) cm.
- **FK_Signal READY** — 13,080 triangles plus 48 for `FK_Signal_Lens`. UE bounds (−150, −150, 0) to (150, 150, 283) cm. Four eye centres at (±90, ±110, 273) cm.
- **FK_Hole READY** — 1,960 triangles. UE bounds (−210, −210, 0) to (210, 210, 6) cm. Ground-centre pivot, no lens or lifting eyes.

Use the building transform unchanged for its lens. Attach chains at the centre of each opening (Z 273). The top of the steel is at Z 283. All seven `Art/Export/<Name>/SM_<Name>.fbx` files passed Blender reimport, bounds, pivot, unit scale, triangle, UV and material checks. Each has four 2048 × 2048 maps named `T_<Name>_BaseColor.png`, `T_<Name>_Normal.png`, `T_<Name>_Roughness.png` and `T_<Name>_Metallic.png`.

Reviewed the baked fronts, backs and details in `Art/Renders/FK_<asset>{,_reverse,_close}.jpg` and the reimported lineup in `Art/Renders/FK_sheet.jpg`. Rebuild with `blender -b --factory-startup -t 5 -P Art/Blender/fk_kit.py -- --final --sheet`. Unreal import, in-game lighting, collision and crane motion remain untested.
