# Moving city, proof of concept: art contract

Look: `Art/Concepts/Cities/01-breakwater-outside.png`, `01-breakwater-deck.png` and the STARTER panel of `00-growth.png`. Straight Face style, grubby and heavy.
Follow `Art/MODEL-RULES.md` and use `Art/Blender/wckit.py` (+ `scenery_io.py`, `scenery_maps.py`). One new script per group. Do not edit existing scripts or assets.
Units metres, +X forward, Z up. Sides below are UNREAL sides (+Y = right when facing +X). Blender Y mirrors on export, as with earlier parts: check with an asymmetric part before exporting the rest.
Export to `Art/Export/<Name>/` exactly like the existing assets (`SM_<Name>.fbx`, `T_<Name>_BaseColor/Metallic/Normal/Roughness.png`). Moving belt surfaces end in `_Surface`, glowing parts in `_Lens`.
Nanite is used: hero pieces up to 150k triangles, repeated ones 40k. Textures 2048, hull/baths/ruins 4096. A clean, correct silhouette on time beats one more polish round. Sizes below are fixed because code depends on them.

## A. City and cart
City origin = ground under the middle of the hull. Deck walking surface FLAT at z 4.20, x -12..12, y -8..8.
| Name | Origin | What |
|---|---|---|
| City_Hull | city origin | Chassis, belly machinery, side armour (chipped concrete and steel), deck plates with tie-down rings and an 0.12 kerb. Nothing else above z 4.32. Leave clear space for the four tracks. Belly clearance 0.9. Garage bay open on the +Y side, x -3.5..1.5, 4.5 deep, floor z 0.90, 2.9 high. Deck hatch with a ladder head at (-1.0, 5.2), closed grating, flush. Stern (x -12) has a clear landing for stairs, y -1..1 |
| City_Track | ground centre of the unit | One complete track unit, 7.6 long, 2.4 wide, 3.0 high. Placed at (±7.4, ±6.6). Symmetric so it works on both sides |
| City_Shoe | hinge pin | Gathering scoop, 4.0 wide (y -2..2), lip 4.2 ahead of the pin and 1.6 below it, yellow worn steel, tines. Placed at (12.0, ±4.4, 1.6). Rotates up about Y |
| City_Trunk + City_Trunk_Surface | hinge pin of the shoe | Covered-side inclined belt frame, 1.4 wide belt, from the pin up and back to x -5.0, z +3.7 relative (0.9 above the deck). The surface UV runs along the belt |
| City_House | floor centre | Control house 4.0 (x) by 3.2 (y) by 3.0, teal and cream, windows all round, dish and aerial, dispatch hatch on the back. Placed on deck at (9.4, 0) |
| City_Stairs | top landing edge, z = deck | Steel stairs 1.8 wide descending toward -X, 4.6 long, bottom step 0.35 above ground (z -3.85) |
| City_Ramp | hinge at sill | Orange loading ramp 4.6 wide (x), 2.4 long going +Y and down 0.9. Lies at (−1.0, 8.0, 0.9) |
| City_Depot | floor centre | Receiving depot 5.0 (x) by 5.0 (y). Front (+X): intake tray, inner 2.6 (y) by 1.1 (x), rim z 1.10, bed z 0.70, centre (1.6, 0). Middle: sorting machine up to 2.6. Back (-X): five open bins, inner 0.80 by 0.80, bed z 0.35, rim z 1.0, centres x -1.95, y -1.8,-0.9,0,0.9,1.8, each with a blank label plate facing -X |
| City_Bench | floor centre | Gun workbench 2.2 (y) by 0.9 (x), top z 0.95, vice, pegboard to 1.9, tools, no guns |
| City_Panel | floor centre | Deck armour wall 3.0 (y) by 0.30 (x) by 1.45, braces on the -X side, lifting eyes. Reads as armour from +X |
| City_Stand | floor centre | Turret pedestal, base 0.8, top plate at z 1.55 (existing Auto_Base bolts on top) |
| Cart_Body | ground centre | Open first-person utility cart, 3.4 by 1.7, dented orange, roll bar, ONE centre seat, eye at (-0.25, 0, 1.50), short bonnet that stays low so the ground is visible, flat bed at x -1.7..-0.75, z 0.75. No wheels, no steering wheel |
| Cart_Wheel | hub centre | radius 0.38, width 0.26, chunky tyre. At (±1.12, ±0.76, 0.38). Symmetric |
| Cart_Steer | column centre | steering wheel, axis +X tilted, at (0.28, 0, 1.12), 0.36 across |

## B. Ammo ground and world
| Name | What |
|---|---|
| Courier_Skiff | OWNER RULE: ammo in the ground is ALWAYS MIXED, never sorted stripes, so no single-caliber field art (the existing Pile_L0/L1/L2 clumps and ground are used). Surplus rounds are sold in bulk to unmanned drone courier skiffs. Flat cargo drone about 6.0 (x) by 3.6 (y) by 1.6, four ducted fan pods at the corners, open cargo cradle in the middle for two bulk bins, skids, scuffed utilitarian freight look, blank company plate. Origin at skid bottom centre. No fans in the pods |
| Courier_Fan | One rotor, origin at hub, axis Z, sized to fit the pods. List the four pod hub positions in your report |
| Courier_Skiff_Lens | Its lamps |
| Courier_Bin | Bulk bin 1.3 x 1.3 x 0.9, open top (inner bed z 0.15, rim z 0.85), origin at base. Fits the cradle |
| City_Pad | Deck landing pad for the skiff, 6.6 (x) by 4.4 (y), 0.08 thick, worn hazard paint, edge lamps, origin base centre |
| Fuel_Drum | 0.6 across, 0.9 high, red, origin at base |
| Fuel_Pump | Roadside pump, 1.9 high, hose, plus `Fuel_Pump_Lens` lamp |
| Beacon + Beacon_Lens | Survey stake for a moving city: 2.6 high, red and white, folding tripod foot, crossbar 1.6 along Y, arrow plate pointing +X, lamp on top |
| Baths | Ruined municipal swimming baths, 36 (x) by 18 (y) by 11, origin ground centre, broken windows, diving board and tiled pool wall visible through the open -Y side, canopy. Sign: NO. 9 MUNICIPAL BATHS |
| Ruin_A, Ruin_B, Ruin_C | Ruined city blocks 24x14x15, 18x16x9, 30x14x20, origin ground centre, good from all four sides, floors and rubble visible, no interiors needed |
| Overpass | Broken elevated road, 30 long (x), 9 wide, deck underside at 9.0, two piers, one end snapped |
| Water_Tower | 24 high, for the skyline |
| Bus_Wreck | City bus on its side, 11 long, faded route plate |
| Parts_Crate + Parts_Crate_Lens | Open salvage crate 0.9 x 0.6 x 0.6 with machine parts, small lamp |
