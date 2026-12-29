# The moving base: Claude's refinement and five ways to do it

Written before reading GPT's version.

## Owner's idea, restated
The base moves around the pile. You relocate to reach better ammo and to find fuel depots and caches. The pile can be far larger because only the rounds near the base are loaded. The base is upgraded over time; closer to the centre, new energy sources make upgrades more futuristic. A world disarmed itself and dumped all its ammunition on another world that was not expecting it. Later a bio weapon went off and released the zombies. People survive on moving land forts and cities. Landmarks: destroyed cities, wrecked crawlers, other active crawlers. Multiplayer: each player runs their own city, crossing the ammo, sorting it for usable material, holding off hordes.

## Refinements that apply to every version
* **Title and story join up.** The bio weapon was not fired. It was one shell packed in the wrong box: a mislabelled round, dumped with the rest. "Wrong caliber" is the cause of the apocalypse. "The Great Disarmament was a complete success. It was somebody else's planet."
* **Rings, not levels.** Shore (small arms, diesel), Drifts (7.62, wrecked crawlers), Deeps (.50 and 40 mm, drowned cities), Core (rail, unknown energy). You can see the glow of the Core from the start.
* **The goal has to change.** Nobody can sort a planet. Reach the Core and find the box. "Sort everything" survives per site: a claim cleared to bare ground pays a bonus and stays cleared on the map.
* **Fuel is a leash, not a timer.** Stopped machines sip, moving burns. Running dry never ends the game: you can always hand-sort powder into poor fuel and limp. Surplus ammunition as fuel is the pressure valve for calibers you do not use.
* **Free building stays.** The deck is a build grid with free walls. The player chooses the site by where they park.
* **Moving must be a pleasure, not a repack.** Everything on the deck stays connected while driving. Only things on the ground get left behind.
* **Heat gives a reason to leave.** Noise at a stop builds a crowd. Leaving sheds it. No forced clock.

## The technical trick
Keep the base still and move the world. The crawler stays at the origin; ground, ammo, wrecks and zombies slide past and turn around it. Belts, turrets, hoppers, walls and the player never sit on a moving platform, so the present grid and rules carry over. Ammo ground is generated in blocks from a seed; only changed blocks are saved. In multiplayer each machine keeps its own city at its own origin and draws the others as visitors.

## Five ways

### K1. Park and dig
One great tracked deck. Drive, pick a spot, drop the skirts, dig until the ground is poor or the crowd is rich, leave.
* Verb: choose when to go. Rhythm: calm drive, busy stop, scramble out.
* Free walls on the deck, plus cheap ground walls you may abandon.
* Best at: clear rhythm, closest to what exists. Weak at: driving may be empty time.

### K2. Never stop
A plough ship in a sea of brass. The bow scoop feeds the plant, so speed IS the sorting rate. Too slow and they climb aboard; too fast and the belts choke and rounds spill off the stern.
* Verb: set the throttle. The trench behind you is the road the horde uses.
* Best at: spectacle, tension, a base that is always alive. Weak at: little calm for sorting by hand; steering while building.

### K3. Circle the wagons
A land train. Each car is a small build deck: sorting car, gun car, wall car, fuel car. On the move it is a long thin line to defend. Parked, you bend it into a ring, a hook or a wall across a pass, and that shape is your base.
* Verb: shape the line. The order of cars decides how ammo flows and what is exposed.
* Best at: every stop is a new layout from the same parts; co-op trains can link. Weak at: small decks limit free walls; coupling belts between cars.

### K4. City of wrecks
You begin on a coal cart. Every wreck you find can be cut up and bolted on, so the city becomes an ugly map of where it has been. Weight needs power; power needs better fuel; better fuel is deeper in.
* Verb: salvage and attach. A drowned tram depot becomes your east wing.
* Best at: ownership, story, landmarks that matter. Weak at: many large models; lopsided shapes and pathfinding.

### K5. Mother and camps
The crawler is home and cannot dig. It drops camps: free ground bases with walls, diggers and turrets that keep working while you drive on. Hauliers run back until the line gets too long, then you fold the oldest camp and leap ahead.
* Verb: stretch the line. Several fronts, one of you.
* Best at: keeps "place it anywhere" most fully; suits several players. Weak at: attention split; off-screen camps need simple simulation.

## Where I stand before the debate
K1 as the skeleton, with K4 as its growth and the parked ring of K3 as a later upgrade. K2 is the best trailer and the riskiest hour.

## What worries me
1. Moving cities will be compared with Mortal Engines. Ours needs its own look: depot machinery, conveyors and brass, no Victorian London, no city eating city.
2. Dream Engines: Nomad Cities, SAND and Volcanoids already have moving bases. The sea of ammunition and the sorting are what is ours.
3. Two scopes at once (bigger world, new base) plus multiplayer cities. Solo with one ring first.
