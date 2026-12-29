# Depot 9 dressing

The office window serves as the break area. The rota says the shift ends when relief arrives. The next sheet reports a missing relief officer. The broom, split returns crate and spent cases at scrap lead toward the repair bench and receiving lane. Most of the remaining yard stays open for approval of this corner.

## Review images

The camera is 165 cm above the yard in all four 2048 × 1152 Blender views. They use the shipped FBXs, the four material maps, the placement file and a subset of the surrounding yard. The cloud lighting, glass glow and ramp surface are approximations. Runtime labels, dynamic machinery and distant field dressing are omitted.

- [Office and break area](../Art/Renders/dress_office.jpg)
- [Repair and receiving area](../Art/Renders/dress_returns.jpg)
- [From scrap toward the shed](../Art/Renders/dress_scrap.jpg)
- [From the ramp approach](../Art/Renders/dress_ramp.jpg)
- [All 20 meshes at individual scales](../Art/Renders/dress_parts.jpg)

## Exports

Each folder under `Art/Export/Dress_*` contains one `SM_Dress_*.fbx` and four `T_Dress_*_<channel>.png` files. Total for the 20 unique meshes is 85,716 triangles. The 80 compressed PNGs occupy 40,532,479 bytes. This is source size, unrelated to cooked size or GPU residency.

| Mesh | Triangles | Map side (px) | Details |
| --- | ---: | ---: | --- |
| Dress_Bench | 8,872 | 2048 | Vice, stripped rifle on a mat, tools, oil tins and empty cans |
| Dress_Chest | 5,524 | 2048 | Rolling cabinet, open drawer, sockets and spanners |
| Dress_Cans | 4,656 | 2048 | Six closed cans marked EMPTY |
| Dress_Crates | 5,844 | 2048 | Three strapped timber returns with rope handles |
| Dress_Broken | 2,004 | 1024 | Open box with split front and loose boards |
| Dress_Tarp | 8,028 | 2048 | Wrapped pallet, four rope runs and hold tag |
| Dress_Generator | 6,488 | 2048 | Tubular frame, pull starter, sockets and loose lead |
| Dress_Coil | 2,308 | 1024 | Four turns of hose with ferrules |
| Dress_Jack | 4,732 | 2048 | Manual pallet truck, rollers and release lever |
| Dress_Chair | 6,316 | 2048 | Taped guard chair on five paired castors |
| Dress_Board | 4,284 | 2048 | Roofed staff board with pinned notices |
| Dress_Sign | 808 | 1024 | Freestanding near-miss warning |
| Dress_Tea | 5,910 | 2048 | Folding table, radio, kettle, paperwork and three mugs |
| Dress_Bin | 1,464 | 1024 | FILES bin overflowing with packaging |
| Dress_Sweep | 1,292 | 1024 | Full bucket and leaning push broom |
| Dress_Cone | 884 | 1024 | Two pale bands and a weighted foot |
| Dress_Drain | 1,020 | 1024 | Raised grate over a dark backing, no terrain cut |
| Dress_Spill | 418 | 1024 | Irregular glossy oil patch and separate dark drops |
| Dress_Paint | 176 | 1024 | Worn arrow and two flanking yellow stripes |
| Dress_Brass | 14,688 | 2048 | One drift of 216 simplified spent Case_556 shells |

Ground pivots, metres, +Z up, +X facing forward for signs and the bench. The truck forks and arrow point along +X. Each FBX contains one triangulated static mesh, UV0 and one material slot. No special shader is required. Use opaque materials, sRGB BaseColor, linear Roughness and Metallic, and tangent-space Normal with a single green-channel inversion for DirectX. UVs intentionally share atlas swatches across repeated pieces. Avoid using UV0 for baked lighting. Enable Nanite on import as with the scenery set.

Paint and Spill are upward-facing opaque faces. Keep the supplied 3.1 and 2.4 mm origin offsets and disable collision. No opacity mask, decal projection or depth bias is needed. Small disjoint pieces and thin surfaces warrant a distance check after Nanite import. The brass uses the radii and heights of the existing spent-case export, reduced to six sides with a dark mouth. It appears only at scrap. There is no mixed ammunition and no live cartridge dressing.

## Layout and limits

`Content/Data/dressing.json` contains 79 placements, including existing Barrel and Pallet instances. Of those, 33 request collision. Other props, markings and floor details are nonblocking. Positions are Unreal centimetres with yaw in degrees and uniform scale. For Blender previews use (x, −y, z) / 100 and negate yaw. Two loads sit at 14.66 cm on pallets.

`dress_layout.py` checks the saved file against the authored placements and verifies source anchors in WCScenery, WCYard and WCPile. It transforms mesh bounds into oriented footprints, checks every pair with overlapping heights, and compares all new footprints against 116 reserved regions. These include existing scenery, the shed stairs, player start, pile margin, full crane sweep, hopper, belt runs, sorter and hose envelopes, bay aisles and gaps, racks, ramps and walkway. The smallest new clearance to a protected gameplay region was **131.2 cm**, from the drift to the scrap drum envelope. Existing static scenery receives a separation check, with deliberate contact for supported loads.

The 120 cm test applies to new dressing. The original pallet at (−560, −1420) extends into the foot of the negative-Y ramp. An original drum at (−420, 1500) is also close to the opposite ramp. Both remain in WCScenery. No source changes, Unreal launch, asset import, collision cooking, runtime walkthrough or engine performance measurements were part of this pass. The footprint test cannot establish a traversable route through pre-existing obstacles.

## Rebuild and checks

Run from the project root in PowerShell with only one Blender process at a time. Local Python needs NumPy, OpenCV and Pillow. Lettering uses locally installed Windows fonts. The geometry script writes the inventory used by the atlas baker and layout checker. The final two render steps can be run independently after export.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup -noaudio -t 6 --python-exit-code 1 -P Art/Blender/dress.py --
python Art/Blender/dress_maps.py
python Art/Blender/dress_layout.py
python Art/Blender/dress_layout.py --check
& $blender -b --factory-startup -noaudio -t 6 --python-exit-code 1 -P Art/Blender/dress_proof.py -- sheet
python Art/Blender/dress_sheet.py --clean
& $blender -b --factory-startup -noaudio -t 6 --python-exit-code 1 -P Art/Blender/dress_proof.py -- final
```

The exporter reimports FBXs to check triangles, pivot, bounds, finite UVs and slot count. The baker reads each PNG back and compares it with its source buffer. The first review exposed a protruding crate under the tarp, a disconnected truck lever, crowded tools and a fragmented arrow. Revisions adjusted the cover and lashings, mounted the lever, separated the tools, restored the arrowhead, increased surface wear and turned the safety sign toward the scrap approach.

