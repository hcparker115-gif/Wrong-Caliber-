# Milestone 6, The splice: code plan (Claude, 2026-12-29)
Art contract: HULL02-KIT.md. This is how the running ship becomes Hull 02 without losing anything the player built.

## Numbers go runtime
`Ship::` constants that differ become inline variables set by `Ship::Fit(bool bBig)`, called from Setup (false) and from the splice (true): HouseX, DepotX, PadX, RingX, RingY, HatchX, BayBack, BogieX list, BogieY, half length, half width, stern X, bow X, shoe X. `kChassis` gets a second row (1800, 1000, 420); `Body()` picks the row.
Literal numbers found in the survey that must follow: CityCrawler stair/ramp/gate/lamp/plough mounts at -1200 and -948, the wall-hit point at 1200, kIntake (+600 X), spoil range -2200..-1250, stairs keep-clear -1150; CityMobs deck grid (50 cm cells from -1200/-800, DX by DY), climb points -1230, +-862, clamp -1050..850; CityLine grid origin -1200/-750 and Outlet(50, +-300); CityOrders DockX, BoardX; tub centres 1159/759; Down positions; the tests.
`FCityLine` arrays are sized for the big grid from the start (36 x 19), NX and NY become variables.

## Cut and move
The cut is at X = -400, between the depot group and the stern group, not at 0: depot, bench and house belong to the bow half.
- Things: X > -400 moves +600, otherwise -600. Guns on the side walks also move outward 200, tub guns to the new tub centres.
- Belts: same shift by whole cells. A belt that crossed the cut is filled with 12 straight cells. A belt that ran into the ring at Y +-500 gets 2 straight cells more. The filled cells are free. The edge ring is laid again at the new size, its rounds go back to the bins.
- Player: moved with the half they stand on.

## Refit order
"More ship": 4,000 each of 5.56, 9mm and slugs, 1,500 7.62, 3 fuel drums, in two loads. Opens when the bearing lines have crossed. Ship has to be parked and stays parked while the work runs, scaffold up both sides, four big skiffs bring three sections. Work is loud: the biggest horde of the act comes, and the guns still work. When it is done the ship drives off under its own noise.

## Room to drive
Half diagonal of Hull 02 is about 2,060, clear street half width about 2,750, so it can turn on the main street, but car wrecks at +-1,900 are in the way. Hull 02 drives over car wrecks and flattens them. Buildings still stop it.
Second map, the next ring, is reached by driving out under the overpass in the east: wider boulevards, deeper ammunition, more 7.62.

## Test `-wcsplice`
Lay belts across the cut and into the ring, stand guns, splice, then check: nothing lost, nothing overlaps, belts still deliver to ring and guns, walk bow to stern, garage out and in, zombies climb at the new edges, turn 360 on the main street, car wreck flattened, no block hit.
