# Wrong Caliber | Depot hardware 4A

All positions are **Unreal cm**. +X is forward, +Z is up. Blender models use metres and the FBX pipeline negates Y. Each stem has its own `Art/Export/<stem>/SM_<stem>.fbx` and four `T_<stem>_*.png` maps (BaseColor, Normal, Roughness and Metallic). Bake size is 2048 except for BeltGate_Lens, Auto_Yoke and the two kits, which are 1024.

## Material handling

| Stem | Pivot and placement | Motion | Triangles |
|---|---|---|---:|
| AmmoHopper | Ground centre | Fixed | 29,384 |
| BeltTile | Ground centre | Fixed | 3,688 |
| BeltTile_Surface | Tile origin | Scroll U | 2 |
| BeltTurn | Ground centre | Fixed | 5,892 |
| BeltTurn_Surface | Turn origin | Scroll U | 56 |
| BeltGate | Ground centre | Fixed, reuse BeltTile_Surface | 6,300 |
| BeltGate_Arm | Hinge at (−30, −38, 48) | Z yaw, +X at rest, tip X 55 | 256 |
| BeltGate_Lens | Gate origin | Fixed, tint the white lens | 160 |
| BeltSplit | Ground centre | Fixed deck | 4,520 |
| BeltSplit_Plate | (0, 0, 45) | Z yaw | 628 |
| Digger_Spout | Ground centre, (250, 0, 0) on digger | Fixed | 2,472 |
| ScrapBin | Ground centre | Fixed | 7,412 |
| BayFeed | Ground at rear edge centre | Fixed rollers | 8,956 |

AmmoHopper is 190 × 190 × 150. Its 130 cm square mouth opens at Z 135 above a solid floor at Z 95. The four +X couplings end at X 95, Y ±15.2 and ±45.6, Z 60. Place text just outside the blank 60 wide × 30 tall plate at X −81.25, Y 0, Z 100, facing −X. The bin ships empty.

The spout has a 60 × 60 footprint. The back half catches the old Hopper discharge, both feet stay behind X 0, and the lip at X 30, Z 60 extends over the first belt. BayFeed spans X 0–60, Y ±45, Z 0–48 and its roller crowns meet the belt at Z 44. ScrapBin is an open 190 × 190 × 110 skip.

Straight tile ports are (−50, 0, 44) and (50, 0, 44). The turn ends at (0, 50, 44) with a 50 cm centreline radius. Scale both turn meshes by Y −1 for the opposite hand. U follows travel 0–1 across either surface, V spans the 70 cm tread. For matched physical speed in cm/s, subtract elapsed seconds × speed / 100 from straight U and elapsed seconds × speed / (25π) from turn U. Repeat-wrap the material. Both gate hinge seats are present. For a flipped gate, place the arm at (−30, 38, 48) and reverse yaw. The split plate carries its own rubber face. The largest lane assembly is 6,718 triangles, including the gate's shared tread.

## Parapet automatic

Base and yoke share the parapet mounting origin. Parent the head and both upgrades at the pitch pin **(0, 0, 30)** on the yoke. Muzzles lie on the local X axis, with Y and Z zero. Length and muzzle X are measured at rest.

| Stem | Pivot | Motion | Length | Muzzle X | Triangles | Complete tier 3 |
|---|---|---|---:|---:|---:|---:|
| Auto_Base | Mount | Fixed | 46 | — | 4,172 | — |
| Auto_Yoke | Mount | Z yaw | — | — | 2,936 | — |
| Auto_9mm | Pin | Y pitch, −X recoil | 48 | 32 | 7,220 | 17,396 |
| Auto_556 | Pin | Y pitch, −X recoil | 76 | 48 | 8,836 | 19,012 |
| Auto_12ga | Pin | Y pitch, −X recoil | 62 | 42 | 6,980 | 17,156 |
| Auto_762 | Pin | Y pitch, −X recoil | 95 | 62 | 10,568 | 20,744 |
| Auto_50 | Pin | Y pitch, −X recoil | 135 | 92 | 10,184 | 20,360 |
| Auto_40mm | Pin | Y pitch, −X recoil | 70 | 44 | 9,652 | 19,828 |
| Auto_Kit2 | Pin | Follows pitch, cheek guards | — | — | 1,512 | — |
| Auto_Kit3 | Pin | Follows pitch, add over Kit2 | — | — | 1,556 | — |

## Reproduction and checks

Run each script from the project root with Blender background flags `-b -noaudio --factory-startup --python-exit-code 1 -P`, then its path and arguments.

```
Art/Blender/hopper2.py -- AmmoHopper --final
Art/Blender/belts2.py -- --all --final
Art/Blender/turrets2.py -- --all --final
Art/Blender/hopper2.py -- Digger_Spout ScrapBin BayFeed --final
```

Full, close and baked views are in `Art/Renders`. Belt child meshes appear in their parent assembly views. Turret upgrade views use the 5.56 head. The guns' inspection rounds are static, caliber-specific details within the head mesh. They stay visible at zero inventory. The lens is untinted until the game supplies a color.

All 23 FBXs were reimported into Blender. Checks passed for zero object offsets, unit scale, one material slot, one finite UV set, triangulation, head lengths and muzzle offsets, surface normals and travel UVs. Ray casts confirmed the hopper mouth and floor. All 92 PNGs passed dimension and chunk checksum checks. Assembly counts include the moving parts.

No requested mesh remains unfinished. Unreal was not launched. Runtime tint, scroll speed, mirrored rendering and clearance at maximum pitch and recoil still need in-engine verification. The scripts use the existing factory hardware and wear helpers in hopper.py and the periodic tread in belt.py. Local additions cover curved rail sweeps, feed windows, camera modules and per-part export checks.

