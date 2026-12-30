# Wrong Caliber | Five ways out of the garage

[Compare all five](../Art/Concepts/Truck/designs.png)

**My pick is 5, Deckhand.** The wheelhouse puts the driver close enough to see what the scoop is doing. The same handrail, lamp guard and step could come straight off Breakwater. Take away the hopper and an axle and the little four-wheel version would still belong to the ship.

Choose the construction style for the whole family. Every direction keeps a separate frame, cab, engine, running gear, bed, front tool and small automatic mount. A different bed or axle count should still look like a repair the same workshop could have done.

## 1 · [Bare Bones](../Art/Concepts/Truck/design_1.png)

A deck fitter built a sand rail from the contents of the pipe store.

- **Across the kit** — Triangulate the frame, cab, tray sides and rack with bent blue-steel tube. Leave the cylinder fins, hose unions and radiator visible beneath the tray. Use perforated wheel centres, fat tyres, paired clevis plates on the scoop and split collars on the gun crossbar. Lace canvas between rails wherever the driver sits or leans.
- **Strength** — A wheel, engine or armour upgrade changes the outline immediately. The driver can see the front suspension working.
- **Weakness** — The exposed rear engine competes with deep beds. It needs a fixed clear space under every tray, even the hopper.

## 2 · [Rural Route](../Art/Concepts/Truck/design_2.png)

The last truck on the postal round has taken up recovery work.

- **Across the kit** — Give the cab, removable engine bonnet, fenders and lamps rolled lips and rounded shoulders. Use pressed green steel over straight channel rails, narrow agricultural tyres on split rims and timber in steel stake pockets. Strap hinges, bonnet catches, a shallow curved shovel and a pressed gun-ring pedestal repeat the same soft corners. The recovery boom shown is optional bed dressing.
- **Strength** — The warm timber, cream roof and familiar bonnet give even the starter truck a history. A replacement door can tell a story.
- **Weakness** — Compound curves need clean joins. Each replacement bonnet and fender must meet the same cowl line, and the long nose hides the cutting edge.

## 3 · [Strongbox](../Art/Concepts/Truck/design_3.png)

A mobile safe has been put to work collecting scrap.

- **Across the kit** — Fold the cab, vented engine cover and skip from flat armour with clipped corners. Protect the ladder frame with removable skirts. Use squat block tyres, bolted hub discs, external hinge barrels, recessed latches and paired lifting eyes. Carry the fold down the middle of the scoop and sink the gun race into the roof.
- **Strength** — Easy to read at distance. Every added plate has a visible edge, fixing and purpose.
- **Weakness** — The slit windshield and high cheeks give the worst first-person view. The lower sill and centre mullion need a driver-eye study before committing.

## 4 · [Mud Clerk](../Art/Concepts/Truck/design_4.png)

A logging tractor keeps working long after the road runs out.

- **Across the kit** — Put a long louvred engine case, open half-cab and slatted steel bed on riveted channel rails. Pair front tractor tyres with short rear bogies on pinned carriers. Repeat the track pins in the toothed scoop, tailgate and tool pivots. Carry the gun on a steel hoop through the oilskin roof and blacken the exhaust above the hand guard.
- **Strength** — The front wheel and rear track tell the player what it does before it moves. The open side gives a clear view down to the ground.
- **Weakness** — The track needs room for its upper run beneath every bed. The stack and fabric canopy also compete with turret traverse.

## 5 · [Deckhand](../Art/Concepts/Truck/design_5.png)

A tugboat wheelhouse has gone ashore on six wheels.

- **Across the kit** — Build the family around a shallow box frame, a glazed cab with a projecting brow and a side-loading engine cassette. Repeat folded green returns, guarded round lamps, worn brass rails and ochre step noses on the racks and bumper. Put short wide tyres under common arch sections. Use removable hinge pins on the scoop, paired trunnions on the bed and a low circular deck flange for the gun.
- **Strength** — The cab's flat face leaves room for cargo on a short chassis. The step, hatch and hopper pivots make the assembly sequence easy to see.
- **Weakness** — The cab, front tyre and engine all want the same vertical space. Set seat height and gun clearance first, then make the engine withdraw sideways behind the front axle.

## Scale and fit notes

These are generated design studies with an approximately 178 cm mechanic. Perspective and figure scale vary slightly. The pictures are unsuitable for tracing dimensions. No truck geometry has been built or clearance-tested.

- The existing Cart_Body spans X −170 to 170, Y ±85 and Z 22.8 to 185.5 cm. Cart_Wheel has radius 38 and width 26. The four centres are at X ±112, Y ±76, Z 38. Cart_Steer centres at (28, 0, 112).
- The starter garage runs from X −1200 to −600, floor 92, ceiling 377. Use the narrower playable width of 580 cm and clear height of 285 cm. The parked origin is (−860, 0, 92), facing out at yaw 180°. This leaves 260 cm behind and 340 cm ahead of the origin. The first ramp spans 260 × 580 cm in its local plane.
- Target about 440 × 200 × 250 cm with the scoop stowed and the gun level. The existing Auto_Base is 46 cm across. Auto_Yoke shares its origin and Auto_762 pivots 30 cm above it, reaching another 14.72 cm above that when level. Aim for a mount plane at 205 cm or lower. Check the transition under the pad as well as the parked height. The current cart animation pitches down by 9° and 17°.
- Measurements come from Blender 5.3 FBX readback, [Breakwater](BREAKWATER-KIT.md), [the ship constants](../Source/WrongCaliber/City/CityCrawler.h) and [the docking path](../Source/WrongCaliber/City/CityPlayer.cpp).

[Built-in image generation prompts](../Art/Concepts/Truck/design-prompts.txt)
