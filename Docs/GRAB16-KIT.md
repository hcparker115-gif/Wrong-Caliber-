# Grab 16 | Small Change and Bulk Rate

[Open over mixed rounds](../Art/Concepts/Salvage/SV_Grab_Open.png) · [Closed](../Art/Concepts/Salvage/SV_Grab_Closed.png) · [Large](../Art/Concepts/Salvage/SV_Grab_Large.png) · [Hopper](../Art/Concepts/Salvage/SV_Grab_Hopper.png) · [Rest](../Art/Concepts/Salvage/SV_Grab_Rest.png)

The red fuel drum in each view is 60 cm across and 90 cm tall. The [packed inspection scene](../Art/Concepts/Salvage/SV_Grab.blend) uses linked instances of the exported parts with 768 px copies of the maps. Select either head and change **Opening** in Object Properties → Custom Properties to pose its two jaws. Lift the parked head clear of the stand first.

## Mounting on the travelling crane

Use UE centimetres at scale 1, +X forward, +Y right, +Z up. All XYZ coordinates below are relative to the specified parent. Keep [the HULL03 crane](HULL03-KIT.md) and replace only `BW2_Crane_Hook` with `SV_Grab_Head`. The grab pivot is the midpoint of the two rope entries **(±23.1, 0, 0)**. Place it at `BW2_Crane_Head` local **(0, 0, 25 − payout)** with zero rotation. Run the two ropes from hoist-local (±23.1, 0, 25) to those entries. At zero payout only the cable ends enter the existing fairleads.

Use **two instances of the same jaw**. Choose either Jaw or JawL for the pair. No negative scale. The positive-side half uses local Y toward the outside of its bowl. Apply the hinge turn first, then the yaw, then the translation. In the table, θ runs from **0° closed to 46° open**. Both halves use the same local angle.

| Side | Head-local pin | Local rotation, UE FRotator (Pitch, Yaw, Roll) |
|---|---|---|
| +Y | (0, 16, −112) | (0, 0, −θ) |
| −Y | (0, −16, −112) | (0, 180, −θ) |

The geometric rotation is +θ about the jaw's X axis. For a jaw-local point (x,y,z), let s be +1 or −1 for the two sides, c = cos θ, t = sin θ. Its head-local position is **(s x, s (16 + y c − z t), −112 + y t + z c)**. This is also the convention for the FBX audit. The closing cylinder is fixed dressing on the head. Animate only the two jaw transforms and the rope payout.

## Mesh inventory

Bounds are measured from each reimported FBX in its own pivot space, rounded to 0.001 cm. The head hangs down, each jaw pivots on its own pin, and both deck pieces have ground-centred pivots.

| Asset | Min XYZ | Max XYZ | Triangles |
|---|---|---|---:|
| [SV_Grab_Head](../Art/Export/SV_Grab_Head/SM_SV_Grab_Head.fbx) | (−35.749, −27.504, −122.350) | (35.749, 27.504, 0) | 3,632 |
| [SV_Grab_Jaw](../Art/Export/SV_Grab_Jaw/SM_SV_Grab_Jaw.fbx) | (−72.548, −19.050, −143) | (72.548, 72.104, 10.280) | 2,872 |
| [SV_Grab_JawL](../Art/Export/SV_Grab_JawL/SM_SV_Grab_JawL.fbx) | (−110.436, −19.050, −173) | (110.436, 92.104, 10.280) | 3,896 |
| [SV_Grab_Hopper](../Art/Export/SV_Grab_Hopper/SM_SV_Grab_Hopper.fbx) | (−110, −110, 0) | (110, 110, 125) | 2,988 |
| [SV_Grab_Rest](../Art/Export/SV_Grab_Rest/SM_SV_Grab_Rest.fbx) | (−78, −59, 0) | (78, 59, 40.500) | 912 |

Five unique meshes total 14,300 triangles. The suspended assembly costs 9,376 triangles with standard jaws or 11,424 with L. Follow the [SV16 import conventions](SALVAGE16-KIT.md). Each export directory holds one `SM_SV_Grab_*.fbx` with one UV channel and one slot, `M_<asset>`. Bind `MI_<asset>` in slot 0. The four `T_<asset>_*.png` maps are 2048². Use sRGB BaseColor and linear Normal, Roughness and Metallic. The usual packer puts roughness in R and metallic in G. UV islands intentionally share atlas tiles.

## Scoop, fill and release

Use **head-local** coordinates here, including for the loose round boxes. The closed knives meet at head Y = 0, jaw Y = −16. The continuous knife is 4 cm above the lowest tooth. Six replaceable teeth per standard half or nine per L half pass 3.05 cm under the opposing bevel in staggered X lanes. Do not use the local AABB edge as the cutting line.

