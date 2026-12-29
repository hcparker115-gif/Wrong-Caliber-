# Wrong Caliber | The road is loaded

**GPT design pass · 29 December 2026 · Solo first**

I can see the diesel sign over the brass. Under it is the road. Under the road sign are about forty people who have been waiting for the road to reopen. I put the 1917 on the wrong end of town.

**Make the player sort a road through the world, then drive their entire neighborhood through the hole.** The good bit comes ten seconds later, looking back from the same gun as the old skyline slides between the walls they built. If the game works just as well with a loading screen between mines, we have wasted the crawler.

## 1 | Independent pass, written before opening Claude’s draft

### What to settle before drawing a bigger vehicle

**A city is the save file.** The owner solved the best reason to leave and the best reason to stay in one stroke. I want a better place to dig. I refuse to give up the place I built. Keep the chipped paint, jammed-up junction I bodged around, named streets, stock, sight settings, first bucket and crooked line of guns. Scale from a municipal recovery rig to a rolling industrial district. One operator, one occupied chair. Habitation blocks can be sealed, empty or repurposed. Other survivors have their own crawlers. No residents to feed, troops to post or second seat a friend has to fill.

**Give the trip a finish.** Reach the receiving city at the centre and put one marked public freight route back into service. Along any chosen path, uncover a way through each belt of wreckage and recover the local power equipment. At the terminal, sort out the buried points, connect the recovered supply and throw the switch. A small unattended freight car takes the route back out with the destination board turned over to **OUTBOUND**. Show it passing the first place you dug. Credits, then keep the city and open other routes. Give each stretch a local finish, such as exposing both rails or clearing a pump. No planet percentage, mandatory extermination, prescribed loadout or surprise boss. Keep a continuous route on the map. A bypass counts if it reconnects. The depot at the end cannot know how many loose rounds exist on a planet.

**Why stop, why leave?** Idle by choice. Moving lets a rake skim the loose top. Bracing a deep head, lifting a wreck intact and connecting a pump take a stop. A head has a visible reach and a finite bite. Past the stripe, the next lot sits beyond the boom, under a different obstruction or on the wrong side of a dangerous approach. Show two real offers from the rail, for example a safe slug spill beside a cache and a buried 7.62 convoy on a shortcut. Let even an unarmed player prefer the second. Staying put to rearrange the neighborhood is free. No hidden penalty for knowing how to enjoy a view.

**Fuel buys a choice of road.** Use a separate, self-contained house supply for lights, guns, sorting, planning and repairs. A normal traverse costs a quoted quantity of traction fuel, debited as distance is covered. Show destination, cost, remaining range and nearest known reserve together. No consumption while stopped, turning in place or browsing. Begin with three ordinary legs. A marked depot fills the tank, a roadside can buys a leg, a deep detour might cost two. Keep a reliable longer service road between supply points. At empty, a low-power recovery drive can always reach a marked supply point on surveyed ground, even after a drained cache or a save. It skips rich shortcuts and skips the wait once clear of contact. Never demand twenty minutes of limping. If everyone always takes recovery, improve the destinations that paid range can reach.

**Build a town, carry it whole.** Draw wall segments at any heading anywhere the deck supports them, including inner rings and detached guns on plinths. Optional snapping. Give turrets wall or stand mounts, hoppers and belts a deck-local metre grid with short swivelling end connections. Inspect sight wedges, actual feed reach (start at 6.5 m), gate clearance and a walk back to the controls. Carry endpoints, rail sockets, inventories, lane progress and targets by stable ID. A wall move takes its gun and loaded rack offline briefly. Driving keeps them live. Extend the slab at its edges without recentering the old layout. Cap the road-going hull envelope, reserve clearance for the largest rig on main routes and fold only projecting tools automatically. Never ask a player to strip the side of town to fit a plot-critical bridge.

**Fort height can make defense a fraud.** Give the chassis a low outer service walk. At rest, loading ramps and banks abutting the hull lead onto it. In motion, slow walkers can grab the low rear steps or meet the bow at crossings, never sprint to catch a faster city. Show actual contact points before a stop. Price walking around a wall against attacking through it to the working intake or traction breaker. A wall across the deck matters. A row of hoppers can be clambered over. Make the operator see a hand reach the lip before a climber crosses onto deck space. Leave stragglers and their last noise out in the world. Anyone already aboard comes along.

**Do not make progress a punishment.** Choose 5.56, 9 mm or 12 ga slug at the crate. Issue the matching handheld, automatic, primed hopper, three movable wall lengths and three bays. First heavy is the water-cooled 1917 MG with hose, can and 7.62 feed, before a 7.62 auto. The operator can work the heavy. Every unattended weapon is automatic. Every display, visible belt at a gun, case, magazine and tracer uses that weapon’s sole ID. Hide an empty feed. No generic brass on a rail gun. Kills alone pay money. First correct sort of live stock earns XP once. Scrap supplies material, never money. Issue basic handling and route equipment through work and discovery so zero cash is survivable.

