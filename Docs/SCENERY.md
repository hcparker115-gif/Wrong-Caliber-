# Scenery and pile assets

Blender 5.3.1, metres, Z up. Min and max are local XYZ bounds from fresh FBX imports, rounded to 0.01 mm. Each file contains one mesh with one material and UV0. Triangle counts are per mesh. The budget table includes separately exported companion parts in the parent total.

## Meshes

| Asset | Min XYZ (m) | Max XYZ (m) | Pivot | Triangles | Notes |
| --- | --- | --- | --- | ---: | --- |
| Pile_L0 | -0.55164 -0.58385 -0.01400 | 0.58499 0.55231 0.24515 | Ground below bed centre | 58,264 | 329 rounds. Mostly 5.56 with 9 mm and crushed cases. |
| Pile_L1 | -0.60075 -0.57778 -0.01400 | 0.61769 0.56929 0.24014 | Ground below bed centre | 43,890 | 193 rounds. 7.62, red 12 gauge, 5.56 and scrap. |
| Pile_L2 | -0.53935 -0.53765 -0.01400 | 0.58099 0.60799 0.24620 | Ground below bed centre | 17,440 | 70 rounds. Blue .50 tips, orange 40 mm and 7.62. |
| Rounds_556 | -0.02870 -0.00480 -0.00480 | 0.02870 0.00480 0.00480 | AABB centre | 288 | Uses M_Ammo_556 and the original 1024 maps. +X long axis. |
| Rounds_9mm | -0.01485 -0.00495 -0.00495 | 0.01485 0.00495 0.00495 | AABB centre | 264 | Uses M_Ammo_9mm and the original 1024 maps. +X long axis. |
| Rounds_12ga | -0.03340 -0.01092 -0.01120 | 0.03340 0.01092 0.01120 | AABB centre | 280 | Uses M_Ammo_12ga and the original 1024 maps. +X long axis. |
| Rounds_762 | -0.03550 -0.00600 -0.00600 | 0.03550 0.00600 0.00600 | AABB centre | 288 | Uses M_Ammo_762 and the original 1024 maps. +X long axis. |
| Rounds_50 | -0.06900 -0.01020 -0.01020 | 0.06900 0.01020 0.01020 | AABB centre | 288 | Uses M_Ammo_50 and the original 1024 maps. +X long axis. |
| Rounds_40mm | -0.04680 -0.02092 -0.02200 | 0.04680 0.02092 0.02200 | AABB centre | 300 | Uses M_Ammo_40mm and the original 1024 maps. +X long axis. |
| Rounds_Rail | -0.08800 -0.01707 -0.01800 | 0.08800 0.01707 0.01800 | AABB centre | 300 | Uses M_Ammo_Rail and the original 1024 maps. +X long axis. |
| Rounds_Junk | -0.02219 -0.00651 -0.01608 | 0.02219 0.00651 0.01608 | AABB centre | 270 | Uses M_Ammo_Junk and the original 1024 maps. +X long axis. |
| Container | -3.00300 -1.24292 0.00000 | 3.10900 1.24292 2.58800 | Ground at shell centre | 12,517 | Six metre class. +X doors, grey tintable body. Locking gear projects past door. |
| Shed | -1.78604 -3.16924 -0.01362 | 3.44900 3.00000 3.73775 | Ground at office centre | 10,588 | +X entrance. Bounds include stair, awning and downpipes. |
| Shed_Glass | 1.58400 -0.28500 1.51500 | 1.61200 1.96500 2.64500 | Same as Shed | 44 | Place at local zero. Warm window, use base colour as emissive. |
| FencePanel | -0.13450 -1.99950 0.00000 | 0.13450 1.99950 2.45150 | Ground at span centre | 6,600 | 4 m pitch along Y. Two crossed wire families, braces, rails and barbs. Opaque geometry. |
| LightMast | -0.40303 -1.02700 0.00000 | 0.51600 1.02700 9.00000 | Ground at mast axis | 5,008 | 9 m to lightning rod, three shielded heads facing down and +X. |
| LightMast_Lens | 0.11020 -0.93119 8.40785 | 0.35182 0.93120 8.70661 | Same as LightMast | 132 | Three panes. Drive emission and spot lights separately in game. |
| ReadyRack | -0.66700 -0.71394 0.00000 | 0.50811 0.71394 0.97700 | Ground at trough centre | 2,900 | Belt lip (-0.6665, 0, 0.75) feeds +X. Plain stencil plate on +X, about 0.75 × 0.19 m clear. |
| Lift | 0.00000 -0.71950 0.00000 | 1.74150 0.44460 1.71086 | Ground below infeed | 7,432 | Static. Feed (0, 0, 0.75), discharge (1.7415, 0, 1.6), travel +X. |
| Platform | -1.39400 -0.99893 0.00000 | 0.99800 0.99894 0.51100 | Ground under deck centre | 3,956 | 2 × 2 m deck at 0.5 m. Step extends 0.394 m towards -X. Keep gun mount clear of edge hardware. |
| Barrel | -0.29900 -0.29900 0.00000 | 0.29900 0.29900 0.88000 | Ground at drum axis | 5,023 | 200 L oil drum. Rolled hoops, dented shoulder, two bungs and curved lettering. |
| Pallet | -0.60059 -0.40583 0.00000 | 0.60059 0.40000 0.14660 | Ground at footprint centre | 2,332 | Four-way timber pallet. Splits, metal repairs, stamped blocks, exposed nail heads. |
| CarWreck | -2.12000 -1.04974 0.00000 | 2.18070 1.04974 1.36199 | Ground between axles | 13,988 | Original burnt saloon, nose +X, empty windows and rims, buckled roof and hood. Static. |
| DeadTree_A | -2.24382 -1.61900 -0.02400 | 3.22475 2.11974 8.74303 | Ground at root flare | 8,755 | Tall forked snag, slightly buried roots. |
| DeadTree_B | -1.46344 -1.84429 -0.02400 | 2.41770 2.04690 6.87085 | Ground at root flare | 6,855 | Shorter windswept snag with a broken leader, roots sink into terrain. |
| Pylon | -2.44848 -2.95287 -0.00050 | 2.48558 6.16962 19.36859 | Ground at tower base | 5,084 | Distant leaning lattice tower with a severed wire. No spans to neighbouring towers. |
| Terminal | -0.41791 -0.33538 0.00000 | 0.41755 0.33538 1.61100 | Ground at post base | 7,145 | Requisition station. Controls and curved screen face +X. |
| Terminal_Screen | 0.14200 -0.26100 1.20800 | 0.17294 0.16300 1.52800 | Same as Terminal | 600 | Separate CRT. UV0 uses the full display from lower left to upper right, suitable for a live UI. |

