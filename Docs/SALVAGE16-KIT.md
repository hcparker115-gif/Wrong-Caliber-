# Salvage 16 | The return window and one saddle

42 production meshes. Batch A has eight, batch B has 28, and the three 7.62 Mark II pairs add six. Crowd E and F are separate additions to the existing horde. This is a Blender handoff. The game-side importer, collision, shot interlocks, speed and material switching belong to integration.

[Walk the packed production room](../Art/Concepts/Salvage/SV_Production.blend) · [Bench](../Art/Concepts/Salvage/SV_shop.png) · [Belt](../Art/Concepts/Salvage/SV_belt.png) · [10 m, monochrome](../Art/Concepts/Salvage/SV_belt_10m.png) · [Walkers](../Art/Concepts/Salvage/SV_walkers.png) · [40 m](../Art/Concepts/Salvage/SV_walkers_40m.png)

## Assembly and import

Everything below uses **UE centimetres, +X forward, +Y right, +Z up**. The generator models at Blender −Y on the feed side, divides by 100 once and uses the kit FBX export. No additional mirror or conversion in game. All relative transforms have zero rotation at rest. Point +Z up except on vertical connections, which clock to +X. Each socket is a transform to create in code, without a baked socket or collision object. Parent accessories by position with no extra rotation for the listed outward normals.

Each `Art/Export/SV_<key>/` contains `SM_SV_<key>.fbx` and four 2048² `T_SV_<key>_*.png` maps. BaseColor is sRGB, Normal, Roughness and Metallic are linear. The standard packer puts roughness in R and metallic in G. **For every row, slot 0 is the only material slot, MI_<asset name>**. One shared mesh per row at unit scale except the keyed miniature end repeats. Use ISMs grouped by mesh and material, updating the moving transforms and reusing the same groups on all guns. Keep each build's serial and motion state outside the asset. Never bake a finished combination into another FBX.

Set `SV_Mount_*` on BW_Station at (0,0,155), yaw around +Z. Its sole is 46 × 46 with fasteners at (±16,±16,0). Its pitch centre **P** is mount-local (0,0,30). Set `SV_Frame` at P and pitch the entire child assembly about Y, positive pitch raising +X. Frame pin centres are P+(0,±8,0), Ø6.7. No external recoil. The seat is 185 above the station foot. Upper seat Z 331 already includes its 1 cm plate.

| Interface | Pivot and normal relative to P | Child placement |
|---|---|---|
| Frame | (0,0,0), Y pin | Saddle under the action, shoe centre (0,0,−6) |
| Action | (0,0,−6), +Z | 20 × 12 shoe. Add 6 to each P-space Z below for action-local offsets |
| Trip | (−22,0,0), −X | 10 × 7 rear pad |
| Sight | (6,0,6), +Z | 10 × 6 rail |
| Feed | (−17,7,0), +Y | 10 × 7 right pad |
| Cool | (−17,−7,0), −Y | 10 × 7 left pad |
| Barrel | (16,0,0), +X | Ø12, exact cell key required |
| End | (16+L,Y,Z), +X | Barrel-local (L,Y,Z). Fire from the end exit, including the active port offset and roll |

| Cell and render | L short / rest / extended | Barrel-local port Y,Z in cm | Mount / trip / sight / feed / cooling / end in still |
|---|---|---|---|
| [A1 Survey](../Art/Concepts/Salvage/SV_build_A1.png) | 40 / 48 / 56 | 0,0 | Steady / Lever / Scope / Stick / Fins / Plain |
| [A2 Witness](../Art/Concepts/Salvage/SV_build_A2.png) | 40 / 48 / 56 | 0,0 | Snap / Cam / Scanner / Stick / Fins / Plain |
| [B1 Cistern](../Art/Concepts/Salvage/SV_build_B1.png) | 32 / 40 / 48 | 0,0 | Steady / Lever / Scope / Box / Loop / Brake |
| [B2 Water Works](../Art/Concepts/Salvage/SV_build_B2.png) | 32 / 40 / 48 | 0,0 | Brake / Governor / Scanner / Drum / Loop / Inductor |
| [C1 Handbill](../Art/Concepts/Salvage/SV_build_C1.png) | 36 fixed | (0,3), (0,−3) | Snap / Cam / Twin / Box / Sink / Brake |
| [C2 Print Run](../Art/Concepts/Salvage/SV_build_C2.png) | 38 fixed | (4.4 sin θ, 4.4 cos θ), θ = 0°,72°,144°,216°,288° | Brake / Governor / Twin / Drum / Sink / Plain |

