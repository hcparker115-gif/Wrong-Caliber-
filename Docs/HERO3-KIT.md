# Working party 01 · Second Wind · finishing pass

[Figure and painting](../Art/Concepts/Hero/Hero3_vs_Concept.png) · [Head and painting](../Art/Concepts/Hero/Hero3_head_vs_Concept.png) · [Twelve details](../Art/Concepts/Hero/Hero3_Details.png) · [Motion](../Art/Concepts/Hero/Hero3_Motion.png) · [Five folds](../Art/Concepts/Hero/Hero3_Folds.png) · [Blender scene](../Art/Blender/Scenes/Hero3.blend) · [Interchange](../Art/ExportHero3/)

This review covers the respirator worker from [approved design 01](../Art/Concepts/Hero/masks.png). Designs 02–05 remain on hold. The base has no face or hidden naked body. The knitted liner covers the full head and neck. The exposed forearms tuck into the rolled sleeves and gloves. The suit reads as one garment across two existing slots. Boiler and Drill run into the same concealed waist seam inside the belt. This preserves the original swap boundary. The yoke and sleeves now use the same vertex loops around two cut armholes.

### Earlier fitting references (second pass)

[Full back](../Art/Concepts/Hero/Hero3_Back.png) · [Arm down](../Art/Concepts/Hero/Hero3_Relaxed.png) · [Arm forward](../Art/Concepts/Hero/Hero3_Reach.png) · [Arm overhead](../Art/Concepts/Hero/Hero3_Shoulder.png) · [Seat in crouch](../Art/Concepts/Hero/Hero3_Seat.png) · [Front in crouch](../Art/Concepts/Hero/Hero3_Crotch.png) · [Knee from behind](../Art/Concepts/Hero/Hero3_KneeBack.png) · [Rear pouch mounting](../Art/Concepts/Hero/Hero3_PouchRear.png) · [Inside of pouch and belt, isolated](../Art/Concepts/Hero/Hero3_PouchInside.png)

## Inspect the kit

Open the scene in Blender 5.3 with the relative Maps directory intact. F12 renders the presentation pose. Select Armature and choose an A_ action in the Action Editor for motion. The first-person meshes and the S_ attachment helpers start hidden. The ground is for contact shadows only. Keep the ground, helper objects, camera and lights out of game assets.

[Three-view design](../Art/Concepts/Hero/Hero3_reference.png) · [First-person parts](../Art/Concepts/Hero/Hero3_FP.png) · [Compact receiver fit](../Art/Concepts/Hero/Hero3_FP_Receiver.png) · [Motion proof](../Art/Concepts/Hero/Hero3_Motion.png)

Each dressed part has a separate skinned mesh, four FBXs and a matching S_ helper in the scene. The suffix _r means the worker’s right, seen at the left of the frontal drawing. The [socket manifest](../Art/ExportHero3/Sockets.json) records the bone, atlas and bind-space point in millimetres. Use a shared pose for skinned pieces. The points are assembly guides for attachments. Applying their offsets again to the skinned meshes would move them twice. UE socket objects and materials still need to be created during integration.

| Assembly | Parts | Mount and dependencies |
| --- | --- | --- |
| Shared base | Hood, Boiler, Drill | Keep Hood under the head kit. Boiler includes sleeves, collar, undershirt and forearms. Drill extends behind the belt. |
| Head | HardHat, Lamp | Both follow head. The lamp sits in the bracket on the brim. Its three slots are Head_Surface, Head_LampGlow and Head_LampGlass. |
| Eye protection | Goggles | Head. Two separate convex smoked windows share Head_SmokeGlass. |
| Breathing set | Respirator, Filter_r, Filter_l | Head. Each cap has 61 recessed, through-cut bores over a backing screen. Keep the respirator under either filter. |
| Hands and feet | Glove_r, Glove_l, Boot_r, Boot_l | Hand and finger chains, then foot and ball. Replace whole gloves or boots to retain cuff and ankle coverage. |
| Load carriage | Belt, Sling, Pouch | Belt and pouch follow pelvis. The sling follows the spine over the right shoulder to the opposite rear waist. |
| Loose equipment | Cup, Clip, Chain, Rag | A new outboard hook runs through the mug handle. Its complete rolled lip sits clear of the strap. The belt clip holds the chain, which carries the rag. The chain and mug pivot independently. The rag follows the last link. A separate lift rocks the pouch and mug clear of the thigh on early swing. The named sockets retain their original bind positions. |
| View model | FP_Boiler, FP_Hide | Both use the same atlases as the dressed figure, in receiver space. Hide both third-person arms when using the view model. Use the right half alone for a pistol. |

