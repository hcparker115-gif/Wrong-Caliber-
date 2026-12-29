# Breakwater | City and cart

The 15 Section A meshes use the names and origins in CITY-PARTS.md. Distances below are metres. +X is the bow. Positions in this note use Unreal +Y to the right. Blender geometry uses the opposite Y sign. Each export folder contains one triangulated FBX with one UV channel and one opaque material, plus BaseColor, Metallic, Roughness and Normal PNGs. City_Hull uses 4096² maps. All other maps are 2048².

| Asset | Triangles | Placement and fit |
|---|---:|---|
| City_Hull | 43,545 | Ground centre. X ±12, Y ±8, underside 0.90, plate tops 4.20, kerb 4.32. Stern opening 2.01 wide. |
| City_Track | 26,028 | Ground centre at (±7.4, ±6.6, 0). Size 7.60 × 2.40 × 3.00. No flip. |
| City_Shoe | 9,624 | Hinge at (12, ±4.4, 1.6). Y ±2, tooth tips at local X 4.20 and Z −1.60. Back of pin at X −0.324. |
| City_House | 11,071 | Floor centre at (9.4, 0, 4.20). Size 4.00 × 3.20 × 3.00 including roof equipment. Dispatch faces −X. |
| City_Depot | 15,440 | Floor centre at (2.5, 0, 4.20). Size 5 × 5 × 2.60. Label centres at local Z 0.76, facing −X. |
| City_Panel | 3,900 | Floor centre. Size 0.30 × 3.00 × 1.45 including rear braces and eyes. +X faces out. |
| City_Stand | 3,864 | Floor centre. Base 0.80 square. Flat seat for Auto_Base at 1.55. |
| Cart_Body | 13,912 | Ground centre. Size 3.40 × 1.70, top of cage 1.855. Bed between arches spans X −1.70 to −0.75 at Z 0.75. |
| Cart_Wheel | 12,432 | Hub at (±1.12, ±0.76, 0.38). Radius 0.38, width 0.26, axle along Y. |
| Cart_Steer | 3,468 | Centre (0.28, 0, 1.12), 0.36 across. Shaft points along +X and down 24° in the mesh. |
| City_Trunk | 7,372 | Fixed at the shoe pin. Bearing covers and guards span 2.192 overall. Only the shoe lifts. |
| City_Trunk_Surface | 2 | Same pin. Width 1.40, start (0, 0, 0), end (−5, 0, 3.7). UV0 U increases uphill from 0 to 1 over 6.22013 m. |
| City_Stairs | 11,184 | Top edge (−12, 0, 4.20). X −4.60 to 0, width 1.80. Bottom tread Z −3.85, bottom of steelwork Z −4.064. |
| City_Ramp | 3,600 | Hinge (−1, 8, 0.90). X ±2.30, downhill to local Y +2.40, Z −0.90. |
| City_Bench | 14,676 | Floor centre at (−2.5, −7.2, 4.20), yaw 90°. Size 0.90 × 2.20, top 0.95, pegboard to 1.90. |

## Fit and review

- The open bay faces **Unreal +Y**. On the freshly imported hull, nine rays fired from Blender Y −9 passed through to the back plane at −3.50 within 1 mm. The reverse nine met solid geometry, and the probes just beyond X −3.5 and 1.5 met the jambs. The clear opening is 5 × 2.90 with a 4.50 deep floor. A single upward-facing skin at 0.90 preserves the floor and belly datums. The dashed guides are 1 mm high.
- Deck plates are level. The 0.12 kerb breaks at the stair landing and belt wells. Two 4.00 × 2.20 guarded openings run from X 8 to 12 on the belt centrelines, allowing both strips to come up through the deck. Tie-down hardware stands up to 0.059 above the plates. The closed grating and stowed rail are flush at (−1, 5.2, 4.2).
- The belt endpoint is 5.30 above ground, **1.10 above the deck**. The contract's parenthetical 0.90 would require a 3.50 rise. The mesh follows the specified 3.70 rise. Scroll by subtracting distance travelled divided by 6.22013 from U with repeat enabled.
- The intake has a clear 1.10 × 2.60 opening at (1.60, 0), bed 0.70 and rim 1.10. Five 0.80 square bins at X −1.95, Y multiples of 0.90 from −1.80 to +1.80 have beds at 0.35 and rims at 1.00. Nine downward probes per receptacle checked the beds within 1 mm of all four sides.
- First passes exposed a covered lintel, crowded track rollers and a tray bevel inside the clear footprint. The revised beam sits behind the stripes, the rollers clear the drums and the liner extends under the rim. Reverse views prompted extra pegboard channels, door hardware and hub details. The assembled checks moved the forward braces clear of the tracks and seated the axle ends against the inner hubs. Mesh overlap checks tested track clearance 1 mm below the mounts, shoe clearance at 0° and 24° and both belt surfaces against their frames and the hull.
- These are Blender reimports and render checks. Unreal import, collision and in-game animation remain untested. Windows and lamp covers are opaque. The garage floor and moving strip are single-sided. UVs intentionally share weathered material swatches and do not provide a lightmap unwrap.

## Proofs and regeneration

[Whole city](../Art/Renders/city_assembled.jpg) · [Deck](../Art/Renders/city_deck.jpg) · [Seat](../Art/Renders/city_seat.jpg) · [Stern](../Art/Renders/city_stern.jpg)

The deck camera is 1.66 above the deck. The cart camera uses local (−0.25, 0, 1.50). The 1.80 m worker, hardstand and lighting are proof geometry only. The cart at (4.5, 14.7, 0), six panels and two empty pedestals illustrate optional placement. House, depot, bench, running gear, ramp and stairs follow the contract or the initial city transforms. Each mesh also has a full view and a close view under Art/Renders.

From the project root, run one Blender process at a time. The material raster step uses system Python, NumPy, OpenCV and scenery_maps.py. city_kit.py assembles local projected swatches and checks exports using wckit.py and scenery_io.py. Omit --cached after geometry changes that introduce a new material. The commands below regenerate maps by default.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b -noaudio -t 4 --factory-startup --python-exit-code 1 -P Art/Blender/city.py -- City_Hull City_Track City_Shoe City_House City_Depot City_Panel City_Stand --final
& $blender -b -noaudio -t 4 --factory-startup --python-exit-code 1 -P Art/Blender/cart.py -- --all --final
& $blender -b -noaudio -t 4 --factory-startup --python-exit-code 1 -P Art/Blender/city.py -- City_Trunk City_Trunk_Surface City_Stairs City_Ramp City_Bench --final
& $blender -b -noaudio -t 4 --factory-startup --python-exit-code 1 -P Art/Blender/city_proof.py -- --contacts
& $blender -b -noaudio -t 4 --factory-startup --python-exit-code 1 -P Art/Blender/city_proof.py -- --audit --review --final
& $blender -b -noaudio -t 4 --factory-startup --python-exit-code 1 -P Art/Blender/city_proof.py -- --final --reverse
```
