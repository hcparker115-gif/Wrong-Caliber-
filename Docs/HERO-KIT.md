# Wrong Caliber | Working party

## Ellis | single-worker review

[Full figure and painting](../Art/Concepts/Hero/Hero1_vs_Concept.png) · [Face and painting](../Art/Concepts/Hero/Hero1_face_vs_Concept.png) · [Original and revised figure](../Art/Concepts/Hero/Before_After.png) · [Open the review scene](../Art/Concepts/Hero/Hero1.blend) · [Interchange files](../Art/ExportHero/Hero1/)

This pass covers the tall boiler worker on the left of [Concept_Crew](../Art/Concepts/Hero/Concept_Crew.png). The review scene opens on his pocket pose. F12 renders the model. Idle, Walk and Run are available in the Action Editor. Keep the scene in this folder so its relative image paths resolve. The original four-person scene, shared wardrobe and original exports remain available unchanged below.

### What to inspect

- [Clothed clay views](../Art/Concepts/Hero/Hero1_Clay.png), [jaw profile](../Art/Concepts/Hero/Hero1_Profile.png), [textured jaw and neck](../Art/Concepts/Hero/Hero1_Jaw.png), [helmet and face](../Art/Concepts/Hero/Hero1_Head.png). The chin now has a broader pad, an upward turn toward the ear and an underside that sweeps back to the throat. The head sits 32 mm lower and 14 mm farther forward than the original on the same rig. A raised trapezius, turned collar and bound undershirt fill the space under the jaw. The helmet tips up 6.8° to reveal the eyes. The lamp socket is unchanged, so verify the beam against the new brim angle in game. The eyelids, ear rims, lips, short curls and individual beard tufts are geometry.
- [Turnaround](../Art/Concepts/Hero/Hero1_Turnaround.png), [belt and rolled sleeves](../Art/Concepts/Hero/Hero1_Waist.png), [boots](../Art/Concepts/Hero/Hero1_Boots.png). The leg panels extend into the waist under the belt. The suit keeps the original two swap boundaries. Tools carries one shoulder strap traced over the dressed torso, two buckles, the belt and the pouch. Orange tape with a silver centre follows the sleeve and trouser folds. Fit the eight named parts together with the back slot empty for this review.
- [Hair and beard revision](../Art/Concepts/Hero/Hero1_Hair_Before_After.png) and [front, three-quarter, ear and nape views](../Art/Concepts/Hero/Hero1_Hair.png). Ellis wears a short coiled crop. A textured scalp follows the recessed temples and the ear line. Opaque curls break the contour. Curved wisps sit over the shaded jaw, with more grey at the chin and a lighter transition at the cheek.
- [Glove revision](../Art/Concepts/Hero/Hero1_Hands_Before_After.png), [fitted glove](../Art/Concepts/Hero/Hero1_Hands.png), [palm, back and flexion](../Art/Concepts/Hero/Hero1_HandStudy.png), [first-person grips](../Art/Concepts/Hero/Hero1_FP.png). A new leather shell wraps the thumb saddle and knuckles. Four tapered fingers have independent lengths, joint rolls and a progressive resting curl. A knit return closes the wrist against the extended forearm. The wrist opening is deliberately visible on the detached glove study. The first-person pair has separately drafted gripping surfaces, the same dorsal panel and cuff, and the existing receiver and wrist datums. The inspection view includes the normally off-camera sleeve ends.
- [Idle](../Art/Concepts/Hero/Hero1_Idle.png), [walk](../Art/Concepts/Hero/Hero1_Walk.png) and [run](../Art/Concepts/Hero/Hero1_Run.png). The five columns show phases 0, 1/8, 1/4, 3/8 and 1/2 from different angles. The pelvis and shoulder girdle rotate in opposition. The forearm trails the upper arm and the heel lifts around a planted toe. The original 30 fps durations and travel rates below still apply.
- [Upper-body poses](../Art/Concepts/Hero/Hero1_Reach.png) show LongGun, Reload, Carry, Drive and Ladder from left to right. These are rig poses without held props. Use the first-person sheet for the weapon fit.