The model uses +X forward and Z up. The 53-bone armature retains root, pelvis, spine_01 to spine_03, neck_01, head, paired clavicle, upperarm, lowerarm, hand, thigh, calf, foot and ball, with index, middle, ring, pinky and thumb chains. Each finger has three joints. The generated left and right view-model groups follow hand_l and hand_r at the existing gun datum. The right hand clears the mug in Idle and on entry to Wave, Point and Fall. The presentation pose places the right fingers behind a slanted welt cut into the right front trouser panel. The cloth rises by up to 10.6 mm along the lip and turns back into a recessed lining. The left thumb rests beside the buckle. The compact proof offsets the firing hand by −1 mm in X and −16 mm in Z. The receiver is a fit reference only.

## Finish and construction

The [build scripts](../Art/Blender/Hero3/) cut five garment panels around independent collision forms. Blender cloth ran for 16 frames with pinned hems, waist, seams and sleeve heads. Mean movement was 1.42–2.06 mm across the five panels. Six vertices exceeded the 11 mm limit before freezing. [Drape measurements](../Art/ExportHero3/drape.json) record the 19.08 mm raw peak. Pinned cloth settles over individual body forms in a low A-pose. The revised cut reshapes the frozen cloth, dropping the outer shoulder, easing the sleeve into the yoke and gathering cloth over the belt. The left and right sleeve folds, hip creases, knee compression and ankle stacks have different heights, depths and directions. The high-surface normal transfer now follows the vertical direction of the cut. Compression and tension ridges are sculpted on five 1,024 × 1,024 gridded surfaces sampled from the frozen drape. Those surfaces have 5,242,880 samples in all. The high normals are computed from the displaced positions and projected onto the tangent frame of the undisturbed panel before conversion to the suit atlas. The mesh keeps the larger silhouette folds. The [construction files](../Art/ExportHero3/Construction/) preserve the starting drape, revised cut and high displacement and tangent fields. These are numerical panel surfaces, without a hand-modelled high asset for each fastener.

The shin band has its own 3D return and the right repair sits above the trouser tape. Each bridge stitch consults separate spatial trees for the patch face and the surrounding trouser surface. Its two ends continue into those surfaces. The loose thread stubs at the shoulder, cuff and sling have been removed. The arm tape shares the deforming sleeve vertices. The rag has curved, striped folds and a frayed hem. The shoulder strap samples the underlying cloth weights where the clavicle turns. The webbing doubles back around crossbars on the belt keepers. The prong reaches the far buckle rail. The left thigh pocket follows the leg surface at its edges. Surface projection on the placket, glove cuffs and pouch keeps a consistent slope within each polygon, so seams in a repeated texture cannot flatten an entire face into a stripe.

The hood uses bias-cut rings that follow the peaks and valleys of five rounded wraps. The charcoal yarn uses fine stitch relief with minimal large-scale colour variation. Seven extra cross-sections round the right elbow. Four staggered gathers ease the inside bend, and the cuff radius is reduced by roughly 8%. The [finishing bake](../Art/Blender/Hero3/elbow.py) adds relief and wear along the three valleys between these gathers on the right sleeve only. The detached hand pocket has been removed from the pouch. Its replacement uses additional rows within the continuous trouser mesh, with a turned welt and topstitching.