## Triangle budgets

| Asset group | Actual | Limit |
| --- | ---: | ---: |
| Pile_L0 | 58,264 | 60,000 |
| Pile_L1 | 43,890 | 60,000 |
| Pile_L2 | 17,440 | 60,000 |
| Rounds_556 | 288 | 300 |
| Rounds_9mm | 264 | 300 |
| Rounds_12ga | 280 | 300 |
| Rounds_762 | 288 | 300 |
| Rounds_50 | 288 | 300 |
| Rounds_40mm | 300 | 300 |
| Rounds_Rail | 300 | 300 |
| Rounds_Junk | 270 | 300 |
| Container | 12,517 | 25,000 |
| Shed + Shed_Glass | 10,632 | 40,000 |
| FencePanel | 6,600 | 12,000 |
| LightMast + LightMast_Lens | 5,140 | 12,000 |
| ReadyRack | 2,900 | 12,000 |
| Lift | 7,432 | 15,000 |
| Platform | 3,956 | 8,000 |
| Barrel | 5,023 | 6,000 |
| Pallet | 2,332 | 3,000 |
| CarWreck | 13,988 | 30,000 |
| DeadTree_A | 8,755 | 12,000 |
| DeadTree_B | 6,855 | 12,000 |
| Pylon | 5,084 | 6,000 |
| Terminal + Terminal_Screen | 7,745 | 15,000 |

## Seamless materials

Texture sets only. Each square covers one repeat. No mesh, pivot or triangle count applies.

| Asset | Coverage | Notes |
| --- | --- | --- |
| PileGround_L0 | 2 × 2 m | Top projection of the surface mix at 2.5× scale. |
| PileGround_L1 | 2 × 2 m | Top projection of the packed mix at 2.5× scale. |
| PileGround_L2 | 2 × 2 m | Top projection of the deep mix at 2.5× scale. |
| Ground_Yard | 4 × 4 m | Concrete slabs, saw cuts, crazing, aggregate, oil. |
| Ground_Field | 4 × 4 m | Churned mud, tread, boot prints, straw and wet hollows. |
| Metal_Painted | 2 × 2 m | Grey panel paint, scuffs and rusty edges. Tint the base colour. |
| Hose | 1 × 1 m | Ribbed rubber, metal bands. U along spline, V around circumference. |

## Import and placement

