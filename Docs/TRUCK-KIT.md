# Breakwater truck | Bare Bones to Deckhand to Strongbox

[Concept](../Art/Concepts/Truck/combo.png) · [Three built trucks](../Art/Concepts/Truck/builds.png) · [Bare Bones](../Art/Concepts/Truck/bare.png) · [Deckhand](../Art/Concepts/Truck/deckhand.png) · [Strongbox](../Art/Concepts/Truck/strongbox.png) · [Driver](../Art/Concepts/Truck/driver.png) · [Controls](../Art/Concepts/Truck/controls.png) · [Rear service view](../Art/Concepts/Truck/service.png) · [Crawlers](../Art/Concepts/Truck/crawler.png) · [Exposed drive](../Art/Concepts/Truck/open_bay.png) · [Mixed build](../Art/Concepts/Truck/mixed.png) · [Lineup](../Art/Concepts/Truck/lineup.png) · [Scene](../Art/Blender/Scenes/Truck.blend)

Start with the tube frame, cage, exposed motor, balloon tyres, open tray and narrow shovel. Fit the box rails or tandem under the same cab. The Deckhand adds a brow, glazed wheelhouse, side cassette and tipping hopper. The Strongbox uses clipped cheek plates, a shorter skip, block tyres and a divided cutting edge. The windshield remains one piece in front of the driver. Brass marks a grip or pin, ochre marks an edge and green covers replaceable steel.

## Assembly

All positions are **Unreal centimetres relative to the frame origin on the ground**. X forward, Y right, Z up. Rotations are pitch, yaw, roll in degrees. Use unit scale throughout. The Blender scripts work in centimetres with Y reversed, then export metres through the Match FBX writer. The named sockets are empties in the inspection scene and coordinates in [inventory.json](../Art/Concepts/Truck/inventory.json). The FBXs are individual static meshes with their origins on those sockets. Create attachment points using the table when assembling in game.

- Choose one frame, cab, motor and bed. Add the matching glass to either closed cab at the same transform. Each half-door works on every cab. Their windows are fixed to the cab above the moving lower doors. The open cage has no glass.
- Set an **Axles** row at every listed X. Left is Y −87, yaw 0. Right is Y +87, yaw 180. Z is 36. Tube uses X 111 and −124, Rail uses 111 and −144, Tandem uses 111, −99 and −195. Populate every hub. The middle axle on the six-wheeler may unload over a crest. Reverse spin on the opposite side. The crawler is a rigid individual bogie, with no scrolling belt supplied.
- The two Lift and Blade names form matching pairs. Both positions in the table are absolute in frame space. If parenting a blade to a lift, use the local offset (29, 0, 4). Rotate the blade about Y, with positive UE pitch lifting the cutting edge. Bed rotation also uses positive pitch. Keep beds level and raise the blade to +62° before boarding.
- The gun uses the existing `Auto_Base` and `Auto_Yoke` at (94, 0, 203) and `Auto_762` at (94, 0, 233), all rotation zero. Relative to GunRing these are Z +3 and +33. Turn the ring and attached group together. Pitch only the gun at the trunnion. Stow it level facing forward. Rack loads must stay below the barrel sweep. The empty rack was tested.
- Seat the driver's camera near (72.3, −31, 163.5). The main dial is visible through the steering wheel. For a lower eye height check the sight line again. Spin the wheel around local X after applying its column pitch. Keep the engine service lane clear on the right. The motor comes out sideways beneath the fuel rack without lifting the bed. At 192 cm of travel, even its inner handle clears the outside of the widest fender. The snorkel stays on the cab.
- Glass and lens parts use their own single slots with zero paint. Use transparent smoky glass and warm lamp emission at runtime. The proof scene uses alpha .19 and warm emission. Use linear masks and the normal convention in [MATCH-GUNS](MATCH-GUNS.md). Original colour is sRGB. Sample the normal as +Y before importer inversion, roughness in R and metallic in G. Paint RGB is main, trim and secondary. Dial faces, serials and warning stripes stay fixed.