The brass uses yellow metal, dark oxide and short edge scratches at a fixed physical scale. The flat-area factor for surface flecks on cloth and leather is 0.37, a 63% reduction in their contribution there. A separate stress field restores stronger wear around edges, folds, the seat and knees. This factor controls fleck intensity during atlas generation. The density of visible specks also depends on the lighting. Glove and pouch charts now share stable per-object projection bounds, preventing a separate grain restart on each small face.

The concept and turnaround supply local colour and wear samples. The suit projection mixes front, side and back using the angle around each panel. Low-frequency illumination and duplicate projected straps and safety tape are suppressed before repainting. The atlas combines those samples with authored surface colours, abrasion, soil, knit and metal wear. Small metal fittings and edges use shared material tiles. The round studs, folded edges, larger repair threads, clip, chain, cup rim, latch and filter holes are geometry. Parts share overlapping trim UVs, so a single mark painted into a repeated tile can affect more than one item.

The [maps](../Art/ExportHero3/Maps/) contain five PNGs per atlas and one shared detail normal. The suit atlas is 6144², with 4096² for headgear and 4096² for the leather and hardware set. Only BaseColor uses sRGB. Normal is tangent space with the Blender green-channel convention. Account for that convention at import. Paint uses the truck’s linear RGB contract. R covers service cloth including the shoulders and filter barrels. G covers the hat shell and filter cap enamel. B is unused. The amber visibility bands remain fixed. The leather set has a black mask. Preserve worn areas and material response when recolouring. [Paint checks](../Art/ExportHero3/PaintAudit.json) found no pixels above the combined 255 limit.

### Enamel and wear

[Area measurements](../Art/ExportHero3/Enamel.json) use 180,000 area-weighted barycentric samples on each part, restricted to the painted shell and return edges. The metallic mask above 0.41 identifies bare steel. This estimates **29.53%** on the hard hat, **30.17%** on the right filter ring and **26.51%** on the left. These are surface percentages, independent of the camera. Thin primer edges, rust, ridge wear and strap grime share the chip field. The roughness of the intact mustard enamel is centred on 0.72. The filter discs use their own radial wear map and darker drilled returns.

### Texture scale

The second UV layer, Fibre, holds an 8 cm repeat on the dominant local plane. The 2048² T_Fibre_Normal map contains four 1024² tiles. For a Blender-style UV pair (u, v), take floor(u / 128) as the pattern index. Indices 0–3 select twill, webbing, knit and leather in reading order. Index 4 bypasses detail on glass, metal and skin. Use the fractional UV within the selected quadrant, with the top row at high V in Blender. Account for the V convention in the target shader. Use full-precision UV storage for the packed coordinate and combine the secondary normal with the base normal. The FBX slots do not recreate the Blender shader graph automatically.

[Measured density](../Art/ExportHero3/TexelDensity.json) uses the square root of sampled UV pixel area divided by physical surface area in cm². These are area averages including reused material tiles. The detail repeat has a nominal face-on resolution of 128 px/cm. Oblique projection lowers the measured averages.

| Surface | Atlas px/cm | Detail px/cm |
| --- | ---: | ---: |
| Boiler | 61.5 | 119.5 |
| Drill | 27.7 | 122.2 |
| Belt | 56.9 | 121.9 |
| Sling | 72.3 | 118.9 |
| Pouch | 37.8 | 124.6 |
| Hood | 30.5 | 117.9 |
| Glove_r | 55.1 | 121.0 |
| Boot_r | 40.7 | 124.2 |
| Right knee patch | 97.8 | 119.7 |

## Verification

The dressed figure has 20 modular parts and 1,291 closed shells including fasteners and thread. The two first-person pieces total 18,334 triangles, counted separately. Scene reload found 53 bones, 19 actions and no missing images. The [geometry audit](../Art/ExportHero3/Geometry.json) covers all 88 mesh files. It found 0 boundary edges, 0 non-manifold edges, 0 non-manifold vertices, 0 inconsistent edge pairs, 0 reversed shell volumes, 0 zero-area triangles and 0 unnormalised vertices. The maximum influence count is 4. [FBX reimport](../Art/ExportHero3/RoundTrip.json) checked 88 mesh files in fresh scenes and flagged 0 for topology, UV count, bone count or influence limits. Blender recovered morphs on 16 gear files across the four LODs.

