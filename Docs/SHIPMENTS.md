# Shipments: how the ship advances (2026-12-29)

User, word for word: "size upgrades come in order but all the others should be like in satisfactory how you load up the ship to advance tech."

**User's decisions:** size upgrades (6 The splice, 11 Outriggers, 16 Something from the middle) come in a fixed order. Every other phase is unlocked by loading a ship with goods, Satisfactory style, in the player's own order.

**Go-ahead (user, 2026-12-29):** "yes that gets added into the plan ... go ahead update it all and start the next phase". Building phases 1 to 5 has started. A packaged demo goes out at every milestone.

The rest is Claude's proposal, built on that go-ahead and open to change after each demo.

## Autopilot, earned through shipments (in the plan, approved)
The wheel works from the first minute. The autopilot starts simple and gets better with orders:
| Step | What it does |
|---|---|
| Start | Follows the beacons, stops at trouble |
| Order: Second opinion | Steers round buildings by itself |
| Order: Taste | Slows down over good ammunition, hurries over junk |

Driving by hand is always slightly faster than any autopilot.

## Two kinds of shipment
- **Orders** unlock one part each. Any open order in the current act can be chosen first. Loading several at once is allowed.
- **Refits** are the size upgrades. One per act, large, always on the board, and the only way into the next act. Phase 20 is the last refit.

## Loading
1. Pick an order at the board beside the courier pad.
2. The dock shows a crate per item, each with its own counter. A crate only takes its own caliber or part.
3. Fill by bucket at first. Later run a belt branch from a picker straight into the crate.
4. When every crate is full the lever lights. Pull it, and the skiff leaves with the goods.
5. It comes back with the new part in a crate, and the part bolts on where it belongs.

Goods stay loaded between sessions and can always be topped up. Nothing is lost when the ship is attacked.

## What each currency is for
- **Goods** unlock NEW technology.
- **Cash** (kills, and surplus sold in bulk to the courier) buys MORE of what is unlocked: guns, pickers, belts, armour.
- **XP** (sorting): open question. Could rank up speed and strength of owned parts, or be dropped.

## Why it suits this game
An order for 1,000 clean 7.62 is a test of the sorting line. Later orders want things the line cannot supply yet, so each one asks for a change to the machine.
The refit launch is loud. It draws the biggest crowd of the act, so the shipment is also the act's finale.

## Act 1 starting numbers (guesses, to tune by playing)
| Order | Load |
|---|---|
| 2 The first line | 400 of the chosen caliber, by hand |
| 3 Full circle | 1,000 each of two calibers |
| 4 Back in business | 800 slugs, 2 crates of parts |
| 5 Corner office | 600 of 7.62, 1 crate of parts |
| **Refit 6 The splice** | 4,000 each 5.56, 9 mm and slug, 1,500 of 7.62, 3 fuel drums |

Each order must work alone: corner tubs are hand fed until an edge belt reaches them.
Acts 2 to 4 add salvage from the crane, then assembled parts from the manufactory, then material from the inner ring.

## Built in milestone 4 (2026-12-29)
Dock at (-740,-250) inside the ring, port side, board behind it. Code: City/CityOrders. Orders open now: The first line (400 of your caliber), Full circle (1,000 + 1,000), Back in business (800 slugs, 2 crates of parts), Second opinion (600 9mm, 600 5.56), Taste (900 5.56, 900 slugs, after Second opinion). A shipment takes about a minute there and back. Corner office and the refit are milestone 5.
Autopilot: Second opinion plans round buildings on a 4 m grid (worst plan 4 ms). In a test of 125 beacons that used to be blocked, 23 became reachable; most of the others stand inside buildings.

## Built in milestone 5 (2026-12-29)
Corner office: 600 7.62 and one parts crate. Reward: four corner tubs, rails with gaps for them, four guns under the rim, one more water-cooled gun.
- Tubs: a water-cooled gun placed within 230 of a corner snaps into it and stands 116 higher (`Lift`). Anything that picks or draws a thing by height must add `Lift`.
- Guns under the rim (`Under`): load 40 rounds of 7.62 at a time straight from the bins, only see zombies below deck level on their own side.
- Marked rounds: one turns up on the bench as sorting goes on. Reading it gives a bearing from where the ship stands; two readings from places at least 50 m apart cross, which points at Hull 02.
- Test: `-wccorner`, 8 checks, now part of Tools/milestone.sh.