## Sockets and part sizes

Size is the local X, Y, Z extent, including hardware. Motion ranges and gameplay effects are suggestions for game integration. No gameplay values have been changed.

| Part | Socket | Position | Rotation | Moving axis and range | Size cm | Tris | Maps | Suggested use |
|---|---|---|---|---|---|---:|---|---|
| `TK_Frame_Tube` | Root | 0, 0, 0 | 0, 0, 0 | Fixed | 350, 213.3, 65.9 | 6,112 | 2K | Lightest, quick turn-in |
| `TK_Cab_Cage` | Cab | 100, 0, 79 | 0, 0, 0 | Fixed | 133, 164.89, 121 | 9,084 | 2K | Open sight lines, very little protection |
| `TK_Motor_Open` | Motor | -6, 0, 49 | 0, 0, 0 | Slide UE +Y 0 to 192 cm | 73, 147, 52.5 | 4,448 | 2K | Low mass, exposed cylinders |
| `TK_Frame_Rail` | Root | 0, 0, 0 | 0, 0, 0 | Fixed | 364, 213.3, 65.9 | 6,040 | 2K | Longer wheelbase steadies a load |
| `TK_Cab_Deck` | Cab | 100, 0, 79 | 0, 0, 0 | Fixed | 136.39, 164.89, 121 | 10,256 | 2K | Weatherproof, best view of the scoop |
| `TK_Cab_Deck_Glass` | Cab | 100, 0, 79 | 0, 0, 0 | Fixed | 115.99, 136.8, 58.69 | 48 | 1K | Windscreen, side glass and rear light |
| `TK_Motor_Cassette` | Motor | -6, 0, 49 | 0, 0, 0 | Slide UE +Y 0 to 192 cm | 73, 162.18, 52.5 | 4,428 | 2K | Enclosed economical drive |
| `TK_Frame_Tandem` | Root | 0, 0, 0 | 0, 0, 0 | Fixed | 408.71, 213.3, 65.9 | 7,736 | 2K | Extra driven axle for heavy loads |
| `TK_Cab_Plate` | Cab | 100, 0, 79 | 0, 0, 0 | Fixed | 136, 164.89, 126.16 | 11,148 | 2K | Protected cheeks and a clear central sight line |
| `TK_Cab_Plate_Glass` | Cab | 100, 0, 79 | 0, 0, 0 | Fixed | 115.99, 136.8, 58.69 | 48 | 1K | Windscreen, side glass and rear light |
| `TK_Motor_Heavy` | Motor | -6, 0, 49 | 0, 0, 0 | Slide UE +Y 0 to 192 cm | 73, 162.18, 53.5 | 4,780 | 2K | Extra torque, heavier casing |
| `TK_Bed_Tray` | Bed | -176, 0, 88 | 0, 0, 0 | UE pitch 0 to +38° | 136.5, 167.89, 41.16 | 1,936 | 2K | Quick to load from three sides |
| `TK_Bed_Cage` | Bed | -176, 0, 88 | 0, 0, 0 | UE pitch 0 to +38° | 136.5, 167.89, 83.8 | 2,736 | 2K | Keeps bulky salvage aboard |
| `TK_Bed_Hopper` | Bed | -176, 0, 88 | 0, 0, 0 | UE pitch 0 to +38° | 134, 169.72, 90.5 | 2,388 | 2K | Tips ammunition into the sorter |
| `TK_Bed_Skip` | Bed | -176, 0, 88 | 0, 0, 0 | UE pitch 0 to +38° | 134, 169.51, 71.5 | 2,628 | 2K | Protects cargo against side hits |
| `TK_Lift_Shovel` | Lift | 166, 0, 42 | 0, 0, 0 | Fixed | 35.89, 86.4, 28.5 | 764 | 1K | Light two-pin linkage |
| `TK_Blade_Shovel` | Blade | 195, 0, 46 | 0, 0, 0 | UE pitch 0 to +62° | 66.26, 120.25, 52.48 | 1,572 | 2K | Low drag general scoop |
| `TK_Lift_Split` | Lift | 166, 0, 42 | 0, 0, 0 | Fixed | 35.89, 110.4, 28.5 | 764 | 1K | Braced heavy linkage |
| `TK_Blade_Split` | Blade | 195, 0, 46 | 0, 0, 0 | UE pitch 0 to +62° | 69.84, 198.25, 54.17 | 1,884 | 2K | Wide reinforced twin cutting edge |
| `TK_Steer` | Column | 114, -31, 119.4 | -28.81, 0, 0 | Local X ±155° after column tilt | 10.5, 36, 36 | 1,084 | 1K | Shared three-spoke wheel and brass horn |
| `TK_Door_R` | DoorR | 124, 75, 116 | 0, 0, 0 | Yaw 0 to −64° | 72.8, 19.59, 44.5 | 740 | 1K | Common removable half door |
| `TK_Door_L` | DoorL | 124, -75, 116 | 0, 0, 0 | Yaw 0 to +64° | 72.8, 19.59, 44.5 | 740 | 1K | Common removable half door |
| `TK_Wheel_Balloon` | Hub | Axles | L 0 / R yaw 180 | Local Y continuous | 72.76, 34.9, 71.7 | 2,508 | 1K | Soft ground flotation |
| `TK_Wheel_Road` | Hub | Axles | L 0 / R yaw 180 | Local Y continuous | 71.93, 34.9, 71.6 | 2,700 | 1K | Low rolling loss |
| `TK_Wheel_Block` | Hub | Axles | L 0 / R yaw 180 | Local Y continuous | 71.6, 34.9, 71.6 | 2,668 | 1K | Resists sharp debris |
| `TK_Wheel_Rib` | Hub | Axles | L 0 / R yaw 180 | Local Y continuous | 71.6, 34.9, 71.6 | 2,748 | 1K | Steering grip on hardpack |
| `TK_Track` | Hub | Axles | L 0 / R yaw 180 | Fixed carrier, skid steer | 92.5, 34.67, 67.27 | 3,316 | 1K | Short independent crawler for loose ammunition |
| `TK_GunRing` | Gun | 94, 0, 200 | 0, 0, 0 | Yaw continuous | 64, 64, 7.55 | 1,832 | 1K | Recessed rotating race for Auto_Base and Auto_Yoke |
| `TK_RoofRack` | Rack | 94, 0, 200 | 0, 0, 0 | Fixed | 94, 133.3, 13.49 | 1,112 | 1K | Low tie-down bays outside the gun bearing |
| `TK_LampBar` | Lights | 163, 0, 116 | 0, 0, 0 | Fixed | 13.18, 136, 22.7 | 784 | 1K | Guarded work lights |
| `TK_LampBar_Lens` | Lights | 163, 0, 116 | 0, 0, 0 | Fixed | 0.8, 110.04, 18.04 | 152 | 1K | Warm lamp override |
| `TK_Winch` | Winch | 166, 0, 70 | 0, 0, 0 | Fixed | 36.9, 85.54, 26.5 | 2,136 | 1K | Cable recovery drum with four-roller fairlead |
| `TK_Bumper` | Buffer | 166, 0, 49 | 0, 0, 0 | Fixed | 22.7, 177, 34.5 | 944 | 1K | Dock rubber and towing eyes |
| `TK_Snorkel` | Intake | 29, -50, 104.5 | 0, 0, 0 | Fixed | 23, 29.5, 91.5 | 668 | 1K | Raised intake above flying grit |
| `TK_CanRack` | Fuel | -9, 0, 126 | 0, 0, 0 | Fixed | 67.39, 115, 79.35 | 1,168 | 1K | Reserve range with two strapped cans |
| `TK_Skirts` | Skirt | 0, 0, 40 | 0, 0, 0 | Fixed | 298, 213.71, 62 | 976 | 1K | Bolt-on cheek plates and lower sill protection |

