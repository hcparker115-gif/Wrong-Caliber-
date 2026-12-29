# Wrong Caliber | Bay fills, issue crates and wall saddles 5

Sizes and offsets are **Unreal centimetres**. Rotations are **Pitch, Yaw, Roll** in degrees. Blender uses metres, +X forward and Z up. The project import reverses Blender Y. All placements below are relative to the named parent and use unit scale unless specified.

Each stem has one mesh, one opaque material and one UV set. Its folder `Art/Export/<stem>/` contains `SM_<stem>.fbx` and four 2048 × 2048 maps named `T_<stem>_{BaseColor,Normal,Roughness,Metallic}.png`. Use the usual normal and mask packing pass. Bounds include the bolts, latches and projecting rounds. Counts come from fresh FBX imports.

| Stem | X × Y × Z (cm) | Triangles | Pivot / contents |
|---|---:|---:|---|
| Heap_556 | 157 × 187.4 × 94.90 | 8,936 | Floor centre, 91 modeled rounds |
| Heap_9mm | 157 × 187.4 × 95.01 | 8,946 | Floor centre, 135 modeled rounds |
| Heap_12ga | 157 × 187.4 × 94.74 | 8,960 | Floor centre, 83 modeled shells |
| Heap_762 | 157 × 187.4 × 95.27 | 8,936 | Floor centre, 91 modeled rounds |
| Heap_50 | 157 × 187.4 × 95.08 | 8,936 | Floor centre, 91 modeled rounds |
| Heap_40mm | 157 × 187.4 × 94.99 | 8,832 | Floor centre, 46 modeled rounds |
| Heap_Rail | 157 × 187.4 × 95.12 | 8,856 | Floor centre, 24 modeled darts |
| Issue_556 | 63.84 × 113.4 × 20 | 28,002 | Base centre, ten rounds |
| Issue_9mm | 63.84 × 113.4 × 20 | 27,560 | Base centre, ten rounds |
| Issue_12ga | 63.84 × 113.4 × 20.08 | 27,042 | Base centre, ten shells |
| Bare_12ga | 97.65 × 5.68 × 15.5 | 27,436 | Original bore above grip |
| Turret_Clamp_T1 | 57.41 × 54 × 20.61 | 4,684 | Auto_Base, padded jaws |
| Turret_Clamp_T2 | 57.41 × 54 × 27.51 | 4,772 | Auto_Base, concrete shoe |
| Turret_Clamp_T3 | 57.41 × 54 × 26.23 | 6,068 | Auto_Base, rail and angled lip |
| Turret_Clamp_Stripe | 0.4 × 29.8 × 4 | 108 | Auto_Base, neutral tint plate |

## Stockpile bay

Parent one heap to `Bay` at **(−3, 0, 103.1)** with rotation **(−7.04738°, 0°, 0°)**. Scale in **local Z** from 0.1 to 1. The low end faces the outlet at +X. Hide at zero. The pitch follows the liner's 0.123 radian slope. A level placement at the lip hid almost the entire load at 10% fill in the first pass.

The measured centreline liner runs from Z 112.56 at X −77 to Z 93.77 at X 75. The flat bottom sits about 3 mm into the liner. The back face of the bay interior is at X −86.5 and the cheek caps begin near X 79.5. At floor level the heap spans roughly X −80.91 to 74.91. Its edges at Y ±93.7 leave about 4.25 cm to the skirting at ±97.95. The clipped corners clear the tie posts. The converging steel fillets cover the outer edges as the load falls.

Each bed uses three ray projections of its corresponding `Ammo_*` mesh with its own UVs and maps. The bake composites those projections by depth. The projecting rounds use reduced profiles sampled from that mesh, or the existing `Rounds_Rail` reduction of `Ammo_Rail`. The dark rail sabot has one muted cyan band. The heap UVs reuse swatches for the repeated geometry. The extra rounds compress with the bed at low fill.

## Issue bench

Use the following transforms **relative to each crate**. The crate FBX contains the insert, hardware and ten seated rounds. The gun is a separate game component. The muzzle points along Unreal +Y, and the sights face −X.

| Crate | Separate gun | Location X, Y, Z (cm) | Pitch, Yaw, Roll (degrees) |
|---|---|---|---|
| Issue_556 | Bare_556 | (−9.4, −17.5, 17.3) | (0, 90, 90) |
| Issue_9mm | Bare_9mm | (−5.2, −13, 16.29) | (0, 90, 90) |
| Issue_12ga | Bare_12ga | (−5.2, −15.4, 17.34) | (0, 90, 90) |

The backing is at Z 14.5 and the foam face at Z 17.4. Each cut follows the projected gun silhouette with about 8 mm clearance and two finger scoops. The open crate lets the 5.56 charging handle reach Z 22. The initial proof had an inverted inventory slip and a broad empty area beside the pistol. The revised slip faces the reader and the pistol insert has removable end blocks.