| Dressed level | Triangles | Share of full detail |
| --- | ---: | ---: |
| LOD0 | 149,896 | 100.0% |
| LOD1 | 74,796 | 49.9% |
| LOD2 | 29,926 | 20.0% |
| LOD3 | 10,764 | 7.2% |

[Bind test](../Art/Concepts/Hero/Hero3_daylight.png) · [Extreme poses](../Art/Concepts/Hero/Hero3_daylight_poses.png) · [All measurements](../Art/ExportHero3/Daylight.json) · [Attachment checks](../Art/ExportHero3/Contacts.json)

The software test rasterises the evaluated LOD0 triangles, with backfaces culled, one sample per pixel, no scene lighting, a magenta world and 16 solid magenta emitters inside the head, throat, torso, hip, shoulders, elbows, cuffs, wrists, knees and ankles. Separate source IDs distinguish a ray hitting an internal emitter from one escaping to the world. Eight azimuths at each of three elevations (0°, +36.7°, −36.7°) cover the bind pose and two extreme frames for every clip. Each pair maximises summed squared travel of 11 landmarks over all sampled frames.

- The 936 views at 608 × 704 returned **0 visible interior-emitter pixels**. The literal count of enclosed world pixels was 16,016 in the 24 bind views and 860,433 in the entire set. These include the spaces between limbs and inside hardware, the handle and chain. The count of every enclosed magenta pixel therefore remains above zero.
- [Deliberate-hole comparison](../Art/Concepts/Hero/Hero3_DaylightControl.png) and [measurements](../Art/ExportHero3/DaylightControl.json) show the same rasteriser applied to a disposable copy of the bind pose. Removing 101 triangles in a 34 mm radius at the sternum produced **2,693 exposed pixels across 9 of 24 directions**, against 0 on the identical intact pass. The copy never enters the scene or FBX files. This demonstrates sensitivity to that opening. A gap outside the probe volumes or smaller than a pixel could still go undetected.
- Of 702 attachment checks, 0 pairs had positive surface clearance. The [17-pair vertex test](../Art/ExportHero3/Clearance.json) found crossings in 0 of 39 poses. The [rear panel and tab check](../Art/ExportHero3/PouchContact.json) separates the mounting tabs from the panels.
- The [cover pose](../Art/ExportHero3/CoverPose.json) has one intentional overlap among 16 glove pairings. The right glove crosses the closed Drill shell at the pocket, with 486 triangle pairs reported. The fingers are hidden inside the trousers. This is a sealed game pocket with a recessed mouth, without a separate simulated interior. The other 15 pairings returned zero. The [49-frame Fall sweep](../Art/ExportHero3/FallSweep.json) found 0 crossing triangle pairs for the right glove against the pouch, chain, clip, rag and mug. The rag also cleared the glove, belt, pouch, cup and trousers across all 49 frames. In the [final frame](../Art/Concepts/Hero/Hero3_FallRag.png), the mean hem position is 200.24 mm below the top row, offset 2.97 mm along X and 76.66 mm across the pouch in Y.

### Independent gear motion

[Gear curves](../Art/ExportHero3/GearCurves.json) provides eight morph weights at 30 fps, including the last sample. Each Blender action drives the weights on the armature. The mug rotates on its captive ring, the chain rotates around the waist clip with a different phase and amplitude, and the rag follows that rotation. The pouch and mug share a separate thigh-clearance motion on Walk and Run. In Fall, Rag_Half rotates the cloth off the thigh, Rag_Clear lifts the free edge around the mug and Rag_Down settles it over the pouch. These are authored pendulum arcs. Individual links have no rigid-body simulation.

The 19 skeleton-only animation FBXs do not carry these additional curves. The Blender file plays them directly. No extra bones or sockets have been added.

The [reopened scene audit](../Art/ExportHero3/SwingAudit.json) evaluated 998 samples over all 19 actions. The largest absolute driver error rounded to 0.000078 on a 0 to 1 scale. Triangle tests found pouch-to-trouser crossings on 0 frames. The first sweep caught three Walk and four Run frames that the two extreme poses missed. The lift curve addresses these. The full-frame triangle test covers that specific pair, so other contacts between sampled frames are still possible.