## Fit and limits

The old cart body spans ±170 by ±85 cm and tops out at 185.5. The starter garage runs X −1200 to −600, with floor 92, ceiling 377 and playable half-width 290. Docking at X −860 facing outward leaves 260 cm aft and 340 forward. These dimensions follow [the original kit](BREAKWATER-KIT.md), [CityCrawler.h](../Source/WrongCaliber/City/CityCrawler.h) and [CityPlayer.cpp](../Source/WrongCaliber/City/CityPlayer.cpp). The first ramp has 260 cm run in gameplay. The upgrade uses 580 cm.

Each size below is a conservative union across the options, including the gun, teeth, nuts and all running gear. Work uses lowered blades. Transit uses raised blades. Ramp columns give minimum **underbody / overhead clearance in cm**. A negative number means penetration on the sampled path.

| Frame | Work L × W × H | Transit L × W × H | Short supported | Wide supported | Short old animation | Wide old animation |
|---|---|---|---|---|---|---|
| TK_Frame_Tube | 443.3 × 213.7 × 247.9 | 448.6 × 213.7 × 247.9 | 6.0 / 7.4 | 19.2 / 6.6 | -15.4 / 5.3 | -15.4 / 5.3 |
| TK_Frame_Rail | 455.8 × 213.7 × 247.9 | 461.1 × 213.7 × 247.9 | 6.0 / 7.5 | 19.2 / 6.6 | -15.4 / 5.3 | -15.4 / 5.3 |
| TK_Frame_Tandem | 500.5 × 213.7 × 247.9 | 505.8 × 213.7 × 247.9 | 8.5 / 6.9 | 19.2 / 6.2 | -15.4 / 5.3 | -15.4 / 5.3 |