Start with a stray, then a trickle. Let sustained, supplied strength raise the crowd slowly and let actual work and firing draw it locally. Cap arrivals below demonstrated clearance during ordinary play. A new gun should buy a visible spell of relief. Keep the 45 s rise, faster fall and 12 s breach lull as test values. Replace repeated cash seizure with a local breaker trip, free repair and short recoil. One incident cannot cascade into a reset. No lost kit, placements, unlocks, samples, stock or route progress. Heat is a simulation value with visible heads turning, a needle and approach marks. **No audio work, wind, sirens or background loops.**

**Hands keep the interesting jobs.** First pan, 30 live rounds including 15 for the chosen gun. Fit the groups into actual stamped recesses. The samples teach the tray permanently. Known stock carries on while an unfamiliar group waits on a separate lip. Later, pull a small test pan from either exposed seam before committing the city. Its contents come out of that seam and reveal the next lot’s real mix. Or pluck the exact box the dry gun needs and carry it past a long queue. Automation can do both more slowly. No compulsory recalibration, random jam or repeated sorting for XP. The first bucket stays on the final wheel. A counter can say **THIS PASS · 2,000 OF THOSE** after 60,000 live rounds. Show a stripped street underneath.

**The world remembers cheap facts.** Store surveyed cells, exposed strips, exact remaining counts by ID, fuel taken, route links and salvaged structures. Far away, show a stepped mass of cinders, crates and glinting seams, with wrecks sunk to their upper floors. Only nearby workings get individual cartridge meshes. A loaded region is the union around active cities. One shared cut means one remaining count. Leaving a cell never returns a load to the ground. Keep transfers, first-credit flags and spent rounds separate. Roll back an interrupted reservation or finish it once.

### What actually has to change in the rules

The existing header describes a playable yard. The earlier million-round plan describes a proposal. Neither is the crawler.

| Current assumption in `Source/WrongCaliber/Rules/WCRules.h` | Crawler decision |
|---|---|
| `kPile` is 5,000 + 7,000 + 8,000. `Step` ends the game at that many sorted items. `Dig` rolls a mix influenced by the starter. | Finite manifests per strip, shared across cities. Bias only the personal issue pan. Check route connectivity and terminal power to finish. A friend’s choice of pistol cannot reroll a hillside. |
| `wallA/wallN`, `Space::Front`, fixed ramp cells, section Y and a single sliding heavy | Stable deck segments, independent stands and explicit climb links. Keep the 1917 on a straight run and let the player re-dock it across corners. Replace the three-adjacent-wall start gate. |
| `Credit` pays for junk, XP varies by round, `Remove` divides remaining turret stock by three and `Settled/UnDig` can restore by layer | Retire junk payouts and the shot multiplier together. One live round, one first filing, one shot. Start at one XP per live round and reprice the shop before scaling up. Save actual in-flight lots, including on a packed machine. |
| One team owns everything, thing array slots can change on removal and heat follows a section | One owner per city, world-owned sources, persistent IDs independent of array index, world positions for old disturbances. Keep the request-based rules interface. A stock transfer gives no second XP. |

### Five different jobs for the same solitary operator

All five use the rules above. Cost is relative to the current yard. Even the cheapest needs a moving deck, spatial saves, new placement and attacks. **Large** adds one bounded specialty to that rebuild. **Very large** adds several coupled systems. **Extreme** adds a second traversal or construction problem. These are design estimates.

#### G1 · Cut Through — excavate

*The shortcut is made of the ammunition you need to survive opening it.*

A low, square road grader on four crawler trucks carries a high street down its spine. Aim it at either end of a buried underpass. Sample the face, look along the proposed gun line, brace the head and choose a strip. Lower the crest until the gun can see across. Stop there, or take the last bank and let feet through. The whole city follows the cut under power on a plotted arc. Stop anywhere reachable along that arc. A bypass around the block costs more diesel and reaches a different deposit.

Build a diagonal wall across the service walk and put a hopper and filtered belt behind the safe end. Put the 1917 on either straight. The grab drops the road fill through the taught tray. Switch its 7.62 output from stock to the gun before the final pull. Walkers on the far side have a new short path to the lip. The bank used to be a wall. Nearer the centre, twin heads open offset lanes, then a wheel exposes an entire interchange while the city inches behind it.

**Two cities.** One digs a flank the other can shoot down. Either can use the cleared road, and only the extracting city owns that lot unless it sends a box. **Best moment.** Turn around on the moving deck and see the automatic you placed ten minutes ago firing back through the gap from the opposite side. **Risk.** Every road becomes an identical last scoop. Vary the height of the shot, number of exits, cost of going around and which bank hides fuel. **Cost — large.** Authored stages and a traversable route graph keep the hard geometry finite.

