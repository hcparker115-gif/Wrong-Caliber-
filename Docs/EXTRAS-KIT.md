# Wrong Caliber / Eight travellers

Each adult has one skinned mesh at each distance, with integrated equipment, a closed face covering and two material slots. The exports use the [53-bone Hero3 hierarchy](../Art/ExportExtras/Skeleton.json). The native scenes contain all 22 actions. The armature is selected and the scene opens on Waiting.

[Full cast](../Art/Concepts/Extras/EX_Cast.png) · [Three idle poses](../Art/Concepts/Extras/EX_Idles.png) · [Front and side silhouettes](../Art/Concepts/Extras/EX_Silhouettes.png) · [40 m camera strip](../Art/Concepts/Extras/EX_40m.png) · [Original drawing](../Art/Concepts/Characters/extras.png)

Read A through H from left to right. The idle rows show Waiting, Leaning and Talking. The silhouette rows use the same stance at the same orthographic scale. The 40 m view is a 3,840-pixel-wide horizontal strip with a 90-degree horizontal field of view.

## Meshes

The name links to the main FBX. Import the three sibling files ending in `_LOD1`, `_LOD2` and `_LOD3` as reductions of the same mesh. All dimensions include gear in the bind pose. Values are depth X, width Y and height Z in centimetres. The last column gives the body and equipment colour maps.

| Character | X / Y / Z | LOD0 | LOD1 | LOD2 | LOD3 | Overalls / Foundry |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| [EX_A_Trader](../Art/ExportExtras/EX_A_Trader/SK_EX_A_Trader.fbx) | 52.57 / 79.13 / 178.06 | 88,600 | 44,000 | 17,906 | 6,054 | BaseColor / BaseColor |
| [EX_B_Loader](../Art/ExportExtras/EX_B_Loader/SK_EX_B_Loader.fbx) | 46.85 / 79.78 / 183.81 | 88,600 | 44,014 | 17,902 | 5,862 | BaseColor / BaseColor |
| [EX_C_Toll](../Art/ExportExtras/EX_C_Toll/SK_EX_C_Toll.fbx) | 45.4 / 79.18 / 179.55 | 88,600 | 43,812 | 17,412 | 5,942 | Ink / BaseColor |
| [EX_D_Gunner](../Art/ExportExtras/EX_D_Gunner/SK_EX_D_Gunner.fbx) | 44.24 / 78.62 / 194.0 | 88,470 | 43,658 | 17,800 | 6,934 | Peat / Sacking |
| [EX_E_Pilot](../Art/ExportExtras/EX_E_Pilot/SK_EX_E_Pilot.fbx) | 81.35 / 79.13 / 178.19 | 88,600 | 43,930 | 17,800 | 5,948 | BaseColor / BaseColor |
| [EX_F_Keeper](../Art/ExportExtras/EX_F_Keeper/SK_EX_F_Keeper.fbx) | 59.49 / 94.36 / 185.66 | 88,156 | 44,318 | 17,634 | 5,910 | BaseColor / BaseColor |
| [EX_G_Diver](../Art/ExportExtras/EX_G_Diver/SK_EX_G_Diver.fbx) | 62.48 / 86.92 / 182.33 | 88,600 | 44,272 | 17,834 | 5,990 | BaseColor / Salvage |
| [EX_H_Hermit](../Art/ExportExtras/EX_H_Hermit/SK_EX_H_Hermit.fbx) | 78.19 / 93.78 / 191.67 | 88,598 | 44,224 | 17,788 | 6,324 | Peat / Foil |

## Materials

Use the [Overalls atlas](../Art/ExportExtras/Maps/Overalls/) at 4096 square in slot 0 and the [Foundry atlas](../Art/ExportExtras/Maps/Foundry/) at 2048 square in slot 1. One UV channel serves both slots. Use `T_<atlas>_<colour>.png` from the table as sRGB base colour. The default material names are `EX_Overalls` and `EX_Foundry`. Dye variants append an underscore and the colour name.

Use linear `Normal`, `Roughness` and `Metallic` from the same atlas. The hermit's Foundry slot uses `Foil_Normal`, `Foil_Roughness` and `Foil_Metallic`. The normals follow Blender's tangent convention. In a DirectX material invert green once. The optional Paint masks are black. Equipment colours are fixed. The smoky glass and amber tint are opaque. Texture links in the native scenes rely on the relative project folders.