A/B use the Ø4 end once. C1 and C2 have integral carriers. Repeat the selected insert at uniform scale 0.5 on their Ø2 ports, respectively two or five times. The barrel itself is always unit scale. The exit is end-local (+4,0,0) for Plain, (+8,0,0) for Brake or (+10,0,0) for Inductor before scaling. Parent C2 inserts to the spinning barrel. Advance C1's active index without moving the housing.

**Moving details.** The production room has six root empties, a pivot hierarchy per build, linked loose samples on tables and a shop row. The internal rig uses the `SV_Slide` vertex group and Stroke or Sleeve shape key. Stroke runs 0..1. Sleeve runs −1, 0, +1 and drives the end position. The imported FBX is a static rest mesh, with the moving vertices encoded as red = 1 in its SV_Slide vertex colours. For the internal travel in the table the game must retain that colour on import and apply local displacement, or reconstruct these groups. The ordinary static importer and M_WC alone show the standard rest pose. The pin, yaw, rotor and die all move by whole-component transforms. The room packs smaller inspection copies of the maps. The source exports keep the full resolution.

## Inventory

Dimensions are read back from the FBX at rest. Min is relative to the stated pivot. Add the size to get local max. The render room's sample tables are display furniture only. A dash in motion means fixed relative to the parent, with zero travel.