### Comparison log

| Saved plate | What changed or became visible |
|---|---|
| [01](../Art/Concepts/Hero/Hero1_round1.png) | Initial redraft. High throat, exposed chest edge and hands suspended over the pockets. |
| [02](../Art/Concepts/Hero/Hero1_round2.png) | Recessed throat, folded collar points and wider stance. The elbow broke through the cloth and the neck still looked long. |
| [03](../Art/Concepts/Hero/Hero1_round3.png) | Lowered the head, tucked away the hidden forearm, reshaped the cuff and recut the waist. |
| [04](../Art/Concepts/Hero/Hero1_round4.png) | Smoothed the jaw planes, varied the stubble, aged the leather and enamel, and deepened compressed folds. Neutral pose exposed loose pouch attachments. |
| [05](../Art/Concepts/Hero/Hero1_round5.png) | Rejoined pouch tabs to the belt, reworked the throat, narrowed the lids and rebuilt both glove sets. |
| [06](../Art/Concepts/Hero/Hero1_round6.png) | Settled the pelvis and feet onto the deck and adjusted the wrists at the pockets. |
| [07](../Art/Concepts/Hero/Hero1_round7.png) | Replaced the long, solid hair clumps and spiky beard. Refined the gaze, the arm path past the pouch and the outside knee in both strafes. |
| [08](../Art/Concepts/Hero/Hero1_round8.png) | Lowered the head another 18 mm and raised the collar and shoulder slope. |
| [09](../Art/Concepts/Hero/Hero1_round9.png) | [Lid and beard study](../Art/Concepts/Hero/Hero1_face_round9.png). Revised the eye apertures and gaze, closed the mouth, raised cheeks and added moustache fibres, creases and varied skin roughness. |
| [10](../Art/Concepts/Hero/Hero1_round10.png) | Straightened the torso and joined the legs at the fly. Removed the overhanging seat panel. |
| [11](../Art/Concepts/Hero/Hero1_round11.png) | Lowered the shoulder seam and gathered the sleeves into the turned cuffs. |
| [12](../Art/Concepts/Hero/Hero1_round12.png) | Shifted weight onto one leg, straightened the knees and concentrated lower leg folds above the boots. |
| [13](../Art/Concepts/Hero/Hero1_round13.png) | Replaced long streaks with fine canvas grain, oil blooms and faded wear. Recut the leather pouch UVs. |
| [14](../Art/Concepts/Hero/Hero1_round14.png) | Fitted two-tone work tape to the deformed cloth. |
| [15](../Art/Concepts/Hero/Hero1_round15.png) | Extended the wrists into the gloves and rested the hands at the pockets. |
| [16](../Art/Concepts/Hero/Hero1_round16.png) | Replaced both braces with one strap. Traced the pocket welts over the pressed panels. The reload sweep caught the glove passing through the new strap. |
| [17](../Art/Concepts/Hero/Hero1_round17.png) | Turned the collar lining inward, added undershirt binding, feathered brows, lifted the mouth corners and moved both wrists forward together during reload. |

### Build and checks

The review tree uses the same identifiers, [53 bone parents and endpoints](../Art/ExportHero/Hero1/skeleton.json), socket conventions, clip names and hide lists. It is staged separately so no other outfit silently acquires this worker's sleeves, strap or pouch. Portrait is a staging pose only. Rigged parts are Drill, Boiler, Ellis, Hide, Beacon, Tools, Mug and Shift. FP_Boiler and FP_Hide replace the third-person arms in the grip view. [Triangle counts](../Art/ExportHero/Hero1/triangles.json) total **59,657 dressed** at LOD0 and **20,803 after import** at LOD1. The two first-person pieces together cost 22,000 triangles at LOD0, outside the third-person count.