| Measurement, cm | Standard | L |
|---|---:|---:|
| Closed overall half-width X | 72.548 | 110.436 |
| Closed outer belly ±Y | 88.104 | 108.104 |
| Closed knife Z / tooth floor Z | −251 / −255 | −281 / −285 |
| Open outer belly ±Y | 143.718 | 176.617 |
| Open continuous knife (±Y, Z) | (104.874, −220.067) | (126.454, −240.907) |
| Open point that was on the closed floor at Y = 0 (±Y, Z) | (107.751, −222.846) | (129.331, −243.685) |
| **Open lowest cutting tip (±Y, Z)** | **(104.740, −224.178)** | **(126.321, −245.018)** |
| Deepest Z anywhere in the swing | −255.892 at 6.384° | −285.738 at 5.284° |
| Inner fill box min | (−60, −48, −233) | (−96, −57, −261) |
| Inner fill box max | (60, 48, −204) | (96, 57, −227) |
| Inner fill box size | 120 × 96 × 29 | 192 × 114 × 34 |

Keep the **entire** round inside its box. Subtract each oriented round's half-extents from the placement range for its centre. These are conservative empty rectangles inside the closed liners below the tie bars. Detach the contents when opening.

**Allow 1 cm of lift before opening on a flat surface.** The inner tips initially dip because the pins sit 16 cm outboard. For constant-height travel through the stroke, keep the grab pivot at least 256 or 286 cm above the surface, plus any gameplay margin. This means at least 381 or 411 cm above the hopper foot for a centred dump over its rim. The open mouths extend beyond the hopper sides. Release over the centre and keep the jaws above the rim.

## Receiving and parking

The hopper occupies 220 × 220 cm. Its ochre rim reaches Z 125. Twelve 3.8 cm bars on 16 cm centres leave 12.2 cm clear between bars. The cross ties sit below them. The painted ticks on the slopes lead to a 100 × 50 cm throat with an auger under the grate. **The first inner surface at (0, 0) is the centre grate bar at Z 42**, measured by a vertical ray from above the rim. Use that as the empty fill datum.

The stand occupies 156 × 118 cm and reaches Z 40.5. All seats use zero rotation and unit scale relative to the stand. The black pad top is Z 36. Only one tool occupies a stand.

| Parked tool | Pivot relative to SV_Grab_Rest |
|---|---|
| BW2_Crane_Hook | (0, 0, 263.9) |
| SV_Grab_Head with two closed Jaw | (0, 0, 291) |
| SV_Grab_Head with two closed JawL | (0, 0, 321) |

Keep the jaw transforms from the mounting table. Reserve the full parked bucket envelope around the narrower stand, especially the L overhang.

## Verification and rebuild

[FBX readback data](../Art/Concepts/Salvage/SV_Grab_measurements.json) includes slot names, bounds, opening dimensions and fill boxes. The audit verifies identity transforms, rope and pin centres, triangulation, unique nonzero-area triangles, finite nondegenerate UVs in 0–1, the stated limits, and the stand contacts with the original hook and both pairs. It tests both sides against the head at 185 poses per size, in quarter-degree steps. It also bounds each triangle's circular motion between samples using a chord with a curvature allowance. At closure it checks the knife plane, opposing tooth lanes and the clearance below the opposing bevel. The minimum X gap between opposing tooth lanes is 1.430 cm standard and 1.459 cm L.

All moving jaw geometry stays below head Z −101.71 throughout. The fixed head stays inside |X| ≤ 35.750 and |Y| ≤ 27.505, including the area above Z −100. The 100 cm rail gap therefore leaves at least 14.25 cm each side in X when centred. The audit also checks the existing Bridge2 at the centred stow position. Unreal import, game collision, deck placement along the full crane route and physics of loose contents remain game-side tests.

Run sequentially from the repository root. Use system Python for the bake. Launch each Blender job at idle priority with no audio and wait for it to finish. The build reuses the original SV16 assembly, materials and FBX path.

```powershell
python -B Art/Blender/grab16_maps.py
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
foreach ($step in 'kit','audit','review','room') {
    $arg = if ($step -eq 'review') { 'still' } else { 'all' }
    $job = Start-Process -FilePath $blender -WindowStyle Hidden -PassThru -ArgumentList @(
        '-b','--factory-startup','-noaudio','-t','3','--python-exit-code','1',
        '-P',"Art/Blender/grab16_$step.py",'--',$arg
    )
    $job.PriorityClass = 'Idle'
    $job.WaitForExit()
    if ($job.ExitCode -ne 0) { throw "Grab 16 failed at $step" }
}
```