| Asset | Size X × Y × Z | Min X,Y,Z | Tris | Pivot / socket | Motion and instances |
|---|---|---|---:|---|---|
| SV_Angle | 38 x 22 x 14 | -19,-11,0 | 272 | Underside, +X along fold | One per steel token |
| SV_Spool | 32 x 24 x 22 | -16,-12,0 | 2000 | Flats, axis X | One per drive token |
| SV_SortGate | 67.42 x 10.081 x 25.5 | -5.3,-5.041,0 | 340 | Bottom of vertical hinge | Yaw Z from 0 to 38 deg toward return, one per diverter |
| SV_ReturnBin | 116.1 x 116.1 x 43 | -58.05,-58.05,0 | 1564 | Deck centre, Z up | One per junction |
| SV_ToolRoll | 57.4 x 38 x 12.8 | -30.4,-19,0 | 912 | Underside, roll axis Y | One per issued kit |
| SV_HandJig | 128 x 138.34 x 119.5 | -64,-55.84,0 | 2132 | Deck centre, +X flow | One per station, handwheel fixed |
| SV_DieHead | 28.474 x 62 x 37 | -14.237,-31,-17 | 528 | Head top centre, Z guide | One active head per jig, travel -Z 28.5 |
| SV_PacketFlag | 22 x 23.67 x 22.26 | -11,-11.835,0 | 192 | Bottom centre, +X flow | One per treated packet, switch slot 0 |
| SV_Frame | 22 x 18 x 12.7 | -11,-9,-9 | 400 | P, axis Y | Pitch -20 to +20 deg, one per gun |
| SV_Mount_Steady | 46 x 46 x 34.35 | -23,-23,0 | 1340 | Sole centre, +Z | Yaw Z about station, one per gun |
| SV_Mount_Brake | 46 x 46 x 34.35 | -23,-23,0 | 1412 | Sole centre, +Z | Yaw Z about station, one per gun |
| SV_Mount_Snap | 46 x 46 x 34.35 | -23,-23,0 | 1512 | Sole centre, +Z | Yaw Z about station, one per gun |
| SV_Trip_Lever | 10.38 x 10 x 8.512 | -10.38,-5,-5.012 | 244 | Rear pad, -X | Fixed, one per gun |
| SV_Trip_Cam | 10.45 x 11.089 x 8.9 | -10.45,-5.544,-4.45 | 376 | Rear pad, -X | Fixed, one per gun |
| SV_Trip_Governor | 10.941 x 10.7 x 10.7 | -10.941,-5.35,-5.35 | 316 | Rear pad, -X | Fixed, one per gun |
| SV_Sight_Scope | 22.795 x 7 x 10.725 | -11,-3.5,0 | 576 | Rail base, +Z | Fixed, one per gun |
| SV_Sight_Twin | 13.145 x 9.98 x 7.64 | -5.5,-4.99,0 | 472 | Rail base, +Z | Fixed, one per gun |
| SV_Sight_Scanner | 11.74 x 9.72 x 10.65 | -5.3,-4.86,0 | 304 | Rail base, +Z | Fixed, one per gun |
| SV_Feed_Stick | 10.6 x 9.125 x 18.85 | -5.3,0,-8.45 | 276 | Right pad, +Y | Captive shutter +Z 1.7, one per gun |
| SV_Feed_Drum | 17.9 x 13.185 x 17.9 | -8.95,0,-7.95 | 656 | Right pad, +Y | Captive shutter +Z 1.7, one per gun |
| SV_Feed_Box | 16.2 x 13.795 x 17.18 | -8.1,0,-7.4 | 520 | Right pad, +Y | Captive shutter +Z 1.7, one per gun |
| SV_Cool_Fins | 14 x 10.8 x 12 | -7,-10.8,-6 | 240 | Left pad, -Y | Fixed, one per gun |
| SV_Cool_Loop | 13.616 x 13.39 x 17.45 | -6.808,-13.39,-8 | 596 | Left pad, -Y | Fixed, one per gun |
| SV_Cool_Sink | 15 x 11.5 x 16.84 | -7.5,-11.5,-7.7 | 648 | Left pad, -Y | Fixed, one per gun |
| SV_End_Plain | 4 x 4.47 x 4.7 | 0,-2.235,-2.35 | 200 | Rear seat, +X | One single or 2/5 repeats, moves with tube |
| SV_End_Brake | 8 x 6.4 x 5.3 | 0,-3.2,-2.65 | 356 | Rear seat, +X | One single or 2/5 repeats, moves with tube |
| SV_End_Inductor | 10 x 7.82 x 7.7 | 0,-3.91,-3.85 | 432 | Rear seat, +X | One single or 2/5 repeats, moves with tube |
| SV_762_A1_Action | 38 x 14 x 19.584 | -22,-7,0 | 748 | Shoe centre, +Z | Slide -X 2.5 with pull lever, one matched pair |
| SV_762_A1_Barrel | 48 x 12 x 12 | 0,-6,-6 | 464 | Rear face, +X | Sleeve X +/-8, one per action |
| SV_762_A2_Action | 38 x 14 x 18.575 | -22,-7,0 | 768 | Shoe centre, +Z | Slide -X 2.5, one matched pair |
| SV_762_A2_Barrel | 48 x 12 x 13.08 | 0,-6,-7.08 | 752 | Rear face, +X | Sleeve X +/-8, one per action |
| SV_762_B1_Action | 38 x 14 x 20.668 | -22,-7,0 | 772 | Shoe centre, +Z | Slide -X 2.5, one matched pair |
| SV_762_B1_Barrel | 40 x 12.5 x 13.751 | 0,-6.25,-6.25 | 764 | Rear face, +X | Sleeve X +/-8, one per action |
| SV_762_B2_Action | 38 x 14 x 20.225 | -22,-7,0 | 1100 | Shoe centre, +Z | Slide -X 2.5, one matched pair |
| SV_762_B2_Barrel | 40 x 12.5 x 14.099 | 0,-6.25,-6.25 | 812 | Rear face, +X | Sleeve X +/-8, one per action |
| SV_762_C1_Action | 38 x 14 x 18.899 | -22,-7,0 | 1016 | Shoe centre, +Z | Slide -X 2.5, one matched pair |
| SV_762_C1_Barrel | 36 x 12 x 12 | 0,-6,-6 | 488 | Rear face, +X | Fixed, index two ports, one per action |
| SV_762_C2_Action | 38 x 14 x 19.45 | -22,-7,0 | 976 | Shoe centre, +Z | Slide -X 2.5, one matched pair |
| SV_762_C2_Barrel | 38 x 13.8 x 13.8 | 0,-6.9,-6.9 | 1088 | Rear face, +X | Roll X 360 deg continuous, one per action |
| SV_BenchVise | 40 x 66 x 33 | -20,-24.5,0 | 568 | Circular foot centre | Jaw gap centred (0,0,30), fixed, one per bench |
| SV_ReturnRack | 55 x 142 x 146 | -27,-71,0 | 768 | Deck centre | Three shelves, one rack per service bay |
| SV_TestStand | 96 x 74 x 95.145 | -48,-37,0 | 468 | Deck centre | Mount at (0,0,95) +Z, one per display |