[FBX readback](../Art/ExportHero/Hero1/checks.json) checks 20 skinned FBXs and all 19 clips. Each imported mesh has one material, UV0, normalized weights and no more than three influences per vertex. No imported UV triangles collapsed. Blender drops 56 triangles from Drill, 12 from Tools and 50 from FP_Hide on LOD1 import. All LOD0 counts match. [Map checks](../Art/ExportHero/Hero1/textures.json) cover 50 PNGs, including the exclusive RGB Paint masks. Ellis and Boiler use 4096² atlases, Drill and FP_Boiler use 2048², and the small pieces use 1024². Each atlas reuses swatches. The whole atlas resolution is larger than the pixels allocated to the facial surface. The green suit shares the main channel across the waist. Wear and skin remain outside the recolour mask.

[Source scripts](../Art/Blender/Hero/hero1_run.py) run with Blender 5.3, five threads, idle priority and no audio. From the project root use `python -B Art/Blender/Hero/hero1_run.py`, followed by `python -B Art/Blender/Hero/hero1_checkmaps.py`. The map builder uses local NumPy, OpenCV and Pillow. Rebuild in order so the temporary relaxed panels and projection grids come from the current cut. The cloth solver settles five pinned sleeves, legs and torso panels for 11 frames. The average displacement is under 1 mm. Most silhouette folds come from drafting the compressed fabric directly into the geometry. Turned edges and cuff returns carry thickness. The dense parametrically sculpted surfaces are sampled into tangent normals and eight-direction local occlusion folded into BaseColor. This method leaves open panel interiors and does not simulate moving cloth or bake full-scene occlusion. The Adobe before-and-after skill's local comparison helper laid out the original Blender renders for the three before/after plates. Run `Art/Blender/Hero/hero1_compare.ps1 -Round 17` and then `-Round 0` in PowerShell for the two concept comparisons and the gun plate. The face comparison enlarges a 198 × 225 pixel detail from the original painting. The right panels are direct Blender renders.

[Flat deck measurements](../Art/ExportHero/Hero1/floor.json) place the lowest sole within 0.05 cm of the deck during sampled stance in Idle, Walk and Run. The airborne phase peaks just under 4 cm for the lower boot in Run. The FBX test tracks the toe pivot from the ankle and ball joint, including the heel rise, with the specified travel speed applied. Maximum planted drift stays below 0.001 cm. [Full-frame contact tests](../Art/ExportHero/Hero1/gear-contact.json) cover gloves against Tools (belt, strap and pouch) and trousers, plus mug against trousers, over 980 frames across all 19 clips. The check includes the last frame of Fall and omits duplicate loop endpoints. After shifting the deepest part of the reload 69 mm forward, no contact was detected for those three pairs in those clips. The checks use the evaluated source meshes. The 19 imported clips are checked separately for skeleton, duration, motion and end poses. The separate pocket pose buries fingers under the pocket edge and the mug overlaps the thigh pocket. Other joint interfaces deliberately overlap. The FBX report samples other pairs in all 19 clips.

The [1917 comparison](../Art/Concepts/Hero/Hero1_1917.png) shows the remaining gap. The gun has sharper material transitions and finer hardware wear. The boots, rectangular pouch and mug look cleaner and squarer than in the painting. The suit still has less crushed fabric across the thighs and elbows, a more distinct shoulder cap and a more regular outline to the patches. The expression is more guarded, with sharper lids, a wider jaw, a more even hairline at the nape and more distinct light bristles in the beard. The collar still has a deep shadow on the far side of the neck. At close range the nose tip reads sharply in profile, and the shoulder seam shows small dark pinches. The glove study also shows simplified finger webs. Fingers and pocket mouths overlap in the staged pose. The rag, pouch and mug follow the pelvis rigidly. Socket fit in the engine, garment collisions and moving prop contact still need game-side review. No changes to the other workers or other equipment are included in this pass.

## Original four-person kit

Open [the Blender 5.3 line-up](../Art/Blender/Scenes/Hero_WorkingParty.blend) and use F12 for the painted costumes. The solid viewport shows base textures. Keep the scene and the [export tree](../Art/ExportHero/) in their relative locations. [Item and look data](../Art/ExportHero/kit.json) is machine-readable. All equipment effects below are proposed. No gameplay or import code is included.

