# Wrong Caliber / Breakwater, refits 01–20

[Open the register](../Art/Concepts/Breakwater20/sheet.png) · [Orbit the ship](../Art/Concepts/Breakwater20/breakwater-20-phases.blend) · [Follow the feed](../Art/Concepts/Breakwater20/cutaway-20.png)

Space advances one refit per second. The Machine floor view layer lifts off the upper works. The twenty comparison plates use one orthographic camera. Dimensions describe the deck. Allow extra room for blades, deployed stairs, gun sweep and the field wall.

## Salvage · 24 × 16 m

01 **Seaworthy, technically.** The little 01 dispatch house, hand sorter and two yellow shoes ride four crawlers. The garage faces the swept road behind them.  
02 **The first line.** A grated trunk and orange picker feed the short starboard lane.  
03 **Full circle.** A teal fascia, yellow rail and rounded conveyor turns close the walk around both ends.  
04 **Back in business.** The scraper ramp drops between reverse blades. A light marks each quarter and a gated stair lands beside the bay.  
05 **Corner office.** Four round water-cooled gun tubs cap the corners. Suspended guns look down past the tracks.

## The works · 36 × 20 m

06 **The splice.** A third pair of bogies carries the inserted engine room, raised walk and exposed yellow girders.  
07 **Bigger mouth.** A leading centre shoe and swept plough wings fill out the bow.  
08 **Second lane.** Orange elevator towers stand above paired cartridge lanes.  
09 **Savings account.** Twin banded silos shelter a larger courier landing at the stern.  
10 **Finders, keepers.** A red travelling bridge carries a claw above the sorting floor.

## The town · 48 × 33 m

11 **Outriggers.** Long crawlers and concrete cheek plates support side plots beyond the old engine beds.  
12 **Gun stations.** Twin .50 and 20 mm batteries reach past the rail on round steel balconies.  
13 **A room with a view.** The pilot house climbs a service tower under a survey array. Dispatch stays at the bow.  
14 **Manufactory.** Sawtooth roof lights expose three presses. Pocket wheels and a third lane serve assembly.  
15 **Upstairs.** Recovered shopfronts rise above the works, with high gun galleries and a scout cradle.

## The centre · 60 × 40 m

16 **Something from the middle.** The stacks come off. A luminous rotor sits in an open, cable-fed iron cradle.  
17 **No moving parts.** Coils and light gates lift the rounds clear of the three guide beds.  
18 **The argument.** A long split accelerator runs under the crane from the stern breech to a projecting muzzle.  
19 **Lighter than it looks.** Lift pots raise the belly 2.4 m on luminous pins. The ramp and boarding stair reach farther.  
20 **Breakwater.** A folding field fence repeats 01 on its hinges above the old concrete. The core burns white and four more twins take the high line.

## What transfers

Keep the dispatch house, scoop, depot, cart and water-cooled receiver as existing kit. Make the pinned shoe, hub, one-metre lane, corner, gated rail, pickup, tub and downward mount socketed modules. Use one shared feed interface for the lift, wheel and magnetic gate. The silos, press bays, street fronts and crane can occupy plots. The big twin stations are silhouette studies. Their housings still need game-ready pivots and collision.

## What to prove in Unreal

The moving reference frame is the hard part. Keep walking, mounting, vehicle docking and sorted inventory stable across a pivot, a reverse and a height change. Test dropping the ramp after backing into a full spoil bank. Reserve a clear approach even when stopped. Give tracks signed distance per side and separate visual links from collision. Move inventory at transfer events and instance visible rounds along the active lane.

The Blender timeline tests short track travel. Vertical rays found no obstructions across a sampled 0.9 m strip of the main walk. That check excludes the feed lanes and does not test a moving player. Lifts, guns, hooks, shields and feed transfers are posed. Street scenery and callouts belong to the presentation renders.

## One change to test

I would unlock the 20 mm station at 12 with a local magazine and introduce continuous 20 mm feed at 14. That gives the third lane a visible payoff while keeping .50 and .30 separate. Keep hand feeding the water-cooled guns until the second lane arrives.