- Files live in `Art/Export/<asset>/`. Meshes use `SM_<asset>.fbx`. All new four-map sets use `T_<asset>_BaseColor.png`, `_Roughness.png`, `_Metallic.png` and `_Normal.png` at 2048². Loose rounds contain FBX only. Bind the matching existing Ammo maps in Unreal.
- Read base colour as sRGB. Read the scalar maps as linear. Tangent normals use Blender +Y. Convert the green channel once when importing for a DirectX convention. Keep the tiling sets on wrap sampling.
- The pile is an overlapping surface dressing for a diggable heightfield. Use the matching PileGround material beneath it, align local Z to the terrain normal and vary yaw. The bed tapers below zero at the edge, with no underside. The atlas deliberately shares UVs between repeated rounds. Avoid automatic lightmap generation from these overlaps.
- The round placement solver settles sampled lower envelopes against a height grid and tries multiple positions and pitches. This approximates resting contacts. Intersections and small unsupported spans are possible, particularly around bent cases. The underlayer is a procedural top projection with depth-derived normals. It has no parallax.
- The simplified moving rounds project onto connected UV islands of the original Ammo FBXs. Their painted tips and original texture sets are preserved. Small bevels and the 12 gauge ribbing lose definition at close range.
- Keep separate panes at their parent's transform. Set emissive intensity and lights in Unreal. The CRT is a blank green face for a render target. The other exported scenery meshes are static. No collisions, animations or game code are supplied.
- The field has a repeating track direction. Break up obvious repetition over large areas with landscape blending. The fence uses crossing wire runs in two planes. The tree branch junctions use overlapping tapered limbs and the pylon is intended for distance.

## Visual review

Full and detail views informed two revisions before final inspection. The practical changes were as follows.

| Set | First review and changes | Second review and changes |
| --- | --- | --- |
| Clumps | Reduced excessive stacking, varied ring counts and corrected stretched brass. | Rebalanced the large rounds, adjusted the depth envelope and added tarnish. The final bake also follows the bend when testing scrap contacts. |
| Pile ground | Defined case ends, primers and nose contours. | Improved red ribbing, dark mouth bands and contact shading. |
| Loose rounds | Refined the ogives, shoulder profiles and source-island selection. | Corrected narrow UV projections, the 40 mm driving band and framing. |
| Yard and mud | Broke up dominant stains, clarified ruts and restored soil relief. | Tuned spalled edges, wet patches and boot tread contrast. |
| Paint and hose | Strengthened streaks, panel edges and coupling hardware. | Broadened scratches, detailed band catches and reduced rib distortion. |
| Container and shed | Added fork pockets, lock hardware, vents, canopy and services. | Added capacity lettering, jambs, sign hardware, window slats and stair supports. |
| Fence and mast | Added tension clips, barbed strands, wiring and a service box. | Seated wires on rails, added anchors, ground lead and lightning rod. |
| Rack and lift | Reinforced walls, added handles, motor cooling and return hardware. | Seated inlet edges, detailed braces and fastened drive parts. |
| Platform, drum and pallet | Moved step brackets, dented and marked the drum, added timber grain and splits. | Added tie plates, aged the enamel, detailed bungs and fasteners and triangulated plank cuts. |
| Wreck | Opened up the hood, headlights and cabin detail. | Buckled the roof, grounded the rear seat and added damaged wiring. |
| Trees and pylon | Changed crowns, reduced branch highlights and added lattice bracing. | Added broken branches, root ridges, insulator hardware and wire supports. Renormalised the baked bark maps after readback. |
| Terminal | Added speaker slots, controls, vent panels and a cable. | Closed the post joint, added a nameplate, bezel lights and tray edging. |

## Rebuild and checks

From the project root use Blender 5.3.1 in background mode with factory startup. The local Python on PATH needs NumPy and OpenCV for procedural maps and readback.

```
blender -b --factory-startup --python-exit-code 1 -P Art/Blender/pile.py -- clumps --final
blender -b --factory-startup --python-exit-code 1 -P Art/Blender/pile.py -- tiles --final
blender -b --factory-startup --python-exit-code 1 -P Art/Blender/pile.py -- loose --final
blender -b --factory-startup --python-exit-code 1 -P Art/Blender/ground.py -- --final
blender -b --factory-startup --python-exit-code 1 -P Art/Blender/yard.py -- --final
blender -b --factory-startup --python-exit-code 1 -P Art/Blender/scenery_audit.py
```

Pass individual parent names to yard.py to rebuild a subset. The common kit supplies studio lighting, material bakes and FBX export. scenery_maps.py adds periodic raster operations. scenery_io.py handles mapped meshes, render pairs and FBX checks. scenery_audit.py reads the exports back and writes this inventory.

Full and detail renders are in `Art/Renders/<asset>.jpg` and `<asset>_close.jpg`. Every repeating material also has a `_tile.jpg` straight-down 3 × 3 check. The audit checks file dimensions, normal lengths, UV presence and finite values, mesh counts, material slots, bounds and budgets. Edge changes for each tiling channel are printed relative to differences between interior pixels. Small or infrequent features can change those ratios. The renders were inspected separately. No Unreal import or frame-time benchmark was run.