## Shop and treatment sockets

Stand the hand jig on deck at ground Z 0. Its back entry is (−64,0,44) toward −X, front exit (64,0,44) toward +X. Both accept BW_Belt100 sections with matching skins, centres at (±114,0,0), travel +X. The carrier slides over the central anvil at Z 44. Keep the wheel on the +Y side accessible. Drop a DieHead at (0,0,89.5) with zero rotation. The lowest tooth rests at Z 72.5 and meets Z 44 at full stroke. Stop flow, clear the carrier, press, retract, then issue the finished packet. The handwheel and linkage are fixed dressings on the jig. The die is an independent mesh.

The return bin has four equivalent inlets at (±59,0,44) and (0,±59,44), with outward ±X or ±Y normals. Face incoming belts toward the centre. A full section centre is 109 cm from the bin centre. The rim tops at 43 cm, floor at 12. Drop items after they clear the rim. SortGate mounts on a diverter hinge at belt Z 44, with +X along its blade at rest. The muzzle-forward TestStand takes a full mount centred at Z 95. Rack shelf surfaces are at Z 8.5, 48.5 and 88.5. Park returns along X in the spaces between dividers, at Y −28, 0 and +28. The other loose goods have no child sockets.

Instance SV_PacketFlag once per treated handful, bottom centre at Z 44.1, +X along the route. The U-shaped carrier has the same 22 cm face on top and both sides. Omit it for plain. **Select these existing materials on the flag**. The three atlases share UV addresses for structural metal and reserve tile 0 for the stamp. No extra mesh, material master or import pass is required.

| Treatment | Slot 0 override | Monochrome cue |
|---|---|---|
| Queue | MI_SV_PacketFlag | Three separate bright cuts on a dark field |
| Punch | MI_SV_DieHead | Solid bright wedge on a dark field |
| Signal | MI_SV_HandJig | Heavy dark hollow ring on ivory |

Relief comes from the normal maps. The field and glyph also differ in base value. The 10 m proof is a full-width 1920 px perspective strip with 75° horizontal field of view and a true 10 m camera distance to the middle packet. Check it at native scale. Game weather, motion blur, screen resolution and temporal upsampling can change visibility.

## Fit certificate

**10,206 of 10,206 legal builds passed. No part choices excluded.** Six matched pairs × 729 auxiliary sets give 4,374 builds before length selection. The four single-tube families have three lengths each, plus two fixed banks. That gives 14 × 729 × 41 = **418,446 build/pitch poses**. Standard pitch remains −20° to +20°. 30,368 unique triangles across the 42 meshes. A built gun runs from 4,216 to 8,392 triangles including repeated ends. Sixty maximum builds are 503,520 triangles before culling and existing stations.

The audit starts from exported FBXs in an empty scene. It verifies material and UV counts, finite coordinates, identity transforms, positive triangle areas, duplicates, socket envelopes, swept bolt and shutter vertices, end positions, pitch and axial bounds. It checks actual non-mating triangles with BVH overlap, then proves the 0.5 cm separation with swept triangle boxes and separating axes. Common rigid rotation preserves separation within the pitch group, so the 1,195 distinct pairs are reused across builds. The 225 yoke pairs are transformed at each integer pitch, with the extra distance a vertex can move in half a degree reserved between samples. Only the journal can enter the bearing. A full enclosing prism clears the rotating bank and its end repeats at all rolls. The audit separately tests the parked Works forearm and shoulder, 625 bench samples, both hand-jig transitions, four bin approaches and passage of both salvage shapes and the packet with the die up.

**Placement exclusions apply to the old post.** The BW3 test uses section origins X −1350, −450, 450, 1350 on each side, local Y 1500 outboard from the ship centreline, Z 420. Turn the port sections 180°. Keep BW_Station facing out, +90° relative to its section. Yaw only the new mount.