### Import the gear animation in Unreal Engine 5.9

Use [ImportGearCurves.py](../Art/ExportHero3/ImportGearCurves.py) with [GearCurves.json](../Art/ExportHero3/GearCurves.json) beside it. The script reads the selected Animation Sequences and edits their shared Skeleton. It never saves assets automatically. Repeating the import replaces the eight named float tracks on the selection. Back up any manual edits to those tracks first.

1. Enable **Python Editor Script Plugin** and **Editor Scripting Utilities** in **Edit → Plugins**. Restart the editor if requested.
2. Import the LOD0 FBXs as Skeletal Meshes. Create the shared Skeleton on the first mesh and select it for all others. For Cup, Pouch, Chain and Rag, turn on **Import Morph Targets** in the skeletal mesh import settings. Import each matching LOD1, LOD2 and LOD3 FBX into the existing mesh as that level. In the Skeletal Mesh Editor, open **Window → Morph Targets**. Confirm the target names below and preview them at each LOD. Correct any added prefix, missing target or LOD mismatch before installing the curves.
3. Import the 19 animation-only FBXs from [Anim](../Art/ExportHero3/Anim/) onto that same Skeleton. Use 30 Hz with the exported time range, including the last sample. Keep the exact asset names, including the `A_` prefix. Fall should have 49 samples from 0 to 1.6 seconds. Do not use the JSON as a Data Table.
4. In the Content Browser select only the matching Animation Sequences. A single clip works for a trial. Select all 19 for the full import. Choose **Tools → Execute Python Script…** and open **ImportGearCurves.py** from the export folder. The script checks names, common Skeleton, durations and sample ranges before editing. It sets the Skeleton’s Morph Target flag and writes normal float curves with times in seconds. It reads back every key and checks time and value to within 0.00001.
5. Look for **Hero3 verified 7984 keys on 19 sequences** in the Output Log after a full import. If the script reports a mismatch after edits, undo the transaction or revert the unsaved assets before retrying. Open A_Fall in the Animation Sequence Editor. In **Curves**, check that Rag_Down ends at 1.0, Rag_Half and Rag_Clear end at zero and all three start at zero. Check A_Run for early Pouch_Lift and independent cup and chain arcs. Save the selected sequences and their shared Skeleton after verification.
6. Give every animated gear component the same evaluated curves as the body. One setup for modular parts is an Animation Blueprint on each gear component with **Copy Pose From Mesh** pointing at the body, **Copy Curves** enabled, connected to **Output Pose**. Have the body tick first. Test in motion with the rag and cup meshes visible. A socket alone only supplies a transform. Re-run the helper after any FBX reimport that removes custom animation curves.

| Mesh | Expected morph targets |
| --- | --- |
| Cup | Cup_Forward, Cup_Back, Pouch_Lift |
| Chain | Chain_Forward, Chain_Back |
| Pouch | Pouch_Lift |
| Rag | Chain_Forward, Chain_Back, Rag_Half, Rag_Down, Rag_Clear |

The exporter gives each FBX BlendShape container a neutral name. Both UE 5.9 FBX parsers remove a leading container name and underscore from matching channel names. This avoids shortening Cup_Forward and Chain_Forward to the same name. The mesh, bone, socket and target names stay unchanged.

The [offline check](../Art/ExportHero3/CurveCheck.json) compares the target names on all 16 relevant mesh FBXs with the importer and compares all 19 durations with the reimported animation files. It also rejects five invalid selection cases. The editor commands and curve functions were checked against the local UE 5.9.0 installation and Epic’s [AnimationLibrary API](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AnimationLibrary?application_version=5.7). The linked Python reference is for 5.7. A simulated editor run verified float32 key readback and replacement on a second import while preserving unrelated tracks. The helper has not been run in Unreal.

## Animation

