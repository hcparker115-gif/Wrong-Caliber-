# Gantry | Breakwater lifting drone

[Four builds](../Art/Concepts/Drone/built.png) · [Selected concept and model](../Art/Concepts/Drone/built_vs_concept.png) · [Rotor strip](../Art/Concepts/Drone/fans.png) · [Handset](../Art/Concepts/Drone/controller.png) · [Operator chair](../Art/Concepts/Drone/station.png) · [Open box](../Art/Concepts/Drone/lid.png) · [Blender scene](../Art/Blender/Scenes/Drone.blend) · [Parts, measured bounds and assemblies](../Art/Concepts/Drone/gantry.json)

The camera end is forward. Four rolled ducts hang on a triangulated bridge around a transverse winding drum. A pair of feed couplings and a pair of replaceable end labels distinguish the ammunition box from loose freight. The two lamps and guarded camera sit above the load so the operator can see over it on approach. Ochre marks moving edges and striped guards. Brass identifies bushes, electrical contacts and handles.

## Mounts

Values below are **Unreal centimetres**, +X forward, +Y right, +Z up, relative to the named parent. Rotations are degrees. Zero is the parked pose. Positions are pivot locations. The origin of the frame lies on the ground between the feet. F and A mean forward and aft, L and R mean port and starboard. Use both signs independently for four stations. In the scene, the corresponding SOCKET_ empties carry the rest transforms. The FBXs contain separate pivoted meshes. The [machine-readable inventory](../Art/Concepts/Drone/gantry.json) stores parent-relative Blender transforms with **Y left**. Reflect the position in Y and conjugate each basis matrix with diag(1, −1, 1) to convert it to Unreal.

| Mesh | Parent / socket | Position | Rest rotation or scale | Motion and use |
|---|---|---|---|---|
| DR_Frame | Aircraft / Root | 0, 0, 0 | 0 | Ground reference and common truss |
| DR_Nose | Frame / Bow | 97, 0, 81 | 0 | Fixed camera, optical axis +X through Bow + (35, 0, −1) |
| DR_Lamp ×2 | Nose / LightL, LightR | 32, ±17, −6 | 0 | One warm lens inside each cage |
| DR_NoseGuard | Nose / Guard | 0, 0, 0 | 0 | Optional stand-off cage |
| DR_WinchDrum | Frame / Haul | 0, 0, 99 | 0 | Continuous Y rotation, about 49 cm of line per revolution |
| DR_Duct ×4 | Frame / ArmFL, FR, AL, AR | ±80, ±63, 89 | L yaw 0, R yaw 180 | Local Y tilt ±7°. Move the rotor and collar with the duct |
| DR_Fan or DR_Fan_R | Duct / Rotor | 0, 0, 0 | 0 | Continuous local Z spin. Opposite corners turn alike |
| DR_BigDuct ×4 | Frame / same arms | ±80, ±67, 89 | Same yaw | Wider duct, same tilt, bearing on same transverse axis. Extend centres 4 cm outboard |
| DR_BigFan or DR_BigFan_R | BigDuct / Rotor | 0, 0, 0 | 0 | Matched eight-blade rotor. Exchange both pieces at each corner |
| DR_FanBlur | Duct or BigDuct / Rotor | 0, 0, 0 | Standard XY 1, large XY 1.09 | Fade two-sided translucent arcs over the turning blades. Use the same local Z rate and phase |
| DR_DuctArmour | Duct or BigDuct / Collar | 0, 0, 0 | Standard XY 1, large XY 1.09 | Outboard half-shell. Inherits tilt only |
| DR_Leg ×4 | Frame / KneeFL, FR, AL, AR | ±80, ±76, 60 | Front yaw 0, aft yaw 180. Mirror local Y on FR and AL | Rotate local Y from 0 to −82° UE pitch **before** yaw. Put the Y reflection on the mesh child. Fold toward midships |
| DR_Line | Frame / Tool | 0, 0, 58 | Scale Z by payout cm / 100 | Line extends down. Hide at zero. Carry the hook on a sibling transform to avoid stretch |
| DR_Hook | Frame / Tool | 0, 0, 58 − payout | 0 | Empty line or recovery work. Retract before landing |
| DR_Crate | Frame / Tool | 0, 0, 58 | 0 | Fast delivery. Clear internal envelope about 79 × 72 × 30. Place rounds above local Z −35 |
| DR_CrateLid | Crate / Hinge | −43, 0, −5 | 0 | Y hinge to +105° UE pitch. Unload and disconnect before opening |
| DR_Grab | Frame / Tool | 0, 0, 58 | 0 | Reusable freight clamp. Leave the space between forks clear |
| DR_Slide ×2 | Grab / Slide± | ±(24 + d/2), 0, −10 | Aft yaw 180 | Half-rate telescoping sleeve, d = 0…49 cm |
| DR_Finger ×2 | Grab / Jaw± | ±(36 + d), 0, −10 | Aft yaw 180 | Translate outward along local +X. Clear span at the toes is 22 + 2d, up to 120 cm |
| DR_Survey | Frame / Tool | 0, 0, 58 | 0 | Scout head base |
| DR_SurveyPan | Survey / Azimuth | 0, 0, −7 | 0 | Z through 360° |
| DR_SurveyTilt | SurveyPan / Elevation | 0, 0, −22 | 0 | Y pitch −90° down to +25° up |
| DR_FuelCell | Frame / Tool | 0, 0, 58 | 0 | Twin saddle tanks trade cargo capacity for endurance |
| DR_Pad | Deck / charging cradle | Pad centre, top surface | 0 | Park the frame at local (0, 0, 8) on the contact strips |
| DR_Chair | Operator station / Deck | 0, 0, 0 | 0 | Seat faces +X. Suggested eye (0, 0, 123) |
| DR_Display ×2 | Chair / MonitorL, MonitorR | 58.7, ±17, 114.35 | UE pitch −12° | Independent monitor faces, point −X towards operator |
| DR_Controller | Chair / Remote or hand rig | 42, 0, 84.57 on chair | 0 | Detaches for field use. Grip centres near (−4, ±16, −1), index triggers at (8, ±15, 1) |

