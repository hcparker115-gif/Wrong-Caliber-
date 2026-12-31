# Working party 01 · Second Wind · second fitting

[Figure and painting](../Art/Concepts/Hero/Hero3_vs_Concept.png) · [Head and painting](../Art/Concepts/Hero/Hero3_head_vs_Concept.png) · [Twelve details](../Art/Concepts/Hero/Hero3_Details.png) · [Blender scene](../Art/Blender/Scenes/Hero3.blend) · [Interchange](../Art/ExportHero3/)

This review covers the respirator worker from [approved design 01](../Art/Concepts/Hero/masks_1.png). Designs 02–05 remain on hold. The base has no face or hidden naked body. The knitted liner covers the full head and neck. The exposed forearms tuck into the rolled sleeves and gloves. The suit reads as one garment across two existing slots. Boiler and Drill run into the same concealed waist seam inside the belt. This preserves the original swap boundary. The yoke and sleeves now use the same vertex loops around two cut armholes.

### Second-fitting proof views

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
| Loose equipment | Cup, Clip, Chain, Rag | A new outboard hook runs through the mug handle. Its complete rolled lip sits clear of the strap. The belt clip holds the chain, which carries the rag. The chain bends around the raised thigh on a fixed offset. The hangers are weighted to the pelvis and have no secondary swing. The named sockets retain their original bind positions. |
| View model | FP_Boiler, FP_Hide | Both use the same atlases as the dressed figure, in receiver space. Hide both third-person arms when using the view model. Use the right half alone for a pistol. |

The model uses +X forward and Z up. The 53-bone armature retains root, pelvis, spine_01 to spine_03, neck_01, head, paired clavicle, upperarm, lowerarm, hand, thigh, calf, foot and ball, with index, middle, ring, pinky and thumb chains. Each finger has three joints. The generated left and right view-model groups follow hand_l and hand_r at the existing gun datum. The right hand rests farther away from the rigid mug during Idle and on entry to Wave, Point and Fall. The compact proof offsets the firing hand by −1 mm in X and −16 mm in Z. The receiver is a fit reference only.

## Finish and construction

The [build scripts](../Art/Blender/Hero3/) cut five garment panels around independent collision forms. Blender cloth ran for 16 frames with pinned hems, waist, seams and sleeve heads. Mean movement was 1.42–2.06 mm across the five panels. Six vertices exceeded the 11 mm limit before freezing. [Drape measurements](../Art/ExportHero3/drape.json) record the 19.08 mm raw peak. Pinned cloth settles over individual body forms in a low A-pose. The second cut adds ease over the seat, thighs and calves, plus a gathered waist and a softer rolled lapel. Compression and tension ridges are sculpted on five 1,024 × 1,024 gridded surfaces sampled from the frozen drape. Those surfaces have 5,242,880 samples in all. The high normals are computed from the displaced positions and projected onto the tangent frame of the undisturbed panel before conversion to the suit atlas. The mesh keeps the larger silhouette folds. The [construction files](../Art/ExportHero3/Construction/) preserve the starting drape, revised cut and high displacement and tangent fields. These are numerical panel surfaces, without a hand-modelled high asset for each fastener.

The shin band has its own 3D return and the right repair sits above the trouser tape. Each bridge stitch consults separate spatial trees for the patch face and the surrounding trouser surface. Its two ends continue into those surfaces. The cuff threads and strap fibres have intentionally loose ends. The shoulder strap samples the underlying cloth weights where the clavicle turns. The bright belt fleck coincided with the short bottom placket stud and the clip’s exposed metal gate. The stud is omitted behind the belt and the gate is shorter and brass.

The concept and turnaround supply local colour and wear samples. The suit projection mixes front, side and back using the angle around each panel. Low-frequency illumination and duplicate projected straps and safety tape are suppressed before repainting. The atlas combines those samples with authored surface colours, abrasion, soil, knit and metal wear. Small metal fittings and edges use shared material tiles. The round studs, folded edges, larger repair threads, clip, chain, cup rim, latch and filter holes are geometry. Parts share overlapping trim UVs, so a single mark painted into a repeated tile can affect more than one item.

The [maps](../Art/ExportHero3/Maps/) contain five PNGs per atlas and one shared detail normal. The suit atlas is 6144², with 4096² for headgear and 4096² for the leather and hardware set. Only BaseColor uses sRGB. Normal is tangent space with the Blender green-channel convention. Account for that convention at import. Paint uses the truck’s linear RGB contract. R covers service cloth including the shoulders and filter barrels. G covers the hat shell and filter cap enamel. B is unused. The amber visibility bands remain fixed. The leather set has a black mask. Preserve worn areas and material response when recolouring. [Paint checks](../Art/ExportHero3/PaintAudit.json) found no pixels above the combined 255 limit.