[Line-up](../Art/Concepts/Hero/Lineup.png) · [Faces](../Art/Concepts/Hero/Faces.png) · [Wardrobe](../Art/Concepts/Hero/Outfits.png) · [First-person fit](../Art/Concepts/Hero/FirstPerson.png)

[Head](../Art/Concepts/Hero/Head.png) · [Body](../Art/Concepts/Hero/Body.png) · [Hands](../Art/Concepts/Hero/Hands.png) · [Back](../Art/Concepts/Hero/Back.png) · [Boots](../Art/Concepts/Hero/Boots.png) · [Belt](../Art/Concepts/Hero/Belt.png)

[Idle, walk, run, drive](../Art/Concepts/Hero/Poses_1.png) · [Carry, strafe, crouch](../Art/Concepts/Hero/Poses_2.png) · [Ladder, push, sit, drone](../Art/Concepts/Hero/Poses_3.png) · [Weapons and bite](../Art/Concepts/Hero/Poses_4.png) · [Fall, wave, point](../Art/Concepts/Hero/Poses_5.png)

## Assembly

One adult pattern stands about 180 cm in boots. Drill and Broad are the two trouser and hip builds. Choose one build, one face, a matching upper garment and one piece in each other slot. Broad uses the same Body name followed by Wide. Both cuts accept the same gloves, boots, belts, packs and heads. Ellis, Kit, Mo and Ren include the neck, hair and ears. Filter contains its own hood and closes the neck, so omit the entire Face mesh for that selection. An optional keepsake hangs on the rear left belt. Parcel and Controller are separate pose props.

The base is partitioned at garment boundaries. There is no unclothed torso or hidden skin under the trousers. The jacket includes both arms, the gloved hands own the fingers and the boot meshes own the feet. Exchange whole slot components together and keep the base, body, gloves and boots equipped. All LODs share the same rest rig. Use one animation leader for the third-person components. Attach each full skinned component at the character origin with identity transform.

Each folder contains SK_&lt;name&gt;.fbx, SK_&lt;name&gt;_LOD1.fbx and five T_&lt;name&gt; PNGs. One material and UV0 per mesh. The base, faces, jacket cuts and first-person sleeves are 2048 square. Other pieces are 1024 square. Use sRGB on BaseColor alone. Normals are tangent +Y. Flip green on UE import as in [the weapon standard](MATCH-GUNS.md). Roughness and Metallic are grayscale. Paint is linear RGB8. Main, trim and secondary use #46594F, #BD8C32 and #555A57. Preserve the unpainted fraction, wear and fixed signs. The scene uses the project's linear-luminance recolouring function. The original finish bypasses that function.

## Skeleton and attachment points

[All 53 bone names, parent names and rest endpoints](../Art/ExportHero/skeleton.json) are in Blender millimetres. X is forward, Z is up and anatomical left is positive Y in Blender. Convert to game centimetres by dividing by ten and negating Y. The origin is on the deck below the pelvis. Root stays put. The pelvis drives the height changes.

- root → pelvis → spine_01 → spine_02 → spine_03 → neck_01 → head
- spine_03 → clavicle → upperarm → lowerarm → hand on each side
- hand → thumb, index, middle, ring and pinky chains, each with _01 to _03
- pelvis → thigh → calf → foot → ball on each side. Limb and digit names end in _l or _r.

Proposed socket anchors below are **component-space points in the reference pose, in game cm**. Convert through the inverse rest bone transform before creating local sockets. Align the gun bore or light beam with forward in the intended pose. The skeleton has no extra UE socket assets.

| Suggested socket | Parent | X, Y, Z | Purpose |
|---|---|---|---|
| Grip_R | hand_r | 7, 30, 80.7 | Palm centre. Fit the weapon grip here |
| Grip_L | hand_l | 7, -30, 80.7 | Support-hand target |
| Lamp | head | 17.3, 0, 174.4 | Just in front of the cage |
| Pack | spine_03 | -18.7, 0, 130 | Centre of the frame rails |
| Handset | spine_03 | 40.1, 0, 119.5 | Controller centre, Drone |
| Cargo | spine_03 | 47.7, 0, 107.1 | Parcel centre, Carry |
| Keepsake | pelvis | -6.2, -18.8, 103.7 | Belt loop |