## Built in milestone 6 (2026-12-29)
More ship, in two loads: 4,000 5.56 + 4,000 9mm + 1,500 7.62, then 4,000 slugs + one parts crate (the three fuel drums of the first plan were dropped: they would have emptied the tank). Opens when bearings have crossed and Full circle, Back in business and Corner office are done.
- The courier no longer sells rounds the open order still needs.
- Opening the second box starts the works (`BeginWorks`, 44 s). It refuses without room: 37 x 27 m clear of buildings.
- `Ship::Fit` sets all sizes, `Ship::Moved` says where any spot on the old deck went. Use both, never write 1200 or 800 again.
- `-wcfrom=6` starts with everything earned and the last order loaded. Test: `-wcsplice`, 13 checks.

## Built in milestone 7 (2026-12-29)
Bigger mouth: 2,000 5.56, 2,000 9mm, 1,500 7.62, after Hull 02. Third scoop on the centre line (`Mouthful`), its belt under the control house (`TrunkLine[2]`), side ploughs that drop the spoil 2.3 m further out, tray 4,800, faster bite, sorter half as fast again. `-wcfrom=7` starts there; test `-wcfrom=7 -wcskip`, 6 checks.

## Stutters (2026-12-29)
The 0.4 s freezes in the test logs came from saving screenshots (-wcpics), not from the game. The full packaged tour without them never went over 64 ms after start-up while sharing the card with another copy. Judge frame times only from runs without -wcpics.

## The edge lane is yours, and the railing is real (milestone 7)
- Edge belt is its own kit item. [X] lifts a metre, [Shift + X] the whole run, and it can be laid anywhere on deck, bends both ways. A gun on the outer walk feeds from any edge belt straight in line within about three metres. Ten more metres cost $90. Once it has been touched, rewards hand over loose pieces instead of relaying the ring, and the splice stretches whatever is there.
- The railing, stair handrails, hatch guard and corner tubs now stop the player; the ways off are the stairs, the pad and the garage. The gap amidships has a barrier. Tops of things hold you up. Checks: -wclane (8), -wcfence (7).

## Ladders instead of stairs
- Three folding ladders (BW_Ladder_Top, _Mid, _Low; Art/Blender/bw_kit_j.py): stern at Y +446, and amidships on both sides at X 0. [E] at the top or at the foot drops one and climbs it; [W]/[S] turn round, [Space] lets go. Nobody on it, it folds up out of reach. The bars across each gap swing with it.
- Zombies can no longer walk aboard at the stern. They climb the hull sides. The middle guns under the rim on the long hull moved to X 190 to clear the side ladders.

## Second lane (milestone 8)
- Order SECOND LANE, after BIGGER MOUTH: 3,000 5.56, 2,500 slug, 2,000 7.62. Every edge belt, laid or loose, becomes two lanes (BW2_Edge2). Calibers that a gun on the rail is asking for take turns between the lanes and stay in them; a third shares. Room per gun is unchanged, the ceiling doubles to 108 handfuls.
- Left bends use the right-bend art through a mirrored component. Each lane has its own true length round a bend.
- Bucket lifts (BW2_Lift) appear by themselves between a corner tub's old gun and the nearest edge belt, within 4.6 m, and feed it 7.62. No belt near, no lift.
- Checks: -wctwin (8), -wcfrom=8 -wcskip (6). Skip-ahead start: -wcfrom=8.

## Savings account (milestone 9)
- Order SAVINGS ACCOUNT, after SECOND LANE: 4,000 9mm, 3,000 slug, 2,500 7.62. Gives two silos, 20 m of belt and the big pad. More silos cost $900.
- A silo holds 12,000 of one caliber. Fill it by ending a belt against it or by bucket. [E] opens the chute onto the belt square two metres in front of it. [T] marks it for the next courier. It tops its bin up when that falls under 250. The wrong caliber is swept to the bins after four seconds.
- The big pad brings bulk rates, 15% more for everything sold.
- Fixed: the courier's loading ignored what the order on the board still needed.
- Checks: -wcsilo (7), -wcfrom=9 -wcskip (6).