#### G2 · The Long Comb — steer

*Draw your next ammunition belt with the tire tracks of a city.*

A broad, low combine has independently liftable gathering shoes across its bow. Stand at the front window, sight a red seam between two brass ones and mark a sweeping turn. Let the pilot hold the curve while you go aft. Each shoe feeds its own sample drawer and trunk. Lift the outer shoe to avoid burying the short slug line in surplus, or sweep wide and divert the extra to stock. Watch the real cleared stripes behind you. Stop to plunge into a buried lot and extend range at a tanker. A second pass over bare ground simply burns the quoted fuel.

Free walls create firing lanes across the tail. Build separate hoppers near the corners or cross the belt runs to supply the outside of the next bend. A tight turn swings the stern toward a pack. Walkers board from the inside bank and a straight run leaves the rest behind. Inward upgrades add offset heads and then powered crossfeeds that let you deliberately harvest two parallel lots for opposite flanks.

**Two cities.** Stagger two swaths, split a rich seam or screen the slower harvester’s exposed turn. **Best moment.** From the tail, see a clean S of pavement, red shells on the near belt and the slug gun firing down the inside of the S. **Risk.** Watching shoes, steering and tending the factory compete for the same eyes. A useful course hold is essential. **Cost — very large.** Continuous swept collection, path prediction, moving contacts and readable seams at speed.

#### G3 · Next of Kin — graft

*Every dead crawler is a neighborhood you can take home.*

Drive a skeletal municipal transporter sideways against a wreck. Park, uncover its docking sill and inspect two intact sections. Winch the pump house across whole, or strip it to reach the ammunition vault beneath and keep the opposite foundry wing instead. Fit the chosen slab flush to any compatible free edge. Keep the old street name. Recovered structures can be emptied, moved or stored. A plain expansion slab is always available through sorting progress.

Free-build walls, guns, hoppers and conveyors across joined slabs. A reclaimed sorter comes with real mixed stock and a peculiar outlet position. Sample that load and connect its useful branch. A wreck’s reserve tank buys the next crossing or an optional extended tow. Dead climb through the newly exposed service passage until you shut the joint. Inward, salvage a traction substation and then a compact power district that frees an entire old engine bay for machinery.

**Two cities.** Split the two useful wreck sections, or swap an uninstalled wing at a rendezvous. Give both operators the discovered technology. **Best moment.** The ruined post office you used as a shooting perch leaves the wreck with you, its mail hatch now passing 7.62 boxes. **Risk.** One optimal module list turns the rest into junk. Limit unique shapes and offer genuinely different outlet geometry. **Cost — very large.** Slab ownership, seams, packing, connectivity checks and a sizeable in-house wreck kit.

#### G4 · Last Collection — retrieve

*Build the fortress you would trust to cover your walk back.*

Park a tall recovery truck broadside to a half-buried block. From the cab, mark a reachable window and check the automatic’s view. Walk out along a powered recovery cradle, drop onto one short accessible balcony, open lockers by hand and choose what rides the first lift. Send back a fuel drum to afford the far route, or a mixed pallet whose first sorted box can reopen the gun covering your return. A deck-operated slow winch and return control keep the whole job possible without leaving safety.

Slide a wall to uncover the far window. Build hoppers and belts under whichever crane landing you chose. Tip a handful by caliber on site or let the home tray handle the pallet. Opening a shutter gives walkers a path down to the cradle’s foot. Pull back at any point with what is secured. Closer in, telescoping galleries and paired lifts reach deep into wrecked towers above the ammunition. Drive to change which floor you can reach.

**Two cities.** Opposite windows, independent lifts and a crossfire over the courtyard. No passenger or rescue dependency. **Best moment.** See the belt you built across town start moving from a dark apartment, then see the matching gun clear your way back. **Risk.** Leaving home turns the game into room looting and doubles the environment budget. **Cost — extreme.** Traversal, recovery, interiors, remote combat and safe transitions on and off a moving body.

#### G5 · Public Works — reconnect

*Spend the ammunition you could have kept to bring a dead city block back online.*

A cable drum the height of a house sits behind a squat electric tractor. Drive up to a ruined tram junction, ground the shoes and inspect what still works. A pump circuit would refill the tank and open the long way round. An automated crossing battery needs a crate of 9 mm and will cover the next two blocks. A bridge motor opens the short way through a crowd. You can energize two branches at once. Change the patch leads or leave an independent recovered supply behind and move on.

Build the switch aisle anywhere between free walls. Draw a belt from the taught tray to a street outlet or your own hopper. The same finite boxes can serve either. Street guns are unmanned and only take their own caliber. A live drawbridge or tram brings walkers over real ground. The first district stays useful as a fuel stop. Later substations let you connect two districts and throw a distant switch from your rolling town. Keep the central freight line on its own permanent supply once commissioned.

