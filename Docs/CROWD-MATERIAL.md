# Crowd vertex animation material

Use one material instance per variant and LOD. Bind the matching FBX, Pos and Nrm from `Art/Export/Crowd/crowd.json`. The same graph drives all eight meshes. The mesh is already posed at Shamble frame zero. Its pivot is on the floor, forward is +X and up is +Z. Both EXRs use Unreal axes (Blender Y negated). Position values are signed centimetre offsets. Normals are signed unit vectors in instance space.

## Import

* Import the FBX as a static mesh at the original scale with scene units converted to cm. Preserve the file axes, leave Force Front XAxis off and check for a roughly 175 cm standing height. Disable automatic LOD reduction, Nanite and Generate Lightmap UVs. Enable **Use Full Precision UVs** in mesh build settings for every LOD, then apply and rebuild. Half UVs can address a neighbour on these widths. UV0 points to the variant's original baked `Zombie_<V>_LOD0` atlas. Keep UV1 (`VAT`) intact. Use channel 2 or higher for any lightmap.
* Import **both** EXRs as ordinary 2D data textures. Set sRGB off, compression HDR (uncompressed FloatRGBA / RGBA16F), filter Nearest, address X and Y Clamp, Mip Gen Settings NoMipmaps, LOD bias 0, Never Stream on and virtual texture streaming off. Disable resizing, padding, color conversion, green flipping and normal-map detection. Confirm signed values and original dimensions survive cooking. BC6H and normal-map compression lose required data.
* Use an opaque Default Lit material with **Used with Instanced Static Meshes** enabled and **Tangent Space Normal** disabled. Use the original base color, metallic and roughness at UV0. Cavity is already in base color. The normal EXR supplies the animated normal directly. A tangent-space detail map would need a matching animated tangent frame.
* Extend the mesh bounds to cover `bounds_min_cm` through `bounds_max_cm` from the manifest, allowing a small margin. These are absolute local extrema across the clips. For each axis use positive extension `max(0, bakedMax - restMax)` and negative extension `max(0, restMin - bakedMin)`. Leave WPO displacement unclamped or allow at least 230 cm times maximum instance scale. Keep WPO enabled throughout the visible VAT range.

## Time and instance data

Allocate four custom floats per instance before population. Use a non-periodic game Time node in seconds and set the start time from the same game clock. Set all four values explicitly, including rate 1 for normal playback. Update the start time when changing clips.

| Custom float | Custom input | Meaning |
|---|---|---|
| 0 | StartSec | Start time, backdate to vary initial phase |
| 1 | Anim | 0 Shamble, 1 ReachOverWall, 2 Fall |
| 2 | Rate | Nonnegative multiplier, 0 holds the first sample |
| 3 | Dirt | Stable random value in [0,1] |

| Clip | First row | Count | Playback at 15 fps |
|---|---:|---:|---|
| Shamble | 0 | 24 | 1.6 s loop |
| ReachOverWall | 24 | 30 | 2 s loop |
| Fall | 54 | 28 | Clamp at 1.8 s, hold row 81 |

All textures are 82 pixels tall with **one row per frame**. Row zero is the file's top scanline. UV1.x is `(vertex + 0.5) / width`. UV1.y is 0.5 and unused. Imported seam duplicates keep their own lookup coordinates. No vertex ID or per-pixel UV interpolation is involved.

## Vertex-stage Custom expression

Set Output Type to Float3. Add three Additional Outputs named `LocalOffset` (Float3), `WorldNormal` (Float3) and `Tint` (Float3). The main return value connects directly to **World Position Offset**. The LocalOffset output is available in instance-local centimetres before rotation and scaling.

Wire TextureObjectParameters `PosTex` and `NrmTex` as Texture2D with Linear Color sampler type. Connect TextureCoordinate index 1 to `VAT`, Time to `NowSec`, and the four PerInstanceCustomData nodes as listed above. Provide three Float3 inputs `AxisX`, `AxisY`, `AxisZ`. Build them with TransformPosition nodes from **Instance & Particle Space** to **Translated World Space**. Transform the origin and the three unit points. Subtract the transformed origin from each transformed point. These basis vectors include instance scale and exclude translation. Use orthogonal, nonzero instance axes.

```hlsl
uint w, h;
PosTex.GetDimensions(w, h);
int col = clamp((int)floor(VAT.x * (float)w), 0, (int)w - 1);
int clipID = clamp((int)floor(Anim + 0.5), 0, 2);
int firstRow = (clipID == 0) ? 0 : ((clipID == 1) ? 24 : 54);
int count = (clipID == 0) ? 24 : ((clipID == 1) ? 30 : 28);
float phase = max(0.0, NowSec - StartSec) * max(0.0, Rate) * 15.0;
phase = (clipID == 2) ? min(phase, (float)(count - 1)) : fmod(phase, (float)count);
int a = (int)floor(phase);
int b = (a + 1 < count) ? a + 1 : ((clipID == 2) ? a : 0);
float t = frac(phase);
int3 ia = int3(col, firstRow + a, 0);
int3 ib = int3(col, firstRow + b, 0);
LocalOffset = lerp(PosTex.Load(ia).xyz, PosTex.Load(ib).xyz, t);
float3 na = NrmTex.Load(ia).xyz;
float3 nb = NrmTex.Load(ib).xyz;
float3 n = lerp(na, nb, t);
if (dot(n,n) < 1e-8) n = na;
if (dot(n,n) < 1e-8) n = float3(0,0,1);
// Inverse transpose for orthogonal axes, including nonuniform scale.
WorldNormal = normalize(AxisX * (n.x / dot(AxisX, AxisX)) +
                        AxisY * (n.y / dot(AxisY, AxisY)) +
                        AxisZ * (n.z / dot(AxisZ, AxisZ)));
Tint = lerp(float3(1.03,1.02,1.0), float3(0.72,0.64,0.54), saturate(Dirt));
return AxisX * LocalOffset.x + AxisY * LocalOffset.y + AxisZ * LocalOffset.z;
```

Pass WorldNormal through a **VertexInterpolator**, normalize the result in the pixel graph and connect it to Normal. Pass Tint through a separate VertexInterpolator and multiply the result by the UV0 base color. This keeps texture lookups in the vertex stage. Do not transform the main return again. For velocity passes, supply previous game time via Previous Frame Switch and retain previous instance transforms.

## Travel and verification

The backward stroke of each support ankle gives 104.35255 cm of forward travel per cycle, or **65.22034 cm/s** at rate 1 and scale 1. Multiply by Rate and forward scale. Constant speed matches the average stride. For closer foot locking, interpolate the 25 cumulative `distance_cm` samples using the same fractional Shamble frame, add 104.35255 cm per completed cycle and apply the difference along local +X. The last entry includes the wrap interval. The source gait has some lateral sway and overlapping stance near foot changes. Reach and Fall are stationary.

Run from the project root with Blender 5.3. The default build writes the files and renders the contact sheet. Append `-- test` to verify existing files without exporting, or `-- sheet` to verify and render again.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --factory-startup -noaudio --python-exit-code 1 -P Art\Blender\crowd.py -- test
```

The test imports each FBX, checks every corner's UVs, decodes both EXRs, and compares the reconstructed vertices against the evaluated skin at every sampled frame. The positional limit is 0.5 cm. This test covers the interchange files. In-engine smoke checks should include a rotated and scaled instance, both loop seams, a long-held fall and a mesh swap at fixed phase.