**Use the wheel-supported path for the truck.** With the +62° transit stop, the smallest sampled margin beneath the truck is 5.98 cm on the short ramp and more than 19 cm on the wide one. The existing cart's fixed −17° pitch persists almost to the ground and drives the bumper about 15.4 cm into the road. Its wheelbase and animation are unsuitable for the new trucks. No change to CityPlayer has been made. At the crest, account for the middle axle on the six-wheeler. At the foot, unload the pitch when the front axle reaches level ground. Keep the gun level and beds down throughout.

[Clearance readback](../Art/Concepts/Truck/ramp.json) uses tyre support points at the axle stations, samples every 2 cm and raises the rigid chassis to clear the middle support where present. It checks exported low and high vertices against ideal running planes and a conservative continuous 345 cm overhead limit under the pad. The old animation uses 501 samples along the outbound interpolation on level ground. This is a geometry test. It does not simulate suspension travel, tyre deformation, ramp corrugations, terrain or gameplay collision.

## Verification and rebuild

36 new one-slot meshes, 105,076 triangles for one of each, 183.3 MB including maps and FBXs. Every staged FBX was reimported to check its pivot, bounds, triangle count, slot, UV0, finite UVs and UV triangle areas. The [paint audit](../Art/Concepts/Truck/paint.json) lists channel maxima. The raster pass verifies map dimensions, RGB mask sums and zero coverage on glass and lenses. Small fittings use 1K and the broad surfaces use 2K.

The [contact log](../Art/Concepts/Truck/contacts.json) records 116,743 compatible pair tests. Checking all possible pairs covers the 1,080 core arrangements (3 frames × 3 cabs × 3 motors × 5 running gear choices × 4 beds × 2 scoops), all their compatible accessories and mixed hub choices. Every collision between rigid parts involves a pair. The broad phase rejects separated bounds, then triangle BVHs test intersecting envelopes. Moving parts are sampled against the other parts at rest, not all simultaneous poses. Bed and blade steps are 1°, doors 2°, steering 5°, engine travel 2 cm, wheel spin 10° on the left, turret yaw 5° at gun pitch −5°, 0° and +25°. The right wheels use the same rotating geometry turned 180°. These are samples, not a continuous collision proof.