**Two cities.** Energize opposite ends of a district, share use of the resulting bridge, retain separate stores and agree before interrupting another operator’s connection. **Best moment.** A street you passed an hour ago lights in sequence and a gun you supplied covers the freight car’s return. **Risk.** The interesting work migrates to a circuit diagram. Require every choice to change something visible from the deck. **Cost — large** with a few authored switch states per landmark, extreme if allowed to become a second open-world power simulation.

## 2 | After reading CRAWLER-CLAUDE.md

### Where I disagree

- **Keep the wrong box as a clue.** A mislabelled shell is a good title joke. Making it the sole cause establishes culprit, mechanism and intent the owner left open. Finding it is also a poor last interaction for somebody who just built a city. Find the offending paperwork while doing the final sort. Let the last action change the world.
- **Keep Shore, Drifts, Deeps and Core as landmarks on a gradient.** Perfect concentric loot bands turn exploration into driving straight inward. Let an overturned express spill advanced freight outward and an old armory supply starters deep inside. Put a recognisable broken receiving mast above the centre. A permanent glow over every horizon flattens the place and spends the futuristic reveal in the opening shot.
- **Bare ground should be the reward.** A bonus for complete claims sends a careful player after the last three items in a map square they cannot see. Reward exposing a loading apron with a place to brace, a visible road with passage, a pump with range. Map the strip as permanently clear. Offer optional local receipts.
- **Stopped machines “sip” means a timer.** A slow player still pays to read or build. Hand conversion of ammunition to emergency fuel adds chores exactly when the player has already made a mistake. It also invites hoovering every seam into an all-purpose tank. Keep an independent recovery drive. Surplus IDs can feed a crossing battery, be traded as already credited stock or stay put.
- **Heat alone makes leaving cheesy.** If turning the key clears the crowd, shuttling a metre is perfect defense. Heat decays at the old workplace. Boarders and nearby pursuers keep their positions. A drained deposit, a better angle and the next fuel sign should sell a move on an empty map.
- **“Free grid” skips the most expensive design work.** Where can a walker board, which wall buys time, how does a hopper feed an angled gun, what happens to a bent rail, can an expansion invalidate yesterday’s route? Answer those with service walks, attacks on reachable edges, explicit ports and hull clearance before multiplying cities.

### The five versions under pressure

| Claude pitch | What breaks in an ordinary session | What I would keep or change |
|---|---|---|
| **K1 · Park and dig** | An optimal player points the same fortified side at every scoop, watches the count decline and presses Next. Throwaway ground fortifications turn every departure into a cleanup bill. | Excellent chassis. Make the cut alter the route and the side under attack. Keep all ordinary equipment on board. If ground gear is tried, auto-reel one apron before departure. |
| **K2 · Never stop** | Belt saturation sets one solved throttle. A player reading the tray either spills valuable rounds or gets boarded. Requiring constant motion contradicts taking time over a hand sort. | Let a plotted pass continue while building, with an explicit stop and automatic shoe lift on overload. Choose which *mix* to take across the bow. The exposed wake is worth stealing. |
| **K3 · Circle the wagons** | Closing the ring can hide every gun’s near target. A real articulated train cannot assume arbitrary curves between buildings. A belt crossing a hinged coupling has to survive changes in angle, separation and reversal. | Strongest alternative geometry. Two hinged side decks on one spine, with a few previewed poses at rest. Only sealed packets cross a hinge port. A hook can expose a battery while screening the pump. Keep interiors freely buildable. |
| **K4 · City of wrecks** | Growth makes favorite routes impassable. Requiring stronger fuel to haul the module needed to reach stronger fuel can strand the best scavenger. A unique mesh for every wreck blows the art budget. | Best emotional fit. Use standard underframes and visibly different civic tops on a known hull envelope. A larger plant buys more simultaneous work. It never revokes travel. This overlaps G3 almost completely. Count it once on the shortlist. |
| **K5 · Mother and camps** | The mobile city is the one place where the player cannot do the signature job. Off-screen workers require durable claims, supply paths, attack resolution and believable losses in areas supposedly unloaded. Solo becomes a queue of emergencies. | Cut as a campaign. Try one retractable dredge shoe inside the local simulation, with a full tote returned on recall. Keep the crawler capable of digging. |

Claude’s K1 + K4 is sound as a long-term frame. I would leave K3 out of that combination. Hinging a deck after players have filled it with arbitrary seams, coupled wings, diagonal walls and belts is another game’s central engineering problem.

### Should the city stay at the origin?

**Yes for its floor plan. No for the live world.** The useful trick is to keep the simulation of a belt in city metres. Moving every mountain in Unreal to avoid moving one floor trades a local problem for a global one. A straight, isolated travel vignette with no interactions could scroll distant scenery. That is the limit of my endorsement.