## Operation

Pick one slung job at a time. Leave the line retracted with a rigid load. The grab opens along the aircraft length. Spread it before dropping around a package, then close until the rubber pads bear against the sides and the toes support its underside. The 120 cm measurement is a clear opening. Handling an arbitrary object still depends on its actual collision shape and weight. The nominal 250 kg craft and 150 kg payload are design targets. No flight dynamics, thrust or battery duration have been simulated.

Use the deck centre on a clear pad. At tier T = 0, 1 or 2, the small pad centre is (−1420 − 600T, 0, 428) in ship space. The expanded pad centre is (−1520 − 600T, 0, 428.9) using its highest trim. Share the lane with the courier by scheduling one arrival at a time. The cradle is a placeable accessory. Keep the courier route clear when it is active. Rise at least 15 cm vertically before folding the feet. Climb to 150 cm above the pad before crossing any rail. Reverse the sequence to land.

## Materials and export

Use the [Match Guns](MATCH-GUNS.md) importer convention. Each folder contains one SM_ FBX and five T_ PNGs. BaseColor is sRGB. Normal uses +Y in the file. Roughness, Metallic and Paint are linear. RGB paint coverage selects main enamel, trim and secondary metal. Fixed brass, rubber, warning stripes, optics and wear remain independent of player colour. All meshes use UV0. DR_Crate and DR_Controller have two slots each. Every other mesh has one. Slot 1 on DR_Controller is M_DR_Controller_Screen with a full-face UV for the feed. Replace DR_Display's single material for the deck displays. Blender uses a packed demonstration scope. No live feed, input logic, effects or gameplay changes are included.

### Crate label

DR_Crate slot 0 is the painted body. Slot 1, **M_DR_Crate_Label**, defaults to blank, warm grey metal. The two outward faces share that slot, four triangles in total. Bind a single dynamic material instance per crate and draw the current caliber only when a load is assigned. Clear the label when empty. The body atlas contains no caliber text. The fixed serial tags on the sides identify the equipment.

The faces are 15 × 7 cm, centred at (±43.42, 0, −25) in crate-local Unreal centimetres. Both fill UV0 from 0 to 1 and read left to right from outside. In Unreal, U = 0.5 + sign(X) × Y / 15 and V = 0.5 − (Z + 25) / 7. The left upper corner is (0, 0) on either end. In Blender, V increases upwards. Use a clamped 15:7 canvas such as 480 × 224, with about 5% padding. Overlay glyphs on a blank plate colour, with no body atlas or paint mask on this slot.

The standard and high-lift shrouds are DR_Duct and DR_BigDuct. Both use a single 360° wall unwrap, with independent scratches, bolt deposits and shallow dents in the normal map. The rolled lip and controller grip rails use the trim channel. The original warning hashes stay fixed. DR_BigFan and DR_BigFan_R are the separate high-lift rotors.

As with the truck, these are authored LOD0 meshes. Generate distance LODs on import and keep joint origins intact. Keep the moving blades present at every speed. Use the broken arcs as an overlay only.

## Rotation

All directions below are **viewed from above the aircraft** with the nose up the page. The individual rotor's origin is exactly on the spindle. Compose duct yaw and tilt first, then spin the child about its own local +Z. The blade pitch is built into the mesh. Both sides use positive unit scale. A continuous angle avoids jitter across 360°. A mirrored rotor still needs the opposite angular velocity.

| Corner | Rotor socket | Standard | High lift | Viewed from above | Unreal local yaw rate |
|---|---|---|---|---|---|
| Forward left | RotorFL | DR_Fan | DR_BigFan | Counterclockwise | Negative |
| Forward right | RotorFR | DR_Fan_R | DR_BigFan_R | Clockwise | Positive |
| Aft left | RotorAL | DR_Fan_R | DR_BigFan_R | Clockwise | Positive |
| Aft right | RotorAR | DR_Fan | DR_BigFan | Counterclockwise | Negative |