## First person

Pair FP_Boiler, FP_Quilt, FP_Crossing or FP_Oilskin with FP_Hide, FP_Gauntlet, FP_Magnet or FP_Guard. Each FBX contains two separately weighted islands controlled by hand_r and hand_l. These use gun-component coordinates on the common skeleton. Keep the viewmodel in its own reference pose and drive the two hand bones independently. Hide the support side for a one-handed pistol. Do not copy full-body animation onto these pre-posed meshes.

The source glove profiles come from [hands.py](../Art/Blender/hands.py) and the wrist bend from [hand2.py](../Art/Blender/hand2.py). The supplied hand_r reference is the H9_1 pistol grip at (-4, 0, -66) mm. The hand_l reference is the H9_3 compact support at (226, 0, -36) mm. Translate both right-hand islands (-1, 0, -16) mm for H9_3. For H9_4 raise the left grip 4 mm. The [fit render](../Art/Concepts/Hero/FirstPerson.png) rebuilds the project receivers without their baked gloves. Existing weapons with merged gloves need those old surfaces removed or hidden during integration. Other long-gun fore-ends, the two-handed pistol stub, turret and bucket have their own grips and need their own placement checks. These files do not replace those original meshes.

## Gear

Each pick replaces its previous slot. The hide column lists additional sections to suppress. A dash means the garment is already cut to fit. Each effect is a proposal for tuning.

| Slot | Mesh | Name | Suggested effect | Hide |
|---|---|---|---|---|
| Head | Beacon | Second Sunrise | Extend headlamp runtime by 40% | - |
| Head | Weld | Brief Eclipse | Reduce welding flash duration by 60% | - |
| Head | Muffs | Pardon? | Halve noise-induced aim shake | - |
| Head | Filter | Fresh Air Supplement | Double time in fumes | Face |
| Body | Boiler | One Size Pending | Add 4 kg of carrying capacity | - |
| Body | Quilt | Tea Break | Reduce cold stamina drain by 25% | - |
| Body | Crossing | Right of Way | Reduce frontal bite damage by 30% | - |
| Body | Oilskin | Indoor Weather | Halve wet stamina drain | - |
| Hands | Hide | Both Supplied | Speed up looting by 15% | - |
| Hands | Gauntlet | Still Warm | Reduce contact burn damage by 40% | - |
| Hands | Magnet | Loose Change | Increase loose cartridge pickup radius by 25 cm | - |
| Hands | Guard | Do Not Feed | Halve forearm bite damage | - |
| Back | Rolltop | Personal Effects | Add six general inventory spaces | - |
| Back | Frame | Some Assembly | Reduce crate carry slowdown by 20% | - |
| Back | Hopper | Pocket Change | Add 120 rounds of loose ammunition capacity | - |
| Back | Relay | Out of Office | Extend drone control range by 30 m | - |
| Boots | Shift | Clock In | Reduce walking stamina cost by 10% | - |
| Boots | Waders | Dry Enough | Raise the safe wading limit by 20 cm | - |
| Boots | Toecap | Mind the Step | Halve damage from dropped loads | - |
| Boots | Quiet | Accounts Department | Reduce footstep hearing radius by 25% | - |
| Belt | Tools | Minor Adjustment | Speed up field repairs by 15% | - |
| Belt | Mags | One More | Add two ready magazine slots | - |
| Belt | Aid | Paper Cut | Reduce bandaging time by 20% | - |
| Belt | Scanner | Lost and Found | Reveal salvage within 8 m | - |

## Wardrobe

The eight looks are paint recipes with one belt keepsake each. The example loadouts show the dressing room arrangement. Applying a look changes colours and keepsake only. Keep the equipped items and all their gameplay effects.