All 19 clips run in place at 30 fps. [Animation reimport](../Art/ExportHero3/MotionRoundTrip.json) recovered 53 bones and the expected sample count for every clip. Length excludes the duplicated endpoint. Speeds are nominal traversal speeds in cm/s. The motion proof reads left to right in the order below, with a rear view at the end.

| Clip | Seconds | cm/s | Two sampled frames |
| --- | ---: | ---: | --- |
| Idle | 3.00 | 0 | 26, 71 |
| Walk | 1.00 | 130 | 9, 24 |
| Run | 0.73 | 330 | 6, 17 |
| Drive | 3.00 | 0 | 23, 68 |
| Carry | 1.20 | 90 | 10, 28 |
| StrafeL | 0.80 | 72 | 7, 19 |
| StrafeR | 0.80 | 72 | 7, 19 |
| Crouch | 2.00 | 0 | 16, 46 |
| Ladder | 1.33 | 60 | 11, 31 |
| Push | 1.33 | 65 | 11, 31 |
| Sit | 3.00 | 0 | 23, 68 |
| Drone | 2.50 | 0 | 20, 57 |
| Pistol | 2.00 | 0 | 16, 46 |
| LongGun | 2.00 | 0 | 1, 31 |
| Reload | 1.80 | 0 | 1, 28 |
| Bitten | 0.93 | 0 | 15, 29 |
| Fall | 1.60 | 0 | 1, 49 |
| Wave | 2.00 | 0 | 1, 26 |
| Point | 1.60 | 0 | 1, 32 |

## Review notes

The painting has a more relaxed lean, a steeper belt angle and a shallower right elbow bend. The trouser opening is more obscured by the front pouch strap than the one in the drawing. The smoother hood wraps have a more regular pitch, and the goggle rims still catch more light. There is more regularity in the repair stitches, glove cuts and tape ends than in the reference. Three elbow folds now read in close-up. The inside bend still has a sharper turn and less overlap than the painting. The ankle drape still changes direction more sharply.

The cap and rings have distinct steel, dark primer and rust, but the largest crown flakes are rounder than the drawing. Bright light still catches the high crown. The goggles have cleaner, higher-contrast reflections and the pouch and boots have more even scuffing than their painted counterparts. The rag is folded and frayed, with a narrower drop than the reference. The swing is keyed and repeats with each action. It does not respond to arbitrary acceleration or impacts.

The detail sheet hides the near arm for the pouch, chain and mug panels. The full figure, head, motion and five fold studies use the assembled kit. The motion sheet demonstrates the poses without held props. The first-person fit views and the supplementary fitting references above come from the previous review. The compact receiver was checked in Blender in the second pass. No in-game import, retarget or gameplay test was performed. Designs 02–05 remain untouched.

## Rebuild

Use the project’s existing Python environment with NumPy, OpenCV and SciPy, Blender 5.3 and the Visual Studio C++ tools. Run from Art/Blender/Hero3. The launcher waits for Blender to close, starts one background process at idle priority, uses five threads and disables audio. It never closes an open Blender session. The source references, Hero utility modules and game-side hand2 generator must remain at their existing relative paths.

1. Run `python -B run.py press presswork maps surface_Head_Leather_Drill`. This refreshes the frozen panel and perforation caches in the temporary wc3 folder. Run `python -B archive.py` to preserve the new cuts.
2. Run `python -B run.py scene export importcheck` and `python -B paintcheck.py`, followed by `python -B curvecheck.py`, to rebuild the interchange and audits.
3. Run `buildcheck.cmd` and then `python -B run.py probe clearance count control portraitfit` for the independent silhouette checks. Then run `python -B mounts.py` to break out the pouch contact test.
4. Run `python -B run.py face23 body24 detail folds motion`. Use `sheets.ps1 -Take head23 -Round 23`, `sheets.ps1 -Take body24 -Round 24`, `sheets.ps1 -Take folds` and `sheets.ps1 -Take detail` for the comparison plates. `python -B run.py trial23` renders the elbow and final Fall close-ups. Copy Hero3_trial23f.png to Hero3_FallRag.png to refresh the linked Fall proof.