One blade has a double ochre band on both faces. A raised cap carries the same mark above the rim for a low side view. Four broken lanes of arcs sit just below the blades at local Z −2.65 cm. Give DR_FanBlur a two-sided translucent material with depth writes disabled. Start transparent and fade to roughly 0.31 opacity by full visual speed. Keep the real blades turning underneath. Use material or rendered preview to inspect the blend. Solid mode ignores the shader.

Play frames 1–97 in Drone.blend. Frame 1 is stationary, frame 25 half speed, frame 49 full speed. The demonstration ramps to 7.37 revolutions per second over two seconds at 24 fps, then holds speed. That rate was chosen to keep the blades readable at the preview frame rate. The Flying Grab, Survey and Recovery assemblies carry the blur overlays. The individual FBXs are rigid meshes. The game must drive their socket angles and material opacity.


## Measurements and checks

The standard crate assembly is **260.11 × 221.23 × 109 cm** at rest. The large ducts, armour and camera guard increase the envelope to **271.05 × 242.89 × 109 cm**. Those are the main size exceptions. The stowed hook, scanner, twin tanks and grab stay within that footprint. The deployed line and goods outside the jaws are excluded.

| Job | Standard triangles | With larger rotors and all guards | Minimum clearance above flat ground in cm |
|---|---:|---:|---:|
| Empty hook, stowed | 19,392 | 25,040 | 34.31 |
| Ammunition, lid closed | 23,100 | 28,748 | 17.50 |
| Grab, full stroke | 21,360 | 27,008 | 9.00 |
| Survey, swept | 21,280 | 26,928 | 15.18 |
| Long range | 21,484 | 27,132 | 18.90 |

Add 864 triangles for four motion overlays. The fully upgraded crate build in flight is **29,612 triangles**, below 40,000. The independent controller has **7,052**, below 15,000. The optional line adds 28. The 29 export folders use 106,972,530 bytes in total, including 145 texture files. Broad surfaces, the operator station and the handset use 2K maps. Smaller fittings use 1K.

Checks used the actual FBXs reimported into Blender 5.3.1. Each passed the slot count, UV0, nonzero UV triangle area, local origin, bounds and triangle count checks. The finish revision compared all 29 reimported triangle sets with the original exports at 0.00001 cm precision. All matched. Both label faces were checked against the documented UV orientation and slot. The texture audit checks the dimensions, file count, non-overlapping paint channels, coverage sum, neutral optical masks and linear mask metadata.

- Each of the four rotor meshes was tested against its matching duct at every whole degree through 360° at both −7° and +7° tilt. All 2,880 poses passed. The measured hub centre offset is below 0.00001 cm. The swept tip circle clears the polygonal bore by at least 1.79 cm on the standard set and 1.84 cm on the high-lift set.
- The folding sweep used 1° increments. At the narrowest point the inner leg edge remains 59.86 cm from centre. The widest load reaches 53.60 cm, leaving 6.26 cm between the two envelopes. The grab was sampled at 1 cm increments from 0 to 49 cm per side. The scanner was sampled through a full pan in 15° increments and its pitch in 5° increments, with a separate 1° pitch check against its fork. The first part of the leg sweep dips 6.43 cm below the standing plane, hence the initial vertical lift.
- The starter and expanded pad bounds were checked against all three rail FBXs. The nearest rail bounding plane is at least 67.9 cm ahead of the largest aircraft during straight ascent. The highest rail rises 137 cm above the starter surface. The deck cradle measures 239 × 222 × 9.5 cm. These checks assume the pad is clear of other vehicles, loose freight and player-built objects.
- Tests cover rigid motion. Interfaces such as a pin inside its bearing, the clamp's nested pistons, bolted surfaces and the closed lid seal are treated as mating geometry. The open-lid example is detached. Payout, arbitrary swinging cargo, deformation, fastener strength and live engine collision were outside these tests.

## Inspection and rebuild

Open the [scene](../Art/Blender/Scenes/Drone.blend) to inspect the aircraft, cradle, handset, open crate, recovery line and deck seat. The hull is slightly cleaner and the nose more angular than the painted reference. The real package is a little taller under the bridge and the camera cage is deliberately clear of the lens. The charging cradle and scanner are visible in separate assemblies.

From the project root with Blender 5.3 and the truck pipeline dependencies installed, run these commands sequentially.

~~~powershell
python -B Art/Blender/gantry_run.py build all check strict
python -B Art/Blender/gantry_verify.py
python -B Art/Blender/gantry_run.py final check strict
python -B Art/Blender/gantry_verify.py final
~~~

The first two commands use the system temporary folder wc-gantry-enamel-v2. The last two read the published kit. The publisher refuses to replace any existing export folder. To regenerate the studio proofs from published assets, run the following. This replaces the Drone scene and proof files.

~~~powershell
python -B Art/Blender/gantry_run.py final show save pictures speed0 speed1 speed2 lid station
python -B Art/Blender/gantry_boards.py
~~~