| Look | Main / trim / secondary, sRGB hex | Example meshes in sheet order |
|---|---|---|
| First Warning | 46594F BD8C32 555A57 | Drill, Ellis, Boiler, Beacon, Hide, Rolltop, Shift, Tools, Mug |
| Half Day | 324B63 E1BB63 515762 | Broad, Kit, QuiltWide, Muffs, Gauntlet, Frame, Shift, Scanner, Pass |
| Right of Way | 67584B C8973B 46494B | Broad, Mo, CrossingWide, Weld, Guard, Hopper, Toecap, Tools, Pencil |
| Mostly Dry | 996E32 D2C6A6 49524C | Drill, Oilskin, Filter, Hide, Relay, Waders, Mags, Whistle |
| Night Shift | 24282B DE7029 454B4C | Drill, Mo, Boiler, Muffs, Magnet, Relay, Quiet, Aid, Pass |
| Lost Property | 594455 C4A478 3E3842 | Broad, Ellis, QuiltWide, Beacon, Gauntlet, Rolltop, Waders, Aid, Mug |
| Tea Service | D8CEAE 792E28 827965 | Drill, Ren, Crossing, Weld, Magnet, Frame, Quiet, Scanner, Pencil |
| Last Ferry | 536B5C DDAC43 374842 | Broad, OilskinWide, Filter, Hide, Hopper, Toecap, Mags, Whistle |

## Motion

30 fps, in place. Each clip includes a closing sample after the listed intervals. Ground speeds are magnitudes. StrafeL travels to character left, StrafeR to character right and Ladder upwards.

| Clip | Intervals | Seconds | cm/s | Mode |
|---|---:|---:|---:|---|
| Idle | 90 | 3.0 | 0 | Loop |
| Walk | 30 | 1.0 | 130 | Loop |
| Run | 22 | 0.733 | 330 | Loop |
| Drive | 90 | 3.0 | 0 | Loop |
| Carry | 36 | 1.2 | 90 | Loop |
| StrafeL | 24 | 0.8 | 72 | Loop |
| StrafeR | 24 | 0.8 | 72 | Loop |
| Crouch | 60 | 2.0 | 0 | Loop |
| Ladder | 40 | 1.333 | 60 | Loop |
| Push | 40 | 1.333 | 65 | Loop |
| Sit | 90 | 3.0 | 0 | Loop |
| Drone | 75 | 2.5 | 0 | Loop |
| Pistol | 60 | 2.0 | 0 | Loop |
| LongGun | 60 | 2.0 | 0 | Loop |
| Reload | 54 | 1.8 | 0 | Once |
| Bitten | 28 | 0.933 | 0 | Once |
| Fall | 48 | 1.6 | 0 | Once |
| Wave | 60 | 2.0 | 0 | Once |
| Point | 48 | 1.6 | 0 | Once |

## Build and inspection

The [crew concept](../Art/Concepts/Hero/Concept_Crew.png) set the proportions, double bands and repaired knees. The [equipment concept](../Art/Concepts/Hero/Concept_Equipment.png) set the roll, tubular rack, flared bin and radio reel silhouettes. Green drill was the lead choice because the safety bands read clearly at a distance while leaving the shoulders free for pack straps. The 3D assets were scripted from scratch except for the project's existing grip surfaces used in first person. The game receivers in the fit proofs are generated from the project's scripts. No external mesh or motion downloads.

Run from the project root with system Python, NumPy, SciPy, Pillow and Blender 5.3 installed in Program Files.

```
python -B Art/Blender/Hero/run.py
```

The [launcher](../Art/Blender/Hero/run.py) runs one headless Blender job at a time at idle priority, five threads, factory startup, no audio. Individual jobs are maps, build, check, floor, proof, gripproof, scenecheck and manifest, in that order. The optional core, rest, motion and parts=Drill,Broad jobs can rebuild subsets. Scripts and the two image prompts are in [Art/Blender/Hero](../Art/Blender/Hero/). The launcher writes per-job logs under the system temporary directory. Run manifest after editing the catalogue. Its stdout contains replacement gear, wardrobe and motion tables for this file.