### Texture scale

The second UV layer, Fibre, holds an 8 cm repeat on the dominant local plane. The 2048² T_Fibre_Normal map contains four 1024² tiles. For a Blender-style UV pair (u, v), take floor(u / 128) as the pattern index. Indices 0–3 select twill, webbing, knit and leather in reading order. Index 4 bypasses detail on glass, metal and skin. Use the fractional UV within the selected quadrant, with the top row at high V in Blender. Account for the V convention in the target shader. Use full-precision UV storage for the packed coordinate and combine the secondary normal with the base normal. The FBX slots do not recreate the Blender shader graph automatically.

[Measured density](../Art/ExportHero3/TexelDensity.json) uses the square root of sampled UV pixel area divided by physical surface area in cm². These are area averages including reused material tiles. The detail repeat has a nominal face-on resolution of 128 px/cm. Oblique projection lowers the measured averages.

| Surface | Atlas px/cm | Detail px/cm |
| --- | ---: | ---: |
| Boiler | 60.1 | 119.7 |
| Drill | 27.8 | 122.1 |
| Belt | 55.2 | 121.9 |
| Sling | 68.5 | 118.7 |
| Pouch | 36.0 | 124.4 |
| Hood | 49.3 | 118.5 |
| Glove_r | 52.1 | 120.9 |
| Boot_r | 42.8 | 124.2 |
| Right knee patch | 97.8 | 119.6 |

## Verification

The dressed figure has 20 replaceable parts with 1,404 closed shells including hardware and thread. The two first-person pieces add 18,334 triangles when used separately. Scene reload found 53 bones, 19 actions and no missing image paths. The [geometry audit](../Art/ExportHero3/Geometry.json) covers all 88 mesh files, including reduced detail. It found 0 boundary edges, 0 non-manifold edges, 0 non-manifold vertices, 0 inconsistent edge pairs, 0 reversed shell volumes, 0 zero-area triangles and 0 unnormalised vertices. The maximum influence count is 4. [FBX reimport](../Art/ExportHero3/RoundTrip.json) checked 88 meshes in a fresh Blender scene and flagged 0 files for bone count, topology, UV count or influence limit.

| Dressed level | Triangles | Share of full detail |
| --- | ---: | ---: |
| LOD0 | 149,068 | 100.0% |
| LOD1 | 74,488 | 50.0% |
| LOD2 | 29,768 | 20.0% |
| LOD3 | 10,712 | 7.2% |

[Bind test](../Art/Concepts/Hero/Hero3_daylight.png) · [Extreme poses](../Art/Concepts/Hero/Hero3_daylight_poses.png) · [All measurements](../Art/ExportHero3/Daylight.json) · [Attachment checks](../Art/ExportHero3/Contacts.json)

The software test rasterises the evaluated LOD0 triangles, with backfaces culled, one sample per pixel, no scene lighting, a magenta world and 16 solid magenta emitters inside the head, throat, torso, hip, shoulders, elbows, cuffs, wrists, knees and ankles. Separate source IDs distinguish a ray hitting an internal emitter from one escaping to the world. Eight azimuths at each of three elevations (0°, +36.7°, −36.7°) cover the bind pose and two extreme frames for every clip. Each pair maximises summed squared travel of 11 landmarks over all sampled frames.

- 936 views at 608 × 704 gave **0 visible interior-emitter pixels**. Closed underlays protect the joined sleeves. The last six exposed samples at the right elbow in Wave frame 26 disappeared after adjusting the lining weights.
- The literal enclosed-magenta count is **not zero**. Flood filling the outer background left 18,288 enclosed world pixels in the 24 bind views and 892,174 across all 936 views including bind. These include real negative space between limbs, chain links, the mug handle and buckles. This test cannot prove that every remaining background pixel belongs to an intended opening or that every subpixel gap is absent.
- Across 702 attachment pair checks, 0 pairs had positive surface clearance. This establishes contact at the selected frames. It does not establish clearance between unrelated surfaces or cover every in-between frame.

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