The original `Bare_12ga` joined three independently packed UV sheets. The shell paint printed across the furniture and barrels. The replacement repacks the joined mesh before baking the dark oiled walnut and blued steel. Its original origin, geometry, scale and triangle count are retained. Regenerate it with `parts5.py`. The earlier `bare.py` still uses the old overlapping sheets. The existing handheld body, slide and magazine were reimported together and already showed the intended colours, so `H12_1` was left alone. The existing `Bare_556` and `Bare_9mm` show stray bright finish patches in the assembled proofs and were left unchanged.

## Parapet mount

Place the tier's saddle and one shared `Turret_Clamp_Stripe` **at identity under the fixed Auto_Base datum**, independent of the yaw fork. The datum is (16, MountY, 276) in yard space. The two sockets are at Y ±100 from the section centre. The underside of the 46 × 46 octagonal base is flat at local Z 0. The saddle plate meets it there. Its four outer fasteners stand 1.21 above that plane, outside the base. The extra depth to 57.41 includes the yard-side jaw and bolt heads required to reach behind the offset wall. Tint only the neutral strip on −X. Its centre is (−33.2, 0, −6.5) and its visible band is 4 high.

A downward ray at the pivot can miss the bearing surface. Gaps below are vertical distances from Z 276 to the actual supports. The sandbag peaks were sampled under the base on a 0.5 × 1 cm grid. The two values follow Unreal section-local Y **+100, −100** respectively.

| Wall | Measured upper profile in section space | Gap before saddle | Grip |
|---|---|---|---|
| Wall_T1 | Rounded upper bags span X −13.92 to 14.24 and −12.59 to 14.60 at Z 265. Thickness 28.16 and 27.19. Peaks Z 275.47 and 274.52. | 0.53 and 1.48 to peaks. At X 0 the gaps are 1.59 and 3.32. X 16 clears the bags. | Padded crossbar and paired jaws compress the fabric. |
| Wall_T2 | Stem X −14 to 13, thickness 27. Chamfered cap at Z 264, usually X −10 to 7, chipped to X 3.41 at the +100 socket. | 12 to cap. X 16 clears the concrete. The lifting eyes are outside the footprint. | A rigid shoe spans the sound part of the crown. Long jaw pads reach below the chamfers. |
| Wall_T3 | Rear rail spans X −3.5 to 3.5, Z 257 to 263. The separate leaning plate is about 3.3 thick horizontally. The rounded lip reaches Z 262.30 at X 28.5. | 13 to rail, 13.70 to lip, 31.62–31.63 directly at X 16 where the plate is at Z 244.37–244.38. | A channel holds the rail and angled jaws follow the lip. |

The first steel proof buried the bolt heads in the bend. The revised pins follow the slope. Two narrow retaining lips frame the tint plate on every saddle.

## Regeneration and checks

Run from the project root, one Blender process at a time. The raster and outline steps use the existing system Python with NumPy and OpenCV. The shared kit is unchanged.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b -noaudio --factory-startup --python-exit-code 1 -P Art/Blender/parts5.py -- Bare_12ga Issue_556 Issue_9mm Issue_12ga --final
& $blender -b -noaudio --factory-startup --python-exit-code 1 -P Art/Blender/parts5.py -- Turret_Clamp_Stripe Turret_Clamp_T1 Turret_Clamp_T2 Turret_Clamp_T3 --final
& $blender -b -noaudio --factory-startup --python-exit-code 1 -P Art/Blender/parts5.py -- Heap_556 Heap_9mm Heap_12ga Heap_762 Heap_50 Heap_40mm Heap_Rail --final
& $blender -b -noaudio --factory-startup --python-exit-code 1 -P Art/Blender/parts5.py -- --audit --contacts
```

Use `--measure` for the source cross sections. Omit `--final` for smaller draft renders. Heap drafts regenerate the maps unless `--cached` is supplied. The second heap pass reduced the metal glare, raised the shoulders and allowed for the projecting rounds when setting crest height.

The disk audit checked all 15 FBXs for a zero pivot, bounds, triangulation, one material and finite UV0 within the unit square. It checked all 60 maps and the 1440 × 900 final views. Each underside has 104 downward-facing floor triangles at Z 0. On reimport, lowering each seated gun or base by 0.1 mm produced contact and raising it by 0.1 mm cleared the supporting mesh. Every clamp also intersected the intended wall at both sockets. These are Blender fit checks. Unreal and the game were not launched.

In `Art/Renders`, the main `Issue_*.jpg` views show the guns in place. The `_empty` views show the cuts and `_close` shows the ammunition. Heap `_bay` views show full loads and `Heap_556_low.jpg` shows 10%. Clamp `_close` and `_front` views show the two sides in place. See `Bare_12ga_before.jpg`, `Bare_12ga.jpg` and `H12_1_parts5_check.jpg` for the finish comparison.