### Measurements and remaining work

- [FBX readback](../Art/ExportHero/checks.json) covers 96 mesh files and 19 animation files. The conservative maximum is **43,454 triangles** at LOD0, including one keepsake. Even adding both pose props is within 45k. This sum uses the larger part in each slot before interchange. [Source counts](../Art/ExportHero/triangles.json) can be slightly higher than readback. Blender drops very small details at import, especially individual first-person stitches at LOD1. Imported LOD1s run approximately 34–36% of LOD0.
- All parts have one slot, one UV set, normalized skinning and at most four influences. The [map audit](../Art/ExportHero/textures.json) checks dimensions, profile-free RGB Paint, exclusive channels and a sum no greater than 255. The atlas deliberately reuses material swatches. Some narrow panels stretch the grain, and the cloth and edge wear are procedural. The heads are stylized, with simplified hair, eyelids and fixed expressions. They still fall short of the realism of the painted concepts.
- Walk, Run, Carry, Push and both strafes had under 0.001 cm maximum stance drift at the imported ankle after adding the listed travel speed. This metric covers planted samples on a flat surface. [Floor tests](../Art/ExportHero/floor.json) check the Shift sole geometry and either boot against the other on every strafe frame. The fall settles against the deepest pack. Clearance at the end ranges from about 0.1 cm on Hopper to 4 cm on Rolltop. The pose will float without a pack. The ladder needs rung matching and the seat, steering wheel, crate and controller need final contact adjustment in game.
- The fit test compares 188 pairs in each of eight poses on the source rig. It counts intersecting triangles, including intentionally buried cuffs and straps. It does not certify every combination or in-between frame. Watch the hood skirt against pack straps, long coat through the lap, plate harness under the shoulder straps, belt pouches and the sleeve edges of the gauntlets. Harness clearance is generous on the slim cut. Small contacts and gaps remain. Fingers curl procedurally. Reload is a hand motion and needs magazine attachment events. There are no facial controls, dynamic cloth, physical ragdoll or vehicle constraints in this delivery.
- The line-up reopened with four instances of the same rig, 35 visible skinned parts and all 150 image paths resolved. The 3D sheets use the source geometry, material maps and sampled poses. Reduced first-person detail may differ in FBX. Unreal was not launched. Retargeting, sockets, colour selection, clipping at gameplay camera angles, root conventions on engine import and gameplay effects all remain unverified in engine.

## Skill inventory

Used **imagegen** with the built-in image tool for both concept sheets. The [exact prompt set](../Art/Blender/Hero/concept-prompts.txt) is in crew / equipment order. Used **plugin-management:plugin-management** for capability discovery. The Ellis review also used **adobe-before-and-after-image-edit** locally to assemble the comparisons. No dedicated Blender, 3D asset pipeline or game studio skill was exposed. Blender's Python API, the game's own art scripts and the numeric validators did the modelling and verification.

Complete available skill set, grouped by provider. The other skills did not have a role in building these local, silent Blender assets.

- System — imagegen, openai-docs, skill-creator, skill-installer.
- Adobe — adobe-batch-edit-photos, adobe-before-and-after-image-edit, adobe-cleanup-audio, adobe-create-mockups, adobe-create-social-variations, adobe-design-from-template, adobe-design-to-pdf, adobe-edit-quick-cut, adobe-expand-image, adobe-firefly-boards, adobe-fonts, adobe-match-style, adobe-product-photo-cutout, adobe-remove-replace-objects, adobe-retouch-portraits, adobe-standardize-headshots, adobe-stock-search-and-license, adobe-summarize-media.
- Audio — audiogen:generate-audio.
- Pages — pages:maintain-space, pages:manage-schedules, pages:organize-space, pages:page-comments, pages:write-page.
- Plugin management — plugin-management:plugin-management.
- Sites — sites:sites, sites:sites-remix.
- Video — video-tool:video-understanding.
- Visualization — visualize:visualize.
- Work pets — work-pets:create-pet, work-pets:pets, work-pets:update-pet.