## Idle loops

The [animation folder](../Art/ExportExtras/Anim/) adds three in-place clips at 30 fps. Associate these with the same skeleton as the [existing nineteen clips](../Art/ExportHero3/Anim/). Each file includes the repeated end pose. The [clip list](../Art/ExportExtras/Clips.json) gives intervals and travel speed in cm/s. The [FBX readback](../Art/ExportExtras/IdleReadback.json) records samples including the endpoint.

| Clip | Seconds | Samples | Staging |
| --- | ---: | ---: | --- |
| A_Waiting | 5 | 151 | Weight shift and a glance, hands free |
| A_Leaning | 6 | 181 | Right wrist near local X +26, Y -45.9, Z 106.6 cm. Start with a rail about 100 cm high and allow for gauntlet thickness. Supply the support in the level. |
| A_Talking | 4 | 121 | Alternating open gestures with the head following the beat |

## Review files

| ID | Blender scene | Drawing comparison | Close-ups | Skin checks | Reopen |
| --- | --- | --- | --- | --- | --- |
| A | [Trader](../Art/Blender/Scenes/EX_A_Trader.blend) | [Figure](../Art/Concepts/Extras/EX_A_Trader_vs_Concept.png) | [Head, glove and fit](../Art/Concepts/Extras/EX_A_Trader_Details.png) | [Views and idles](../Art/ExportExtras/EX_A_Trader/Checks.json) | [FBX](../Art/ExportExtras/EX_A_Trader/Reopen.json) |
| B | [Loader](../Art/Blender/Scenes/EX_B_Loader.blend) | [Figure](../Art/Concepts/Extras/EX_B_Loader_vs_Concept.png) | [Head, glove and fit](../Art/Concepts/Extras/EX_B_Loader_Details.png) | [Views and idles](../Art/ExportExtras/EX_B_Loader/Checks.json) | [FBX](../Art/ExportExtras/EX_B_Loader/Reopen.json) |
| C | [Toll](../Art/Blender/Scenes/EX_C_Toll.blend) | [Figure](../Art/Concepts/Extras/EX_C_Toll_vs_Concept.png) | [Head, glove and fit](../Art/Concepts/Extras/EX_C_Toll_Details.png) | [Views and idles](../Art/ExportExtras/EX_C_Toll/Checks.json) | [FBX](../Art/ExportExtras/EX_C_Toll/Reopen.json) |
| D | [Gunner](../Art/Blender/Scenes/EX_D_Gunner.blend) | [Figure](../Art/Concepts/Extras/EX_D_Gunner_vs_Concept.png) | [Head, glove and fit](../Art/Concepts/Extras/EX_D_Gunner_Details.png) | [Views and idles](../Art/ExportExtras/EX_D_Gunner/Checks.json) | [FBX](../Art/ExportExtras/EX_D_Gunner/Reopen.json) |
| E | [Pilot](../Art/Blender/Scenes/EX_E_Pilot.blend) | [Figure](../Art/Concepts/Extras/EX_E_Pilot_vs_Concept.png) | [Head, glove and fit](../Art/Concepts/Extras/EX_E_Pilot_Details.png) | [Views and idles](../Art/ExportExtras/EX_E_Pilot/Checks.json) | [FBX](../Art/ExportExtras/EX_E_Pilot/Reopen.json) |
| F | [Keeper](../Art/Blender/Scenes/EX_F_Keeper.blend) | [Figure](../Art/Concepts/Extras/EX_F_Keeper_vs_Concept.png) | [Head, glove and fit](../Art/Concepts/Extras/EX_F_Keeper_Details.png) | [Views and idles](../Art/ExportExtras/EX_F_Keeper/Checks.json) | [FBX](../Art/ExportExtras/EX_F_Keeper/Reopen.json) |
| G | [Diver](../Art/Blender/Scenes/EX_G_Diver.blend) | [Figure](../Art/Concepts/Extras/EX_G_Diver_vs_Concept.png) | [Head, glove and fit](../Art/Concepts/Extras/EX_G_Diver_Details.png) | [Views and idles](../Art/ExportExtras/EX_G_Diver/Checks.json) | [FBX](../Art/ExportExtras/EX_G_Diver/Reopen.json) |
| H | [Hermit](../Art/Blender/Scenes/EX_H_Hermit.blend) | [Figure](../Art/Concepts/Extras/EX_H_Hermit_vs_Concept.png) | [Head, glove and fit](../Art/Concepts/Extras/EX_H_Hermit_Details.png) | [Views and idles](../Art/ExportExtras/EX_H_Hermit/Checks.json) | [FBX](../Art/ExportExtras/EX_H_Hermit/Reopen.json) |