- **Lower walk** at local X ±220, Y 20, Z 0, hence ship |Y| **1520**. All 16 test feet clear. The reference |Y| 1535 intersects the existing BW3 rail at 16 of 16 seats, and 1525 intersects at eight. At 1515 all feet fit but there is less firing clearance. Reserve the marked 90 cm walk, and keep lower guns away from gallery legs and ladder openings.
- **Upper seats** at local X −337.5, −200, 200, 337.5, Y 25, Z 331. All 32 seats passed. Keep ±28° yaw about outward. The nearest centres are 137.5 apart. Each moving assembly reaches at most 46.68 cm sideways, including simultaneous opposing sweeps. The wider fixed posts have about 10.77 cm between them. The audit includes the rail, ends, support posts, lift, deployed and nested ladders, rear trough and a 48 cm strip behind the stations. The strip checks weapon clearance only. The fixed ladder returns still interrupt through travel for a large player.
- **Lower yaw** has mechanical clearance through ±44°. A depressed muzzle ray can still hit the shield. Across 700,608 sampled rays at the four offsets, the first obstruction at 1520 was at 39° for the lowest C2 port and 41° for the low C1 port. For uninterrupted shooting at every pitch and roll, use **±31° indexed or ±41° single**. The conservative rail-plane calculation leaves 1.00 or 1.13 cm respectively. Outside these sectors check the actual active exit and withhold a blocked shot. Always check live players and other dynamic obstructions in game.

## Two additional crowd variants

Use the original crowd import with the four entries in [crowd_sv16.json](../Art/Export/Crowd/crowd_sv16.json) **appended in memory** to the original mesh list. The stock importer reads only crowd.json. The additive file preserves all A–D files. Each new variant supplies a Zombie rig blend, a four-map 2048² set in `Art/Export/Zombie/Zombie_<letter>_LOD0`, two static meshes and four signed RGB16F EXRs in `Art/Export/Crowd`. One slot, MI_Crowd_<letter>_LOD<n> on M_Crowd. Use the standard crowd ISM path, UV0 colour and full-precision UV1 VAT coordinates. Feet-centre pivot at ground, +X forward, no sockets. Use manifest bounds across the complete motion for culling.

| Asset | Triangles | VAT width × height | Swept min → max, UE cm |
|---|---:|---|---|
| SM_Crowd_E_LOD1 | 8,321 | 4896 × 82 | (−34.08,−85.58,0) → (179.26,78.06,180.98) |
| SM_Crowd_E_LOD2 | 1,820 | 1271 × 82 | (−33.87,−85.12,−0.14) → (179.26,77.95,180.98) |
| SM_Crowd_F_LOD1 | 7,085 | 4183 × 82 | (−34.08,−85.95,0) → (173.93,77.96,174.86) |
| SM_Crowd_F_LOD2 | 1,305 | 979 × 82 | (−33.63,−85.48,−0.15) → (174.08,77.94,174.71) |

E uses the C rig with a pressed helmet, smoked visor, chest shell, shoulders, cuffs and reflective tape. Both hands stay clear. F reshapes the B rig in bind space, with a broad abdomen and a normal-height head. In the shamble proof E is about 76 cm wide and 178 cm high, F about 86 cm wide and 178 cm high. The 40 m render uses both LODs. The fall fit was recalculated for each body. As with A–D, drive in-place Shamble by actual distance travelled. Give F its slower movement and corresponding playback rate in gameplay. Native speed is 65.22034 cm/s for all six walkers.

Shamble loops at rows 0–23, ReachOverWall loops at 24–53, Fall holds at the end of 54–81. Each clip uses 15 fps, one row per frame. The disk verifier reconstructed 928,978 vertex frames from the imported FBXs and EXRs with maximum position error under 0.088 cm and normal-vector error under 0.00042. LOD2 floor variation is under 0.16 cm.

## Rebuild

From the project root, use system Python and Blender 5.3.1. Run one process at a time, background and low priority, with no audio. Existing kit libraries and local Windows fonts suffice. The audit also writes [measured local bounds](../Art/Concepts/Salvage/SV_measurements.json). The packed room, image proofs and exported art are local ignored binaries.

```
python -B Art/Blender/sv16_maps.py all
blender -b --factory-startup -noaudio -t 3 --python-exit-code 1 -P Art/Blender/sv16_kit.py -- all
blender -b --factory-startup -noaudio -t 3 --python-exit-code 1 -P Art/Blender/sv16_audit.py -- --png
blender -b --factory-startup -noaudio -t 3 --python-exit-code 1 -P Art/Blender/sv16_review.py -- still save
python -B Art/Blender/sv16_crowd_maps.py
blender -b --factory-startup -noaudio -t 3 --python-exit-code 1 -P Art/Blender/sv16_crowd.py -- build
blender -b --factory-startup -noaudio -t 3 --python-exit-code 1 -P Art/Blender/sv16_crowd.py -- test
```