| Test | Where a naïve moving world fails | Design I would test |
|---|---|---|
| Tight turn beside a stationary mast | Translation alone is wrong. The scene needs the inverse city rotation about the right pivot every tick. At 5°/s a point 1 km away sweeps about 87 m/s in that frame. Position, apparent velocity, traces and the old sound location must all agree. | Keep authoritative ground, mast and heat fixed. Move one kinematic hull at controlled speed and yaw on swept, surveyed paths. Keep the playing floor level. Put pitch, roll and suspension travel on the trucks. |
| Jump from a turning corner, drop a case, fire across the lip | A rotating frame needs acceleration terms for free bodies. Moving terrain by teleport can bypass contacts or launch debris. An actor attached to a floor and also carried by character movement can inherit motion twice. | Use a single movement base for the operator. On release inherit hull velocity plus angular velocity crossed with the offset from the pivot, once. World traces start at the transformed muzzle. Simulate few loose props. Belt rounds are counted packets. Transfer a climber once at a moving contact marker. |
| Night run past a depot | Moving the district makes ostensibly static casters dirty. Ground lamps and decals slide if left behind. Turning a directional light to compensate can invalidate its shadow cache. Giant moving bounds are expensive too. | Keep buildings and exterior lights fixed. Attach only work lights to the hull, shadow a few near the operator, split moving meshes into tight groups. Compare shadow invalidations at rest, in a turn and on cell arrival. Check [Epic’s Virtual Shadow Maps guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine?application_version=5.9). |
| Turn 180° with the sun on the left | A sky fixed to a stationary deck leaves the sun on the same shoulder. Rotating just the sky disagrees with direct light, distant landmarks, fog and reflections. Pitching the world would also tilt the horizon. | World-space sun and horizon. The moving deck changes bearing beneath them. Keep the distant core mast on its true bearing and match its proxy to the streamed landmark. |
| Pan across guard wire, shiny brass and a distant crowd | Temporal upscaling can trail thin detail when recycled chunks, teleports or shader motion give the wrong previous transform. Correct inverse motion can work. Motion itself does not guarantee ghosting. | Preserve previous and current transforms for visible pieces and instances. Initialize new instances sensibly, keep IDs stable and avoid sliding textures for physical objects. Inspect velocity and reprojection against a native-resolution reference. Use a camera cut only for a real discontinuity. See [Epic’s TSR guide](https://dev.epicgames.com/documentation/unreal-engine/temporal-super-resolution-in-unreal-engine). |
| Two approaching cities grab the same cache | Each client can choose a different rendering origin. That cannot decide who owns one drum, where a shot hit, which hull blocked a road or whose load survived disconnect. Two local zombie copies can pay twice. | One authoritative world with stable cell and city IDs. Replicate timestamped hull poses and local build changes. Server resolves one claim, one kill and one handoff per ID. Predict and smooth visitors for display. A client can offset its view without changing the rules. |

**The alternative has a real bill.** A moving deck still risks foot jitter, camera drift, hierarchy updates, dynamic shadows and traces one frame behind the gun. Start with one simple collision floor and grouped visual instances. Attach equipment logically in deck space. Update the hull before sampling contacts, movement, muzzle transforms and the camera. Keep a ground route field and a deck route field joined at a small number of live boarding links. Do not rebuild an entire navigation mesh for a passing town. Test walking diagonally during a hard stop and shooting a fixed sign from a turning corner before producing a city kit.

Keep world coordinates precise and prefetch the next bend, including collision, before committing a route. Use [World Partition streaming sources](https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine) for authored scenery where appropriate. Give the pile its own sparse data. A seed plus generator version defines the untouched strip. Save changes, in-flight lots and occupied cells independently of render chunks. On overlap, simulate a single cut and crowd. A disconnected city parks safely after its pending transactions settle. Solo ships first. Test two simulated claimants against one final batch before spending on netcode.

**Performance gate, unmeasured.** The old yard’s [optimization log](OPTIMIZATION.md) records a 6.6 ms GPU yard view after excluding moving parts and rounds from costly updates. That is no forecast for travel. On the RTX 5070 Ti at 2560 × 1440, target 99th-percentile frame time at or below 16.7 ms without frame generation. Log streaming hitches separately. Stress a turn into fresh ruins with a working line, 1,500 visible walkers and a newly opened road. Start with 4,096 nearby decorative rounds pooled across the view, baked relief beyond the hands, and fixed coarse collision per cut stage. Measure game, render and GPU times separately. Reduce shadowed lamps, distant detail and decorative density before changing any counts or dropping a live attacker.

## 3 | What somebody else already sells

Short public search, 29 December 2026. Store and developer descriptions establish advertised mechanics, including announced features. I have not played these builds. These are competitors for the pitch as much as for the mechanics.

| Reference | What is already there | What we need to show instead |
|---|---|---|
| [Dream Engines: Nomad Cities](https://store.steampowered.com/app/1076750/) | Automated production, population management, growing raids and a flying city that evacuates to another map. | Walk past the same crooked wall as the city crosses the excavation. Look back and recognize the road you permanently opened. Nobody needs a meal break. |
| [SAND: Raiders of Sophie](https://store.steampowered.com/app/1431300/SAND/) | Custom Trampler compartments, engines, reactors, guns, on-foot and onboard fighting, loot and extraction with other players. | One operator can make a whole city work. Show an exchange between independently owned cities, with no boarding party, crew requirement or risk of losing the build. |
| [Volcanoids](https://store.steampowered.com/app/951440/Volcanoids/) | First-person mobile drillship home, upgrades, hostile robots, eruptions and progression toward the volcano core. | Reaching a centre in a drilling machine is familiar. Show the operator deliberately leaving a thin ridge standing because the walkers behind it would reach the gun before its first box. |
| [Keep The Ammo Flowing](https://store.steampowered.com/app/5158540/Keep_The_Ammo_Flowing/) | Closest mechanical overlap. Mine iron, forge ammunition, extend track, supply an automatic turret, switch a moving rig between travel and siege under swarm pressure. | A generic mining and turret trailer loses this comparison. Our road already contains several incompatible finished rounds. A player can have thousands of rounds and one empty gun. Show the actual cartridge that fixes it and the path its removal opens. |
| [Zompiercer](https://store.steampowered.com/app/1262460/Zompiercer/) | A customizable train home, travel, zombie survival, looting, crafting and exploration at stops. | A ruined apartment alone cannot carry G4. The distinguishing shot is looking out its window and seeing the automatic line you built defend the lift. |
| [Scorching Engines](https://store.steampowered.com/app/2640660/Scorching_Engines/) | Explicitly cites *Mortal Engines*. Advertises a first-person giant experimental vehicle, fuel gathering, ammunition crafting, ruined cities and raider camps. | “FPS, giant vehicle, fuel, ruins” is taken. Use the recovered street, the manual sample and the automatic broadside in one continuous view. |
| [Wanderburg](https://store.steampowered.com/app/3624140/Wanderburg/) and [Municipal Darwinism](https://mccreery.itch.io/municipal-darwinism) | Wheeled castles consume settlements and evolve weapons in the former. Mobile houses prey on smaller ones for parts and balance tracks against fuel in the latter. These are thematic neighbors. | Build from abandoned civic works. Let the most valuable moving landmark be a trading partner. No city jaws, eating smaller towns or hunting another player’s home. |
| [URBEXSTAMPEDE](https://coffeeisshade.itch.io/urbexstampede) | A tabletop game explicitly inspired by Reeve. Each player runs a mobile city, builds districts and competes around a common destination. | Even one city per player has precedent. Our joint action is two independent lines supplying a shared physical crossing while remaining playable alone. |

**Mortal Engines check.** [Contemporary reporting on Peter Jackson’s interview](https://www.gamerevolution.com/news/451103-mortal-engines-game-peter-jackson) describes a possible future tie-in contingent on a sequel. A released licensed traction-city video game matching that proposal was **not found in a short search**. The inspired games above are separate works.

**Narrow distinction.** A first-person operator sorting a buried route by caliber, feeding the gun that watches the opening, then driving the freely built sorting city over the cleared ground was **not found in a short search**. That is a useful demonstration to make. It confers no claim of priority.

## 4 | Scores and decision

Five is best in every column. Fun asks whether the job still interests me at the tenth stop. Novelty measures the demonstrated mechanic against the search. Fit covers relocation for stock and fuel, freedom to build, upgradeable solo city, sorting and light pressure. Clarity asks if one demonstration teaches the decision. Feasibility counts the whole change from the current yard, including art. No moving-world proposal earns a five there. Scores are design judgments for the originals, before merging.

| Original | Fun | Novelty | Fit | Clarity | Feasibility | /25 | Main deduction |
|---|---:|---:|---:|---:|---:|---:|---|
| G1 Cut Through | 5 | 5 | 5 | 5 | 3 | 23 | Needs several distinct ways a road can open |
| G2 The Long Comb | 5 | 4 | 5 | 4 | 2 | 20 | Steering competes with deck work |
| G3 Next of Kin | 5 | 3 | 5 | 4 | 2 | 19 | Wreck variety and joints are expensive |
| G4 Last Collection | 4 | 2 | 3 | 4 | 1 | 14 | Second traversal game pulls attention off the city |
| G5 Public Works | 4 | 4 | 4 | 3 | 3 | 18 | Can turn into remote switch management |
| K1 Park and dig | 4 | 2 | 5 | 5 | 4 | 20 | No distinctive decision during the move |
| K2 Never stop | 4 | 3 | 3 | 5 | 2 | 17 | No peace for a solo builder |
| K3 Circle the wagons | 5 | 4 | 4 | 4 | 1 | 18 | Articulation and moving links threaten free placement |
| K4 City of wrecks | 5 | 3 | 5 | 5 | 2 | 20 | Unlimited shapes and a weight trap |
| K5 Mother and camps | 3 | 3 | 2 | 3 | 1 | 12 | Several remote fronts and a home that cannot dig |

### Final five, ranked after merging

| Rank | Direction | The decision at minute 40 | Drop it if… |
|---|---|---|---|
| **1** | **Cut Through** · G1 + K1 | Which bank do I remove, where should I park to cover the opening, and is the saved fuel worth letting that crowd through? | Everyone strips the nearest face and presses Next without looking up. |
| **2** | **Next of Kin** · G3 + K4 | Do I take the tram workshop intact and change the east feed, or dismantle it for the buried tank and leave room for a different wing? | Every town ends up carrying the same parts in the same order. |
| **3** | **The Long Comb** · G2 + K2 | Which curve puts the red seam under the right shoe and keeps the vulnerable tail out of reach? | Players park for every useful action or hold one throttle forever. |
| **4** | **Circle the Wagons** · bounded K3 | Do I fold the wings round the pump, or stretch out to rake the street and leave the rear approach thin? | The closed pose wins at every stop or any fold demands belt repairs. |
| **5** | **Public Works** · G5 | Does my next box keep my gun running or let the tram crossing defend itself while I move to the next district? | A player can make every decision from the switchboard without seeing the street. |

G4 gets one optional balcony recovery at a landmark. K5 gets one retractable intake. Neither gets a second campaign running outside the player’s field of view. Rank four beats five on the strength of a visible, physical choice after bounding the hinges. Two nearly identical salvage proposals do not get two votes.

### One recommendation

**Build Cut Through.** Borrow one *fixed-size* wreck wing from Next of Kin after the crossing works. A city should visibly acquire a past. Keep the other three as alternatives. A player already has a hand weapon, a heavy, a factory and a road to read. Four more full-time jobs will bury the good one.

### The smallest playable test

**One deck, one bend, one blockage, one pump.** Target eight to twelve minutes. Use a 16 × 24 m flat deck, a 20 m wide road with a wider swept turn, a low bank of 1,200 live rounds concealing a service road, a costly open detour and a depot visible from both. Use a single deck root and two plotted paths with stop and resume. No procedural continent, steering simulation, hinged streets, interiors, new models, audio, network session or permanent technology tree. Use the current in-house Blender assets and grey shapes.

1. **Prove movement first.** Put a loaded hopper, a running short belt, one automatic and the operator on the slab. Walk past the gun as the hull turns and brakes. Track a world-fixed painted post. Stop if the feet slide, the muzzle disagrees with its trace, a transfer duplicates or a walker teleports aboard. Correct that before adding the pile.
2. **Give the hands a reason.** Keep the three starters. Issue the current three wall lengths, an independent stand, a matching automatic and 90 issue rounds. Let players arrange them, one hopper and a short belt anywhere valid. File four pans of 30 at the opening spill, separate from the road. One stray pays money. At 120 filed issue a test grab. Put the 1917 on loan at the first 7.62 sample. These are test prices and timings only.
3. **Make a choice visible.** The tank holds two legs. The detour to the pump costs both and passes a starter cache. The buried road costs one and passes a wreck with a salvaged outlet. Spend the spare leg on a side spur to collect it or go straight to the pump. Either route leads to the same depot. Make the first 900 road rounds lower the bank to a firing view and the last 300 open the walking and driving route. A grab taking 10 live rounds/s needs 90 s and 30 s respectively. Seed the first scoop with 7.62. Allow a hand sample and let the player direct it to the heavy. Leave the first gap just wide enough for a diagonal shot. When the sight clears, one pack is visible 40 m beyond the bank. Show the shorter walk to the exposed side step before the final pull. The last bite is the player’s call.
4. **Pay off the decision.** Cross with the gun and belt working. Let the driver look back. If they bypassed, the intact bank must still be there and accessible from behind. Brace at the pump and physically watch the gauge rise. End when the pump is live. In a separate recovery check, start empty, recover without cash and revisit after unloading the cut. Verify the exact remainder and every first-credit flag.
5. **Try to disprove it.** Give five fresh players the same seed. Hope for four to identify a reason to move without prompting, three to anticipate the new attack lane and change a gun, wall or feed before opening, and at least two different useful layouts. Repeat once without walkers and with ample fuel. They should still relocate to reach stock. If nobody does, fix resource reach and what the next site promises. If everyone waits for the machine, change the exposure decision before adding more guns. Verify issue + filed = stored + loaded + credited in transit + fired, by ID, with fresh loads counted separately. No double credit on save, return or reload.

### Five landmarks worth modeling

| What you see over the rail | What you can do there |
|---|---|
| **No. 9 Municipal Baths** · the diving platform sticks out of a brass slope | Expose the shallow end to reach a maintenance tank. Go down the deep end for 7.62 and open a second stairway to the service walk. The depth tiles are an honest cut gauge. |
| **The Late Bus** · a wrecked crawler with a bus depot still bolted across its bow | Lift the dispatch office as a small wing with a second outlet, or remove the roof and reach the reserve drum below. The old route blind becomes the outlet’s destination sign. |
| **County Line** · another working crawler with one white lamp and a numbered transfer arm | Meet at a siding. Exchange one sealed lot for traction fuel or a survey of the next pass. In solo its operator stays inside. In multiplayer a real player can offer a trade. An ordinary depot always remains reachable. |
| **Six Ways** · half a motorway interchange hanging above the old freight line | Scrape one ramp for a high gun view, or clear a lane underneath to cut a leg off the journey. The piers split the approaching crowd. |
| **Returns Department** · a leaning tower with an enormous inbound arrow | Follow the exposed tracks to recover the central power connection. Clear the points and reverse the sign. The arrow now points back along your route. |

### Energy that changes the job

Each discovery permanently enables a retrofit. Discoveries can be made at equivalent sites along different routes. Sorting earns the handling upgrades, kills fund extra weapons and convenience, salvage supplies physical parts. No repeated research payment, random key drop or inventory of four incompatible fuels. A starter route remains valid after every retrofit.

| Region | Source recovered | What the player can do differently | What remains visible |
|---|---|---|---|
| **Shore** | Depot diesel and a separate service generator | Drive between spills, hand-file the opening pan, automate the first tray and lift a braced grab. Start with small arms. | Oily track shoes, enamel gauges, a bucket hung off a bent rail |
| **Drifts** | Regenerative tram motors and flywheel storage | Bank a braking cycle for a rapid head swing, turn a second deck winch and tow the first salvaged wing. 7.62 brings the 1917, then air cooling. | Tram wheels behind a perforated guard, the 1917 water can on its hook |
| **Deeps** | Substation capacitor banks and traction batteries | Make a short quiet approach on stored charge or spend it on twin drags. Choose less approach heat or faster exposure. Heavy .50 and separate 40 mm automatics become practical. | Cracked ceramic insulators, patched copper bus bars, faded transit authority numbers |
| **Inner works** | Sealed high-density freight power unit | Sustain the bucket wheel and rolling extraction together. Lift an entire obstruction in one pass. Rotary .50 follows the heavy .50. | A clean replacement core inside an ugly welded cradle with the old manual lever |
| **Centre** | Receiving array’s induction supply | Fit a rail conversion after a real rail sample, drive on powered freight lanes and energize the outbound line. Stored energy buys off-line shortcuts. The terminal works without buying a gun. | One narrow cold indicator and the same chipped steel, sight rail and bucket |

**Art direction.** In `Saved/Shots2/st3/shot_03.png` the handrail and repeating unstaffed guns already read as a street. Keep that long view, break the straight edge once with a salvaged office, and let a stationary water tower pass the gap. In `shot_04.png` the red slug bed reads faster than its label. Use short red seams among tarnished cases, black grit, ruined pallets and wet concrete. In `shot_09.png` the distant crowd fills the horizon. Save that density for earned strength and leave the opening horizon empty enough to pick a destination. Replace the global 20,000 counter with the current physical job and a distance-to-fuel mark. Keep the held weapon’s single-caliber readout. Build new pieces in our own Blender kit, starting with one track truck, one service step, one deployable shoe, one civic slab and one reversible freight sign. No asset purchases.

### The owner’s story, in four pieces of evidence

1. **Shore.** A world disarmed its population and shipped the ammunition away. The world underneath the shipment had never agreed to receive it. The first torn form says **RECIPIENT SIGNATURE**. The box is empty.
2. **Drifts.** Older local streets disappear beneath successive deliveries. Later a bioweapon went off and the dead started walking. The freight records show a disputed box number. The survivors never got a useful answer. A handwritten correction on the evacuation map changes **ASSEMBLY POINT** to **ASSEMBLY POINT, CURRENT POSITION**.
3. **Deeps.** The surviving population put workshops, houses and whole streets on recovery rigs. An abandoned town still has the route board of a school bus. A working town pulls alongside yours, swaps a drum and goes its own way. Its destination board reads **ELSEWHERE**.
4. **Centre.** The receiving office kept accepting shipments automatically long after the staff died. The operator closes the inbound docket and opens the first outbound route for the scattered crawlers. The little freight car carries spare traction parts back to the shore. The printer finally produces a reply to the original delivery. **UNABLE TO ACCEPT. PREMISES HAVE MOVED.**

Leave the outbreak’s precise cause open for the owner. Leave the last image on the moving city and the first empty strip of road.