The moving-door barrels, blade bearings, rotating wheels, wheelhouse, tipping beds, engine travel and ring were checked after the last fixture changes. The raw log retains contact at the two fixed glazing rebates and within the existing automatic assembly, including its seating face on the ring. These are mating surfaces. Each record gives first and last sample, maximum overlapping triangle pairs and the bounding box of the first object's participating triangles at that maximum. Box size is not penetration depth. The intersection test cannot detect one closed object completely contained inside another without a surface crossing.

The tilting beds are rigid assemblies with the rear hinge axis provided. There is no telescoping hoist or simulated load. The proof shows the rotation, not a powered unloading cycle. The tread shoes are static. Wheel spin was checked without steering yaw or suspension displacement. The glass cuts into its retaining frame by design. The generated concept and the Blender renders differ in proportion, particularly the width of the common fenders and the shared cab height.

The scene contains five built examples with linked mesh data and relative paths to the textures. The original gun parts are used as references. No game code or Unreal assets are included. Inspect dynamic lights, collision, the ramp controller, steering limits, glazing and seat height in the game before rollout.

From the project root run one line at a time with no competing background Blender job. The final publish command refuses to replace any existing folder. Omit it when rechecking an installed kit.

```
python -B Art/Blender/haul_run.py measure
python -B Art/Blender/haul_run.py build all check sweep ramp report
python -B Art/Blender/haul_run.py publish
python -B Art/Blender/haul_run.py show final pictures save
python -B Art/Blender/haul_verify.py
```


## Strongbox bolt-on armour | second pass

[Revised comparison](../Art/Concepts/Truck/builds_v2.png) · [Strongbox](../Art/Concepts/Truck/strongbox_v2.png) · [Driver's view](../Art/Concepts/Truck/driver_v2.png) · [Armoured scene](../Art/Blender/Scenes/Truck_v2.blend) · [Measurements](../Art/Concepts/Truck/armour.json) · [Paint audit](../Art/Concepts/Truck/armour_paint.json)

These three additional exports reuse the original sockets. Keep the original 36 meshes and use the new parts independently. The inspection scene shows the full set on Strongbox.

| Part | Socket | UE cm | Rotation | Travel | Size cm | Triangles | Maps | Tradeoff |
|---|---|---|---|---|---|---:|---|---|
| `TK_CabMantlet` | Cab | 100, 0, 79 | 0, 0, 0 | Fixed | 137.3 × 183.2 × 66.4 | 2,584 | 2K | Armoured brow and narrow side slots reduce lateral vision but leave the centre of the windshield open. |
| `TK_WheelShield` | Hub | Each axle, ±87, 36 | L 0, R yaw 180° | Fixed to the stationary hub socket | 92.3 × 12.0 × 51.5 | 968 each | 1K | A full outer plate protects each hub. Only the wheel inside it spins. |
| `TK_BedFort` | Bed | −176, 0, 88 | 0, 0, 0 | Pitch 0 to +38° with bed | 145.8 × 193.0 × 98.1 | 3,468 | 2K | Higher sides shield cargo and make it harder to reach over the lip. Parent to the moving bed at local identity. |

The three folders add 21.25 MB. The full set makes the trucks 235.2 cm wide. With the blade raised their lengths are 456.9, 461.1 and 505.8 cm respectively. Overall height stays 247.9 cm. The expanded sweep logged 140,123 compatible pair tests with only the existing glazing and automatic seating contacts. Bed and walls share a single rigid transform. The original short-ramp and legacy animation caveats still apply.

To rebuild the additions against a complete base kit, use `python -B Art/Blender/haul_run.py armour build all check sweep ramp report`. Publish only into empty destinations with `python -B Art/Blender/haul_run.py armour publish`. Render with `python -B Art/Blender/haul_run.py armour show final strongbox driver save` and verify with `python -B Art/Blender/haul_verify.py armour`.

