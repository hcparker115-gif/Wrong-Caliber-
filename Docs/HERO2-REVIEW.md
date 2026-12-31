# Wrong Caliber | Ellis II

**Head review stopped after attempt 3.** The skull is closed. The close-up still falls short of the reference. This is a head study and does not replace the existing playable wardrobe.

[Orthographic reference](../Art/Concepts/Hero/Hero2_reference.png) · [Reference prompt](../Art/Concepts/Hero/Hero2_reference_prompt.txt) · [Six close-ups](../Art/Concepts/Hero/Hero2_head_vs_Reference.png) · [Original painting and latest head](../Art/Concepts/Hero/Hero2_face_vs_Concept.png) · [Packed Blender scene](../Art/Concepts/Hero/Hero2.blend) · [Head exports](../Art/ExportHero2/)

## What changed

I built new geometry, a new skin projection and a new groom. The existing skeleton supplies 53 names, parent relationships and bind landmarks. The scene contains the retopologized skin, a separate groom and a hidden dense sculpt. The original crew kit and Hero1 files are unchanged.

I traced front and side cross sections on the new sheet and combined them in one periodic surface. A smooth lateral distance-field union joins the ears to the skull. Their outer rim and concha, the nose, alae, closed nostril pockets, lips, eyelids, jaw and neck are continuous relief on that surface. The ends are capped. The retopology uses concentric loops at the mouth and orbits. I sampled the high surface into a tangent normal map, local occlusion and curvature. Occlusion is a multiscale approximation. The colour projection blends frontal, lateral, rear and inset ear views, with low-frequency illumination correction. The 2,734 separate hair cards carry the curls, brows, moustache and chin stubble.

The eye treatment is the biggest unfinished item. The spherical eye surfaces are integrated into the closed face and the irises are projected. Independently seated eyeballs and fully wrapping lids remain unbuilt. At the outer corners the projected gaze stretches and looks cloudy. The alar underside still pinches, the ears lose shape from the front, and a shelf under the mandible interrupts the transition to the neck. The beard and brows form conspicuous dark clumps. Highlights from the painting remain in the skin texture.

## Three attempts

| Close-up | Registered outline | Mean absolute front error | Mean absolute side error | Observation |
|---|---|---:|---:|---|
| [1](../Art/Concepts/Hero/Hero2_head_round1.png) | [Overlay](../Art/Concepts/Hero/Hero2_overlay1.png) | 7.30 px | 112.76 px | The depth calculation treated a full diameter as a radius. The head overran the profile frame. A duplicate eye appeared at the temple. |
| [2](../Art/Concepts/Hero/Hero2_head_round2.png) | [Overlay](../Art/Concepts/Hero/Hero2_overlay2.png) | 7.31 px | 9.55 px | Fixed depth and camera blending. The far eyelid protruded and scalp colour crossed the ear. |
| [3](../Art/Concepts/Hero/Hero2_head_round3.png) | [Overlay](../Art/Concepts/Hero/Hero2_overlay3.png) | 5.42 px | 4.02 px | Refit the occiput, orbit, jaw and nose. Resampled the ears and added the groom. The mechanical checks pass. The facial detail still fails the visual review. |

The cyan trace uses mesh edge intersections at each scanline. The [error calculation](../Art/ExportHero2/Ellis/fit_3.json) compares both contour edges at 13 manually marked front heights and 18 profile heights on 430-pixel reference crops. The target includes hair. The contour measures the skin mesh alone. The ear reference shows the same single inset for each ear. The two rendered ear views are independent.

## Measured checks

[Reimported Blender FBXs](../Art/ExportHero2/readback.json) use the same parent hierarchy. Each part has one UV set and one material. The open alpha cards are a separate part and excluded from skin topology counts.

| Skin after import | LOD0 | LOD1 |
|---|---:|---:|
| Triangles | 22,698 | 7,944 |
| Connected pieces | 1 | 1 |
| Boundary edges | 0 | 0 |
| Non-manifold edges | 0 | 0 |
| Inconsistent edges | 0 | 0 |
| Flipped faces | 0 | 0 |
| Degenerate faces | 0 | 0 |
| Non-adjacent self-intersection pairs | 0 | 0 |
| Maximum influences | 3 | 3 |
| Maximum weight sum error | 3.06 × 10⁻⁸ | 1.18 × 10⁻⁷ |
| Signed volume | +5.945 L | +5.944 L |

The groom adds 5,468 triangles at LOD0 and 1,914 at LOD1. The head and groom total 28,166 triangles at LOD0. Neither total is a full character budget.

[Daylight test](../Art/Concepts/Hero/Hero2_daylight.png) · [Raw counts](../Art/ExportHero2/Ellis/daylight_3.json) · [Inverted control](../Art/Concepts/Hero/Hero2_inverted_control.png) · [Control counts](../Art/ExportHero2/Ellis/daylight_control.json)

The LOD0 skin alone produced **0 enclosed magenta pixels in 778,647 head pixels over 24 views**. Each cell is 320 × 320. From left to right yaw advances from 0° to 315° in 45° steps. Rows use pitches of 0°, −39° and +37°. The test uses black front faces, transparent backfaces, no scene lights, and magenta emission in the world and inside the head, nose, ears and neck. A four-connected flood from the edge removes exterior magenta. An automatic winding recalculation inverted the entire third head during export. The inverted control exposed 281,243 enclosed pixels. Retaining the original outward winding restored positive volume and the final export passed reimport. The light test is from Blender, with backface rejection simulated in the shader.

The three-attempt stop applies before the body. No Hero2 body, clothing, gear, lamp, full-body comparisons, animation extremes or clothing daylight tests were produced. No in-engine validation was performed.

## Files and reproduction

The [build scripts](../Art/Blender/Hero2/) use Blender 5.3 in the background with audio disabled, five threads and idle priority. From the project root, run the commands individually in the following order with no other Blender job running. They regenerate the third head only. The code uses a shared temporary directory for intermediate sampling grids.

~~~powershell
python -B Art/Blender/Hero2/build.py 3
python -B Art/Blender/Hero2/trace.py 3
python -B Art/Blender/Hero2/groom.py
python -B Art/Blender/Hero2/run.py 3 review leak
python -B Art/Blender/Hero2/lightcheck.py 3
python -B Art/Blender/Hero2/run.py 3 save
powershell.exe -NoProfile -ExecutionPolicy Bypass -File Art/Blender/Hero2/compare.ps1 -Round 3
powershell.exe -NoProfile -ExecutionPolicy Bypass -File Art/Blender/Hero2/face.ps1
~~~

## Covered crew drawings

[Numbered comparison](../Art/Concepts/Hero/masks.png) · [Prompts](../Art/Concepts/Hero/masks_prompts.txt)

1. [Hard hat, round goggles and two-filter half-mask](../Art/Concepts/Hero/masks_1.png)
2. [Hinged welding shield and leather bib apron](../Art/Concepts/Hero/masks_2.png)
3. [Starting cap, dust goggles and knotted scarf](../Art/Concepts/Hero/masks_3.png)
4. [Single-lens dust hood and hose to hip canister](../Art/Concepts/Hero/masks_4.png)
5. [Loader helmet, plate visor, caged lamp and shoulder guards](../Art/Concepts/Hero/masks_5.png)

The built-in imagegen tool produced the five full-length drawings and portraits using the original crew painting. The numbered sheet places crops of the same images in columns. All five are concept drawings. Shared-head fit and readability at 50 metres are design goals awaiting a model and camera test.