## Finders, keepers (milestone 10)
- Order FINDERS, KEEPERS, after SAVINGS ACCOUNT: 4,000 5.56, 3,000 9mm, 3,000 7.62. Code in CityCrane; art BW2_Crane_* (bw_kit_i, bw_kit_k) and FK_* (Docs/FINDERS-KIT.md).
- Controls are on the second leg from the stern, both sides. [WASD] travel relative to the view, [Space] up, [Left mouse] or [C] down, [Q R] turn the load, [E] hook on, set down or let go, [X] leave. The ship waits while the crane is manned or out.
- It jacks up 4 m on its legs, clears a silo, and slides a boom 8 m over either side. A metre of rail folds away to let the ropes past, only with the hook all the way up. Joints sit so a gap opens halfway between two legs, which is where a wide load fits. Long loads have to be turned end on.
- Unmanned it reels in, comes inboard and folds down, unless a silo stands where it would have to lie. Then it stays up.
- Dropped or swung loads kill. Three small buildings: newsagent's (everything sells for 10% more), gunsmith's (turrets within 9 m fire 25% faster), signal cabin (turrets see 20% further). Wrecks break up on deck for parts, armour panels and money. They can be lifted again and moved; build mode leaves them alone.
- Checks: -wccrane, -wcfrom=10 -wcskip. Skip-ahead start: -wcfrom=10, with two shops and a car beside the ship.

## Milestone 11: Outriggers and the Boulevard
- Orders OUTRIGGERS 1 OF 2 and 2 OF 2 after FINDERS, KEEPERS. `Ship::Tier` 0, 1, 2. `Ship::Fit(tier)` sets the numbers, `Ship::Moved()` says where a spot on the old deck went. Belt grid 48 x 31, the same everywhere.
- The third hull is not cut: X above 100 goes 600 forward, below -1150 goes 600 back, the old outer walk goes 600 out. Belts are filled in, a belt that would run into a crane leg is led round it (`FCityLine::Skirt`).
- Twelve plots. A shop set down within 70 cm of a plot centre snaps to it and works half as hard again.
- Mesh names carry `SM_`. Comparing without it meant no old hull was ever removed before 38dd9f6. `AWCCity::Pieces()` counts parts by name for the tests.
- Tests: `-wcwide`, `-wcfrom=11 -wcskip`, and `-wcfence` now covers all three hulls.
- **The Boulevard.** With outriggers, driving under the east overpass (ship centre past X 28000) fades to a new district. `AWCField::Town` is 0 or 1. The same 400 x 200 m field is refilled, everything in `AWCCityWorld` except sky and horizon is rebuilt, and whatever is on board stays (`Leave`, `Build`, `AWCCity::Enter`, `AWCCityMode::Cross`). Bearings shift with it, so the lines still meet at the source.
- Road 80 m, ammunition about twice as deep with heavier layers nearer the top, two barricades, more visitors. Shops not taken from the first street turn up again here, so nothing is lost by leaving early. One way for now.
- Chemist heals while aboard, Welder mends panels, Pawnbroker pays more per kill. Plots add half as much again.
- Tests: `-wctown`, `-wcfrom=12 -wcskip`.

## M12: Four of a kind, and the neighbours (phase 12)

- Orders `Quad` FOUR OF A KIND and `Twin` LARGE CHANGE bring the two gun stations. They stand on bolt-down plots only, are fed by a belt that ends at any side (GS_Chute bridges the gap), and cannot aim below -8 degrees, so close work stays with the small turrets.
- `City/CityRigs`: exactly two rigs per district, from the Boulevard on.
  - Guild rig (HONEST WEIGHT) parks at (8900, 2950). Look at it from the deck within 15 m with the ship stopped: E deals, T shows the next offer. Payment can be made in instalments; silos count; while parked alongside the courier leaves what the guild wants in the bins. Offers: parts, fuel, a bearing, cash, a letter of safe passage.
  - Pirate rig (FREE DELIVERY) waits past the second barricade. It asks a toll (a quarter of your largest stock, at least 800, 45 s to answer). Pay (hold E), refuse (T), show the letter, or shoot first. HP 14000; shells 40 to the control house; armour panels in the line of fire take the shell; a turret that is hit stops for 6 s.
  - Beaten: $1,800, 900 XP, a wreck you can drive over, three crates and a drum on the road. Lost (breaker trips): they take a fifth of the bins and leave, and may be back after four minutes.
  - Rigs move out of the ship's way, and the ship waits for them without dropping its route.
- `-wcfrom=13`: Boulevard with both stations in the kit, and the pirates in the first stretch. `-wcrigs`, `-wcguns`: checks.