The faceted reflector and small bulb are visible now. The lamp and glass are still tidier than their painted counterparts. The goggle reflections have a studio shape, and the filter edges are less battered than those on the drawing. The suit is cut fuller over the thigh and hip. The drawing has deeper asymmetric gathers, stronger compression across the front of the elbows and more sag in the pocket flaps. Some straight edges remain on the flaps and pouch gussets. The raised sleeve compresses tightly against the upper arm. The webbing, leather, reflective tape and rag look cleaner and more evenly worn than the painting. The rag hangs in a narrower fold. The hands rest outside the pockets and the right elbow projects farther out. The belt close-up no longer shows the white fleck. The measured attachment test is for selected poses and does not test independent secondary motion. The chain is stiff. The model has no simulated swing on the pouch or cup.

The details sheet hides the near arm in the pouch, chain and mug panels. The front, back, head and motion proofs use the whole kit. The inner pouch fitting view isolates the gear. The motions demonstrate body mechanics without held props. The compact view includes the existing project receiver to show the fit. The supporting fingers sit high on its shroud. Other receivers were not exhaustively fitted.

The [full-vertex clearance scan](../Art/ExportHero3/Clearance.json) checked 16 directional pairings at all 39 poses. No tested glove vertices entered the hanging gear and no chain, rag or mug vertices entered the trousers. The [pouch breakdown](../Art/ExportHero3/PouchContact.json) found no front or side panel crossings. The mounts overlap the waist in all 39 poses (up to nine vertices) and the concealed back of the pouch contacts the trousers in 12 poses (up to 37 vertices). These overlaps are still present. The scan samples vertices, so it can miss a crossing that falls between them. The rear mounting cutaway hides the body to expose the inside of the hangers.

Two additional triangle intersection checks cover the presentation pose and the beginning of Fall, where the original right hand crossed the bag. The [cover pose](../Art/ExportHero3/CoverPose.json) tests both gloves against eight surrounding parts. The [Fall sweep](../Art/ExportHero3/FallSweep.json) tests the right glove against the pouch, chain, clip, rag and mug at all 49 frames. Both checks recorded zero crossing triangle pairs after the hand adjustments.

This review covers figure 01 only. No Unreal session, import, live retarget or gameplay integration was performed. Designs 02–05 remain untouched.

## Rebuild

Use the project’s existing Python environment with NumPy, OpenCV and SciPy, Blender 5.3 and the Visual Studio C++ tools. Run from Art/Blender/Hero3. The launcher waits for Blender to close, starts one background process at idle priority, uses five threads and disables audio. It never closes an open Blender session. The source references, Hero utility modules and game-side hand2 generator must remain at their existing relative paths.

1. Run `python -B run.py press presswork maps surface_Head_Leather_Drill`. This refreshes the frozen panel and perforation caches in the temporary wc3 folder. Run `python -B archive.py` to preserve the new cuts.
2. Run `python -B run.py scene export importcheck` and `python -B paintcheck.py` to rebuild the interchange and audits.
3. Run `buildcheck.cmd` and then `python -B run.py probe clearance count portraitfit` for the independent silhouette checks. Then run `python -B mounts.py` to break out the pouch contact test.
4. Run `python -B run.py face12 body13 detail fit fp receiver motion`. Use `sheets.ps1 -Take head12 -Round 12`, `sheets.ps1 -Take body13 -Round 13` and `sheets.ps1 -Take detail` for the comparison plates.

### Three-view reference prompt

Rearrange the supplied approved respirator worker design into a production ORTHOGRAPHIC CHARACTER TURNAROUND for modelling, three whole-body views of the exact same adult deckhand and the very same equipment. Landscape 3:2. Front straight toward camera, strict side profile nose toward the right, and straight back, aligned in three equally spaced columns at 1/6, 1/2 and 5/6 of image width. Same relaxed low A pose each, gloved hands outside pockets a little clear of waist. Full height from lamp to boots, nothing cropped, equal height across views, minimal plain warm grey margin. Neutral soft diffuse lighting, accurate local colors, no deep shadows. Exactly match the original: thin ochre yellow hardhat with a round headlamp and leather band, knitted black hood covering ALL skin on head and neck, two circular dark goggles and a black rubber half mask with two worn green and yellow filters and front vent. Absolutely no visible face. Loose olive green faded cotton boiler suit, two chest pockets, turned cuffs below elbows, bare forearms to work gloves, burnt amber with reflective grey middle stripe arm and ankle bands, patched knees. Tan webbing over the wearer's RIGHT shoulder across the back to the opposite side of the belt, a leather utility belt, saddle brown pouch on wearer's right hip with hanging tin cup, chain, dirty striped rag. Match the reference closely including scuffed work boots, repaired stitching, oil spots and shoulder seams. Realistic painterly game concept art with a lived-in utilitarian look, crisp fabric detail. No other views, no labels, writing, symbols, annotations or logos.