## Validation

All eight native scenes reopened with one skinned mesh, 22 actions and their image files present. All 32 mesh FBXs and all three animation FBXs reopened in fresh Blender scenes with the expected bone names and parents. Mesh readback matched the triangle counts, UV channel and material order. The maximum number of influences was four. Counts were zero for unweighted or unnormalised vertices, boundary edges, non-manifold edges and vertices, inconsistent winding, reversed closed shells and zero-area triangles. Each mesh combines multiple closed shells, including the fittings.

The LOD0 probe used backface culling at 608 × 704 across eight bearings and three elevations. The 45 poses were bind and two samples for each of 22 clips. Across 8,640 views, zero pixels exposed the internal probes in the head, throat, torso, waist, shoulders, elbows, wrists, knees or ankles. The test distinguishes the world behind a real opening, such as a sieve hole, from an exposed body probe. It samples these regions and poses only.

The separate triangle-intersection sweep evaluated all 453 samples of the new idles on each character. Across 3,624 character frames, the tagged hands, lower free hems and hanging equipment had zero crossings against the legs and boots. Loop closure measured 0 mm at the head, wrists as tracked by the hand bones, and pelvis. The test excludes sewn contacts, the inside of the waistband and arbitrary prop-to-prop contact. The nineteen shared action clips received the sampled daylight test only. No Unreal import or in-game validation was performed.

## Differences from the drawings

The trousers, boots and glove patterns recur across the crew. Most of the distinction comes from the headgear, outerwear and carried tools. The group idle sheet predates a UV adjustment on the diver's brass collar. The individual comparisons and full cast sheet use the final mapping.

- A wears a measuring balance on a bracket so both hands can gesture. Its pans do not swing independently.
- B carries the lunch pail on the harness. The rear springs and the wide yoke give the strongest profile.
- C parks the crank and ledger at the body. The vented coat follows the thighs. Check the lower panels when seated or climbing.
- D uses a reinforced sack vest. The stitched sacks are firmer and the reflector glass is darker than in the drawing.
- E has a fixed, wind-swept scarf and dispatch case. The scarf retains its silhouette indoors. The profile is more distinctive than the straight-on outline at 40 m.
- F uses sculpted locks instead of fine flyaway hair. One drawer on each wrist stays open. The shoulder straps are stiffer than in the drawing.
- G has rigid, perforated scoop mitts. Finger animation stays inside the scoops. Weapon grips and hand props would require a separate fitting pass.
- H has wider arm openings for gestures. The strainer and spoon fringe follow the garment. The foil, chains and long apron have no secondary simulation, so check clearance before using deep crouches or seated poses.

## Rebuilding

The [scripts](../Art/Blender/Extras/) read the existing Hero3 scenes, maps, motion solver and daylight rasterizer. The build needs Blender 5.3, Python with NumPy and OpenCV, Windows PowerShell with System.Drawing and the Hero3 probe executable built from [raster.cpp](../Art/Blender/Hero3/raster.cpp) at `%TEMP%/wc3/probe.exe`. Run these commands in the Extras script directory. The launcher waits for Blender to be idle and uses a silent five-thread background process at idle priority.

```powershell
python -B run.py maps maps_sacking maps_foil library Aall Call reopenAC Ball Dall Eall Fall Gall Hall reopenBDEFGH line
powershell.exe -NoProfile -ExecutionPolicy Bypass -File plates.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File index.ps1
python -B report.py
```

The [validation index](../Art/ExportExtras/Validation.json) contains the actual mesh file sizes in bytes, triangle counts and test totals.