### Three-view reference prompt

Rearrange the supplied approved respirator worker design into a production ORTHOGRAPHIC CHARACTER TURNAROUND for modelling, three whole-body views of the exact same adult deckhand and the very same equipment. Landscape 3:2. Front straight toward camera, strict side profile nose toward the right, and straight back, aligned in three equally spaced columns at 1/6, 1/2 and 5/6 of image width. Same relaxed low A pose each, gloved hands outside pockets a little clear of waist. Full height from lamp to boots, nothing cropped, equal height across views, minimal plain warm grey margin. Neutral soft diffuse lighting, accurate local colors, no deep shadows. Exactly match the original: thin ochre yellow hardhat with a round headlamp and leather band, knitted black hood covering ALL skin on head and neck, two circular dark goggles and a black rubber half mask with two worn green and yellow filters and front vent. Absolutely no visible face. Loose olive green faded cotton boiler suit, two chest pockets, turned cuffs below elbows, bare forearms to work gloves, burnt amber with reflective grey middle stripe arm and ankle bands, patched knees. Tan webbing over the wearer's RIGHT shoulder across the back to the opposite side of the belt, a leather utility belt, saddle brown pouch on wearer's right hip with hanging tin cup, chain, dirty striped rag. Match the reference closely including scuffed work boots, repaired stitching, oil spots and shoulder seams. Realistic painterly game concept art with a lived-in utilitarian look, crisp fabric detail. No other views, no labels, writing, symbols, annotations or logos.


## Modular working party

Use [the slot manifests](../Art/ExportHero3/Modules/) for the interchangeable version. There are seven independently selectable groups. Each entry in a manifest?s `slots` list is required for that group. Resolve names through `files`, relative to Art/ExportHero3. Use the same shared skeleton and pose on every mesh. A group may include its foundation and several fittings. Replace the whole old group when fitting a new one. For example, use the welder?s lining and split apron together, with the ordinary trouser mesh hidden.

For the modular cut of design 01, load [Yoke and Sleeves](../Art/ExportHero3/Modules/01/Kit.json) in place of Boiler. The split follows both existing armhole seams. Each side turns back inside and closes independently. The original unsplit kit remains available. The new pieces reuse the same S_ attachment guides. Keep the dark Hood even with a closed shield. All the extension scenes use the same body proportions.

The [Yard atlas](../Art/ExportHero3/Maps/Yard/) adds a 4096? surface set with enamel, primer, scratched glass, split hide, canvas and turned-metal tiles. Attach its five matching maps to Yard_Surface using the original colour-space settings. Red marks primary paint and green marks secondary paint. The new components share the original glove grip, faded boiler suit, boot last, hip pouch and loose gear animation curves.

### 02 ? The Very Last Spark

[Scene](../Art/Blender/Scenes/Hero3_02.blend) ? [Assembly](../Art/ExportHero3/Modules/02/Kit.json) ? [Figure](../Art/Concepts/Hero/Hero3_02_vs_Concept.png) ? [Head](../Art/Concepts/Hero/Hero3_02_head_vs_Concept.png) ? [Details](../Art/Concepts/Hero/Hero3_02_Details.png) ? [Folds](../Art/Concepts/Hero/Hero3_02_Folds.png) ? [Motion](../Art/Concepts/Hero/Hero3_02_Motion.png)

The welder wears a double-bezel violet shade in a formed enamel shield with knurled side pivots and small beads of cooled spatter. The cowl carries the harness. The high throat guard, leather bib and crossing straps replace the loose chest pockets. Two separately weighted apron leaves protect the thighs, with a patch laced through each leaf. The arm roll and gauntlet are separate, and the matching first-person gauntlet goes over FP_Hide. The boot has a capped toe. A three-rod holder clips to the spare hip.

The shield is closed throughout the 19 actions. The pivots are modelled, with no independent flip animation. The apron opens farther than the painting during a high step. Its repair thread and shoulder straps are more regular and its leather is less deeply creased. The cover pose places the hand higher than the drawing. The close view of the electrode holder removes the near sleeve and glove.