## M13: A room with a view (phase 13)

- Order `View` A ROOM WITH A VIEW, after LARGE CHANGE: 6,000 7.62, 3,000 .50, 2 parts. Code in CityTower, art BT_* (Docs/BRIDGE13-KIT.md). Third hull only.
- Opening the box calls four lifts, about 40 s. The control house goes back to the middle of the bow by itself; a silo or station under the gallery, or anything on the ladder's foot, has to be moved first and the toast says which. Afterwards the house is fixed and nothing above 2.95 m fits under the gallery.
- Folding ladder behind the house, [E] at the foot or the top. Gallery rails are solid (`FCityTower::Stops`). Zombies ignore whoever is up there and go for the house.
- From the gallery [E] takes the wheel. The inside view is now from the wheelhouse.
- Eight beacons, 240 m reach, map up to 120 m high. Turrets see a tenth further.
- Lookout: on the gallery, at the wheel and on the map, tags name shops, fuel, parts, the pump, the rigs and the three deepest heaps. He also shouts when 25 or more are coming from one side, and once about the pirates.
- The Boulevard checkpoint (R2_Gate_Piers, _Leaf_L, _Leaf_R) opens for a ship with a tower and closes behind it.
- Walking moves in 18 cm steps, so a slow frame cannot carry anyone through a rail.
- Tests: `-wctower` with `-wcfrom=14`. Skip-ahead start: `-wcfrom=14`, tower order loaded.

## M14: Some assembly required (phase 14)

- Order `Works` SOME ASSEMBLY REQUIRED, after A ROOM WITH A VIEW: 8,000 7.62, 4,000 .50, 3 parts. Code in CityWorks.cpp, art WK_* (Docs/WORKS14-KIT.md). More of either building from requisitions afterwards ($6,000, $4,500).
- Press hall: stands lengthways across two neighbouring plots. End a belt one square short of the IN mouth. It takes any caliber and junk, keeps three quarters of the value, and presses it into one caliber. Left alone it makes whatever is shortest, counting what the open order still wants; [E] fixes one caliber, [T] lets it decide again. Rounds that are already right go straight through. Out by belt, or into the bins when there is no belt.
- Assembly shop: one plot. [1] caliber, [2] barrel, [3] trigger, [4] muzzle, [E] build: one crate of parts and cash, 14 s. Triggers and muzzles have to have been brought home once. Take the gun, then place it with [B] like any other. Short barrel: a quarter less reach, 40% faster. Long barrel: a third more reach, 30% harder, a fifth slower. A gun with a special barrel packs away in one piece. This is the only source of the small 40 mm turret.
- The third belt lane from the plan is not in.
- Tests: `-wcworks` with `-wcfrom=15`. Skip-ahead start: `-wcfrom=15`, tower standing, order loaded.

## M15: Upstairs (phase 15)

- Order `Upstairs` UPSTAIRS, after SOME ASSEMBLY REQUIRED: 5,000 .50, 1,500 40mm, 3 parts. Code in CityUpstairs (`Attic`) and CityTrain (`Train`), art UP_* (Docs/UPSTAIRS15-KIT.md). Third hull with the bridge only.
- Opening the box calls eight skiffs, about 40 s. Guns where the gallery's legs or ladder feet land are packed into the kit. The gallery stands over the edge belt, 3.3 m up, both sides, with 32 gun seats and eight folding ladders.
- Only small turrets go up there. Go up, [B], aim at a seat. [X] packs one away. They live in `AWCCity::Upper`, not in `Things`.
- Four bucket lifts dig from the edge belt under them and fill the troughs. Without an edge belt under a lift, that lift carries nothing.
- Breakwater Row: lamps, bunting, benches, planters, a sign and a post box along the plots. They step aside for anything built there and come back afterwards. A bolted shop pays $0.28 a second into the post box, which holds $400.
- The 4:15: a small train on the stern shelf. [E] at the lever sends it. It fetches up to three things within 140 m (drums, crates, and wrecks it cuts into a crate of parts), and comes back by itself. The ship must be standing still to send it. The ship may drive on; the train follows and is hoisted once the ship is slow enough. If it gets stuck for 14 s it is winched home.
- Zombies ignore whoever is upstairs.
- Tests: `-wcup` with `-wcfrom=16`. Skip-ahead start: `-wcfrom=16`, works built, order loaded.
