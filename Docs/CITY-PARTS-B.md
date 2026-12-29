# Section B • Freight and drowned city

The existing mixed Pile and PileGround sets remain in use. No Field or FieldGround assets were made.

## Placement

Use Unreal centimetres below. All meshes use +X forward, +Z up. Ground mounts have Z 0 at contact. Each lens attaches to its parent at identity. Set emission on the separate lens material in Unreal. The warm pad lights share the pad atlas.

| Part | Attach relative to parent |
| --- | --- |
| Courier_Skiff | Put skid centre 8 cm above City_Pad origin |
| Courier_Fan × 4 | (220, 100, 112), (220, −100, 112), (−220, 100, 112), (−220, −100, 112) relative to skiff. Spin around local Z |
| Courier_Bin × 2 | (69, 0, 56), (−69, 0, 56) relative to skiff. Bed Z 15 and rim Z 85 relative to each bin. Corner fittings reach Z 90 |
| Courier_Skiff_Lens, Beacon_Lens, Fuel_Pump_Lens, Parts_Crate_Lens | Identity at parent origin |
| Baths | Open side faces Unreal −Y. Sign and diving board visible from that side |
| Overpass | Origin on ground at span centre. Underside Z 900. Road Z 980. Broken end +X |
| Bus_Wreck | Already lying on its side. Front +X |

The skiff aerial is offset to Blender Y −25 cm. The reimported tip mapped to Unreal Y +25 cm using the established (X, −Y, Z) conversion. On the Baths FBX, the central facade above the rubble had zero vertices on Unreal −Y and 1,190 on +Y. The loaded proof uses four reimported rotors and two reimported bins.

## Exports

One triangulated FBX, UV0 and one material slot per named directory under Art/Export. BaseColor is sRGB. Roughness, Metallic and tangent Normal are linear. Use the existing yard normal import convention. UV0 reuses swatches and is unsuitable for baked lightmaps. Baths and ruins have 4096 maps, all others 2048.

| Mesh | Triangles | Size in metres or mounting note |
| --- | ---: | --- |
| Courier_Skiff | 36,084 | 6 × 3.6 × 1.6 |
| Courier_Fan | 2,128 | Swept radius about 0.60, duct radius 0.63 |
| Courier_Skiff_Lens | 1,488 | Eight lamps |
| Courier_Bin | 3,984 | 1.3 × 1.3 × 0.9 |
| City_Pad | 4,320 | 6.6 × 4.4 × 0.08 |
| Fuel_Drum | 18,168 | 0.6 diameter × 0.9 |
| Beacon | 6,048 | 1.6 crossbar, 2.6 high |
| Beacon_Lens | 256 | Tripod origin |
| Fuel_Pump | 5,400 | 1.9 high |
| Fuel_Pump_Lens | 188 | Pump origin |
| Parts_Crate | 12,664 | 0.9 × 0.6 × 0.6 |
| Parts_Crate_Lens | 240 | Crate origin |
| Baths | 42,052 | 36 × 18 × 11 |
| Ruin_A | 97,016 | 24 × 14 × 15 |
| Ruin_B | 49,784 | 18 × 16 × 9 |
| Ruin_C | 106,532 | 30 × 14 × 20 |
| Overpass | 24,248 | 30 × 9, underside at 9 |
| Bus_Wreck | 32,488 | 11 long including debris |
| Water_Tower | 23,084 | 24 high |
| **19 unique meshes** | **466,172** | Excludes extra instances |

## Checks and limitations

All specified dimensions and heights passed within 0.0001 m after FBX round trip. A ray cast from Unreal Y −12 m at Z 3.85 m and X −4, 0 and +4 m passed through the opening and first hit the far wall at Y +8.23 m. Separate ray tests verified the roller tops at Z 0.56 m, stationary motor seats at Z 1.045 m, bin bed and rim, and the underside of the overpass. All 76 map files were read back during baking. The final disk audit checked file headers, dimensions, finite in-range UVs, single material slots, zero object origins and the presence of both proof views.

The review passes moved the skiff clamps off the blank plates, lifted pad lamps clear of housings and added grip recesses. The roadside revisions cleared the crate lamp, corrected the drum chime overlap and added hose ferrules. Architectural revisions broke up repeated fracture lines, added fire escapes, awnings and roof debris, opened the tower ladder landing, and pulled bus debris inside the 11 m envelope. The opposing views cover all four ruin elevations.

The buildings are distance scenery. Broken glazing uses opaque remnants and actual openings. Rubble and broken structural elements can intersect, and repeated material patches are visible up close. The pad lights have no independent emissive slot. Unreal import, collision, runtime lighting and in-engine viewing were left to the integration pass.

## Regeneration

Run from Art/Blender with the exact mesh names from the table as arguments. Finish each command before starting the next. Replace NAMES with the relevant space-separated names, including lens names when regenerating a group.

    python world_maps.py NAMES
    blender -b -noaudio --factory-startup -t 4 -P courier.py -- NAMES --final
    blender -b -noaudio --factory-startup -t 4 -P world_props.py -- NAMES --final
    blender -b -noaudio --factory-startup -t 4 -P cityworld.py -- NAMES --final --reverse
    blender -b -noaudio --factory-startup -t 4 -P courier.py -- --loaded --large
    blender -b -noaudio --factory-startup -t 4 -P world_kit.py -- --audit

The map script uses the local Python installation with NumPy, OpenCV, Pillow and the installed Impact font. The Blender scripts use wckit, dress primitives, scenery_io and the new world_kit helpers. Full and close views are in Art/Renders. Courier_Skiff_loaded.jpg shows the assembled courier on its pad.

