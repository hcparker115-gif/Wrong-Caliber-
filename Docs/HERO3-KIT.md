# Working party 01 · Second Wind · finishing pass

[Figure and painting](../Art/Concepts/Hero/Hero3_vs_Concept.png) · [Head and painting](../Art/Concepts/Hero/Hero3_head_vs_Concept.png) · [Twelve details](../Art/Concepts/Hero/Hero3_Details.png) · [Motion](../Art/Concepts/Hero/Hero3_Motion.png) · [Five folds](../Art/Concepts/Hero/Hero3_Folds.png) · [Blender scene](../Art/Blender/Scenes/Hero3.blend) · [Interchange](../Art/ExportHero3/)

This review covers the respirator worker from [approved design 01](../Art/Concepts/Hero/masks.png). [The modular sets](#modular-working-party) cover all five designs. The base has no face or hidden naked body. The knitted liner covers the full head and neck. The exposed forearms tuck into the rolled sleeves and gloves. The suit reads as one garment across two existing slots. Boiler and Drill run into the same concealed waist seam inside the belt. This preserves the original swap boundary. The yoke and sleeves now use the same vertex loops around two cut armholes.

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

The detail sheet hides the near arm for the pouch, chain and mug panels. The full figure, head, motion and five fold studies use the assembled kit. The motion sheet demonstrates the poses without held props. The first-person fit views and the supplementary fitting references above come from the previous review. The compact receiver was checked in Blender in the second pass. No in-game import, retarget or gameplay test was performed.

## Rebuild

Use the project’s existing Python environment with NumPy, OpenCV and SciPy, Blender 5.3 and the Visual Studio C++ tools. Run from Art/Blender/Hero3. The launcher waits for Blender to close, starts one background process at idle priority, uses five threads and disables audio. It never closes an open Blender session. The source references, Hero utility modules and game-side hand2 generator must remain at their existing relative paths.

1. Run `python -B run.py press presswork maps surface_Head_Leather_Drill`. This refreshes the frozen panel and perforation caches in the temporary wc3 folder. Run `python -B archive.py` to preserve the new cuts.
2. Run `python -B run.py scene export importcheck` and `python -B paintcheck.py`, followed by `python -B curvecheck.py`, to rebuild the interchange and audits.
3. Run `buildcheck.cmd` and then `python -B run.py probe clearance count control portraitfit` for the independent silhouette checks. Then run `python -B mounts.py` to break out the pouch contact test.
4. Run `python -B run.py face23 body24 detail folds motion`. Use `sheets.ps1 -Take head23 -Round 23`, `sheets.ps1 -Take body24 -Round 24`, `sheets.ps1 -Take folds` and `sheets.ps1 -Take detail` for the comparison plates. `python -B run.py trial23` renders the elbow and final Fall close-ups. Copy Hero3_trial23f.png to Hero3_FallRag.png to refresh the linked Fall proof.

### Three-view reference prompt

Rearrange the supplied approved respirator worker design into a production ORTHOGRAPHIC CHARACTER TURNAROUND for modelling, three whole-body views of the exact same adult deckhand and the very same equipment. Landscape 3:2. Front straight toward camera, strict side profile nose toward the right, and straight back, aligned in three equally spaced columns at 1/6, 1/2 and 5/6 of image width. Same relaxed low A pose each, gloved hands outside pockets a little clear of waist. Full height from lamp to boots, nothing cropped, equal height across views, minimal plain warm grey margin. Neutral soft diffuse lighting, accurate local colors, no deep shadows. Exactly match the original: thin ochre yellow hardhat with a round headlamp and leather band, knitted black hood covering ALL skin on head and neck, two circular dark goggles and a black rubber half mask with two worn green and yellow filters and front vent. Absolutely no visible face. Loose olive green faded cotton boiler suit, two chest pockets, turned cuffs below elbows, bare forearms to work gloves, burnt amber with reflective grey middle stripe arm and ankle bands, patched knees. Tan webbing over the wearer's RIGHT shoulder across the back to the opposite side of the belt, a leather utility belt, saddle brown pouch on wearer's right hip with hanging tin cup, chain, dirty striped rag. Match the reference closely including scuffed work boots, repaired stitching, oil spots and shoulder seams. Realistic painterly game concept art with a lived-in utilitarian look, crisp fabric detail. No other views, no labels, writing, symbols, annotations or logos.


## Modular working party

Use [the slot manifests](../Art/ExportHero3/Modules/) for the interchangeable version. There are seven independently selectable groups. Use each entry in a manifest's `slots` list subject to its `requires` dependencies. Resolve names through `files`, relative to Art/ExportHero3. Use the same shared skeleton and pose on every mesh. A group may include its foundation and several fittings. Replace the whole old group when fitting a new one. For example, use the welder's lining and one-piece apron together, with the ordinary trouser mesh hidden.

For the modular cut of design 01, load [Yoke and Sleeves](../Art/ExportHero3/Modules/01/Kit.json) in place of Boiler. The split follows both existing armhole seams. Each side turns back inside and closes independently. The original unsplit kit remains available. The new pieces reuse the same S_ attachment guides. Keep the dark Hood even with a closed shield. All the extension scenes use the same body proportions.

Use the five maps named for each part's atlas in Kit.json. [Yard](../Art/ExportHero3/Maps/Yard/) supplies enamel, primer, glass, canvas, leather and hardware. [Forge](../Art/ExportHero3/Maps/Forge/) carries the worn oxblood bib and skirt, [Watch](../Art/ExportHero3/Maps/Watch/) carries the woven scarf, and [Loader](../Art/ExportHero3/Maps/Loader/) carries the chipped pressings. Each of these four atlases is 4096 by 4096. Follow the 01 colour-space settings. The paint masks use red for primary paint and green for secondary paint. All four have zero blue and a maximum RGB sum of 255 per texel. The base glove grip, boot last and hip satchel are shared. Only the 01 belt carries the chain and mug.

### 02 · The Very Last Spark

[Scene](../Art/Blender/Scenes/Hero3_02.blend) · [Assembly](../Art/ExportHero3/Modules/02/Kit.json) · [Figure](../Art/Concepts/Hero/Hero3_02_vs_Concept.png) · [Head](../Art/Concepts/Hero/Hero3_02_head_vs_Concept.png) · [Details](../Art/Concepts/Hero/Hero3_02_Details.png) · [Folds](../Art/Concepts/Hero/Hero3_02_Folds.png) · [Motion](../Art/Concepts/Hero/Hero3_02_Motion.png)

The welder's enamel shield keeps its violet inspection glass and knurled pivots. A raised throat guard leads into a riveted oxblood bib and a single wide sheet of leather below the belt. The old identifier `02_SplitApron` stays for compatibility. The lower panel has a torn edge, corner rivets, waist seam and two sewn repairs. A folded rod holder takes the spare hip. Each wrist has one flared leather gauntlet. Use the corresponding first-person cuff over FP_Hide.

The [19 apron targets](../Art/ExportHero3/Modules/02/ApronCurves.json) lift and gather the skirt using the lead thigh, knee height and lateral spread in the pelvis frame. The [full-frame check](../Art/ExportHero3/Modules/02/ApronSweep.json) evaluates the skirt against the lining, right pouch, gloves and cuffs on all 998 samples. The sweep found no contacts between the skirt and those meshes. The shield stays shut. The hem visibly holds its shape when the worker falls, and the leather drapes more stiffly than the painting. A separate bib and skirt meet at the waist to allow torso and leg swaps. The rod-holder study hides the near arm.

### 03 · Dust Money

[Scene](../Art/Blender/Scenes/Hero3_03.blend) · [Assembly](../Art/ExportHero3/Modules/03/Kit.json) · [Figure](../Art/Concepts/Hero/Hero3_03_vs_Concept.png) · [Head](../Art/Concepts/Hero/Hero3_03_head_vs_Concept.png) · [Details](../Art/Concepts/Hero/Hero3_03_Details.png) · [Folds](../Art/Concepts/Hero/Hero3_03_Folds.png) · [Motion](../Art/Concepts/Hero/Hero3_03_Motion.png)

A slimmer jacket block with two flat pockets, turned collar points and a cloth waistband gives this kit its lighter outline. The woven face wrap uses a rust dye, a dark patch at the mouth and two narrow stripes. The bill is wavy and frayed. Short glove bindings, an asymmetric pair of sewn knee patches, a pencil and a chalk pocket accompany a small change tin. Use FP_Wrist with the gloves and FP_Garter with the sleeves.

The knot is on the side shown in the full figure. The painted close-up shows the opposite side. The wrap is broader under the jaw and the bill has less frayed yellow material at the edge. The cap has fewer wrinkles at the crown. The gloves rest higher at the hip than the drawing. The tin moves with the belt and has no separate swing curve. The detail studies move the near arm out of the way for the tin and chalk pocket.

### 04 · Clean Air Extra

[Scene](../Art/Blender/Scenes/Hero3_04.blend) · [Assembly](../Art/ExportHero3/Modules/04/Kit.json) · [Figure](../Art/Concepts/Hero/Hero3_04_vs_Concept.png) · [Head](../Art/Concepts/Hero/Hero3_04_head_vs_Concept.png) · [Details](../Art/Concepts/Hero/Hero3_04_Details.png) · [Folds](../Art/Concepts/Hero/Hero3_04_Folds.png) · [Motion](../Art/Concepts/Hero/Hero3_04_Motion.png)

The convex visor and screw clamps feed a corrugated line diagonally across the chest. The longer air cylinder sits in a buckled leather cradle opposite a small flap case. It has an oval section to clear the swinging hand. A storm collar, small dark chest pocket and whistle pocket replace the common front panels. Single long cuffs cover the wrists. The rubber boots narrow at the ankle and rise to just under the knee. The trousers blouse above the rolled tops. The former SealBands identifier now holds the reinforced knees. The separate ankle rings have been removed. Use FP_Gauntlet over FP_Hide.

Fit 04_AirLine only when both 04_DemandValve and 04_AirBank are fitted. The black valve ends close the disconnected configuration. The free hose follows the diagonal. AirLine_Clearance brings slack to the other side while sitting, piloting the drone, aiming the long gun and reloading. The rib spacing compresses at the couplings and the rubber is duller than the painting. The fitted boot covers the lower reflective tape. The whistle study hides the hose and the three canister studies hide the near arm.

### 05 · Load Bearing

[Scene](../Art/Blender/Scenes/Hero3_05.blend) · [Assembly](../Art/ExportHero3/Modules/05/Kit.json) · [Figure](../Art/Concepts/Hero/Hero3_05_vs_Concept.png) · [Head](../Art/Concepts/Hero/Hero3_05_head_vs_Concept.png) · [Details](../Art/Concepts/Hero/Hero3_05_Details.png) · [Folds](../Art/Concepts/Hero/Hero3_05_Folds.png) · [Motion](../Art/Concepts/Hero/Hero3_05_Motion.png)

The loader wears a broader padded coverall with fuller sleeves and legs, a high storm flap under the quilted collar, two large gusset pockets and a wide belt. The shoulder plates slope down over leather saddles and finish in a turned metal edge. Each plate and its fasteners have one influence, the upper arm on that side. The retainers on the torso follow the clavicle and spine. The chipped helmet carries a fluted lamp in a cage. A deeply scratched face plate protects the recessed eye slit. The belt carries a thumb-operated tally counter. The knees have riveted ribs and the boots have iron caps. Add 05_FP_KnuckleStay over FP_Hide for first person.

Use Loader for 05_Kettle, 05_SlitPlate and 05_CrashWings. The yellow lip uses the secondary paint channel. The inspection lamp uses Yard_Surface, Yard_LampGlow and Yard_LampGlass. Reuse the glow and glass settings above.

The rigid rims still stand proud of the sleeves, especially over a narrower shirt or at full reach. The retainers can separate visually from the moving rim. The crossed gloves sit lower than in the drawing, the lamp cage is brighter, and the pocket and trouser folds are more regular. The counter wheels are fixed. The tally study hides the near sleeve and glove.

### Installing the two additional motion tracks

Keep the original 01 gear curves. Import morph targets for the apron and hose at every LOD. Select the same 19 A_* sequences on the shared skeleton and run [ImportApronCurves.py](../Art/ExportHero3/Modules/02/ImportApronCurves.py) and then [ImportHoseCurves.py](../Art/ExportHero3/Modules/04/ImportHoseCurves.py) using the Python procedure above. Keep each JSON beside its script. The first script adds 19 float tracks and the second adds one. Save the skeleton and sequences after checking the readback. Copy the pose and curves to the gear components. With missing curves the skirt remains down in seated poses and the free hose can cross the gun arm. These editor steps have not been run in Unreal.

### Choosing parts

[Five front and side silhouettes](../Art/Concepts/Hero/Hero3_Silhouette.png) · [Ten front and back swaps](../Art/Concepts/Hero/Hero3_Mix.png) · [Selections and piece names](../Art/ExportHero3/Modules/Mix/Combinations.json) · [Triangle plan](../Art/ExportHero3/Modules/Budget.json) · [Selection helper](../Art/Blender/Hero3/outfit.py)

Choose one design digit from 1 to 5 for each column, in the order shown on the sheet. From Art/Blender/Hero3, run `python -B outfit.py 5432145` to print the skinned file list, the matching first-person files and the socket guides. Add `--lod 2` for the second reduction. The example loads a loader helmet, a dust torso, scarf sleeves, welding gloves, standard trousers, dust boots and a tally belt. The helper reads the published manifests without opening Blender or Unreal.

| Digit position | Group | Keep together |
| --- | --- | --- |
| 1 | Head | Hood, head covering, optical parts, lamp and breathing fittings |
| 2 | Torso | Yoke or Undercoat with its straps, pocket fitting or bib |
| 3 | Arms | Sleeves, plus arm guards, covers or ties |
| 4 | Hands | Both gloves with their wrist hardware |
| 5 | Legs | Drill, Lining or Tucked with knee fittings and the selected skirt or chalk pocket |
| 6 | Feet | Both boots with the matching toe, heel or rubber covers |
| 7 | Belt | Waist belt with its attached items, including the 04 hose only where connected |

The seven choices are independent. Swapping out an assembly also removes all its small fittings. Leave FP_Boiler and FP_Hide in receiver space. Add the sleeve and glove overlays in the helper's viewmodel list. The helper resolves the hose, boot cuffs and LOD reductions. With feet 04, use the matching *_Tucked replacement from boot04 on each non-04 leg set. With legs 04 and other boots, swap 04_Drill for the shared uncuffed 03_Drill block and retain the 04 knee pieces. Keep all other selected fittings. It does not change the application or register files in the editor. The loader is the only extension with three lamp material slots. Preserve UVMap and Fibre on the other pieces as well.

The camera sheets use a separate cover pose. The motion row order is Idle, Walk, Run, Drive, Carry, StrafeL, StrafeR, Crouch, Ladder, Push, Sit, Drone, Pistol, LongGun, Reload, Bitten, Fall, Wave, Point, followed by a rear view of Idle. The clips use empty hands for held props.

### Triangle counts and mixed choices

| Dressed design | LOD0 | LOD1 | LOD2 | LOD3 |
| --- | ---: | ---: | ---: | ---: |
| 01 · Second Wind, modular | 147,748 | 73,720 | 29,494 | 10,612 |
| 02 · The Very Last Spark | 131,322 | 65,424 | 26,198 | 9,058 |
| 03 · Dust Money | 123,726 | 61,680 | 24,716 | 8,610 |
| 04 · Clean Air Extra | 131,586 | 65,592 | 26,286 | 9,082 |
| 05 · Load Bearing | 130,104 | 64,892 | 25,964 | 8,912 |

All five outfits and the ten illustrated mixes fit at LOD0. For a mixed outfit, look up the seven digits under `lod1_overrides` in Budget.json. Start the listed pieces at LOD1 and everything else at LOD0. If the code is absent, use LOD0 throughout. Then use the ordinary reductions at distance. The selection helper applies this rule automatically. An in-game selector needs to apply it too.

Of 78,125 combinations, 4,867 need a substitution. The largest all-LOD0 mix costs 180,748 triangles. With the rule applied the maximum is 150,000. No pieces are removed.

### What the verification covers

The five dressed sets and ten mixes passed 14,040 views across 585 sampled poses with zero exposed internal pixels. The ten mixed sets alone accounted for 9,360 views. The 65,832 disallowed-pair checks across the fifteen assemblies found zero crossings. All 5,070 tested joints stayed in contact and the group mount check reported zero unattached modules. The separate union sweep checked 67,236 pair and pose combinations, also with zero flagged crossings.

[Saved scene checks](../Art/ExportHero3/Modules/SceneReadback.json) reopened 02 through 05. All four scenes have 19 actions and no missing texture files. After assigning the saved actions, the test compared 18,962 driven apron values and 998 hose values with the exported curves. All matched within 0.000001. Apron weights at or below 0.0001 are stored as zero to match Blender playback. All 3,586 vertices of the loader shoulder assembly have a single full upper-arm weight. All four exported shoulder levels retain one influence per vertex.

[FBX reimport results](../Art/ExportHero3/Modules/RoundTrip.json) cover the 288 modular files across four detail levels. All retained the 53-bone hierarchy, both UV channels, the expected material counts and at most four weights. The geometry reports show zero boundary edges, non-manifold edges, inverted connected shells, inconsistent windings, unweighted vertices or degenerate triangles. The remaining 84 FBXs in the combined file lists are original 01 assets. The checks used Blender 5.3.1.

Each [design folder](../Art/ExportHero3/Modules/) contains the named parts and per-LOD geometry counts. The [mixed-set reports](../Art/ExportHero3/Modules/Mix/) record the two tested extremes of each of the 19 actions and the bind pose. The front and rear comparisons replay the original balanced random draw with seed 31517, including the same boot swaps. Each design appears exactly twice in each column. Each outfit uses at least four designs. The draw includes a connected dust mask and canister and stays within the native LOD0 cap.

The daylight check uses a 608 by 704 orthographic depth raster with backface culling. Eight compass bearings at level, high and low elevations produce 24 views per pose. An exposed internal emitter counts as leakage. Deliberate exterior spaces, such as the opening inside the mug handle, are clear background. The deliberate-hole control described under Verification uses the same raster. The [pair sweep](../Art/ExportHero3/Modules/Mix/PairSweep.json) checks the union of non-adjacent pairs that can coexist, including the connected hose against the various torsos, gloves, sleeves and belt hardware. The close-ups and front and back views provide a separate check for layer order.

The tests do not prove perfect fit at every frame, in every LOD combination or at every viewing distance. Adjacent layers deliberately overlap where the cuff, collar, binding or strap closes over a supporting surface. The mount test checks contact for each mesh group. It cannot distinguish every rivet and thread within the group. Individual fittings can still sink into cloth during a deep bend. The 78,125-choice enumeration checks assembly, hose dependencies and cost. It does not perform a daylight render for every choice. Unreal import, retargeting, runtime LOD transitions and first-person overlay fit in the game remain untested.

### Rebuilding the modular sets

Start from the approved 01 scene, exports and compiled daylight probe above. Run these commands in Art/Blender/Hero3 using PowerShell. The build reads the approved drawings in Art/Concepts/Hero and writes the assembled plates there.

```powershell
python -B run.py yardmap loadermap forgemap watchmap kit02chart kit02trace kit02all kit03all kit04all kit05all mixkittuck
foreach ($code in '02','03','04','05') {
    .\yardplates.ps1 -Code $code
}
python -B exchange.py
python -B run.py mixkitpairsfit mixkitsilhouette mixkitplates modulescan mixkittest kitbindscan
.\mixed.ps1
.\silhouettes.ps1
python -B kitreport.py
python -B handoff.py
```
