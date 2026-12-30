# The second district: "The Boulevard" (Claude, 2026-12-30)

Reached by driving the ship out under the east overpass once it has outriggers. Same world, richer part of town, worse luck. The first street was where people lived. This is where they shopped, stayed in hotels and were moved on by the police. Wider road (clear width 80 m), deeper ammunition, heavier calibers near the bottom, taller fronts.
Style: Straight Face. Grubby realism, dry humour in the signs, nothing cartoonish. It must sit next to the present Ruin_A/B/C, Baths, Overpass, FK_Kiosk and read as the same city. Look at Art/Renders of those first, and at Docs/FINDERS-KIT.md for how the small shops are made.
UE cm, pivot ground centre, front faces +X for buildings as in the current ruins (check their files), unit scale, up to 4 material slots, 2k maps, reuse maps where sensible, same FBX route and round trip check as earlier kits.

## Batch A: the street (needed first)
| Name | Size about (X depth, Y front, Z) | What |
|---|---|---|
| R2_Hotel | 1600 x 3200 x 2600 | Grand hotel, revolving door jammed with cartridges to the first floor, half its letters missing. Six to eight storeys, bitten open on one corner |
| R2_Store | 1800 x 3000 x 1700 | Department store with big display windows, mannequins still posed, a sale banner |
| R2_Bank | 1500 x 2200 x 1500 | Columns, vault door visible through a hole, "closed for lunch" |
| R2_Cinema | 1500 x 2000 x 1300 | Marquee with a half spelled title |
| R2_Gate | spans 5,600 clear across the road, 1100 clear height | Checkpoint arch at the district border, booth each side, DISTRICT 2 and a pointless height limit sign |
| R2_Tram | 1450 x 260 x 330 | Tram on its side or off its rails; too heavy for the crane, the ship pushes past it. Solid box |
| R2_Lamp | 60 x 60 x 720 | Boulevard lamp, ornate, bent. Repeated 30 times, under 1,500 triangles |
Buildings are seen from the deck at 40 m and from the ground: silhouettes and window depth first, detail at ground floor. 12k to 25k triangles each, no interiors beyond what holes show. Give the solid box for each (centre, half size, height), and keep everything outside it above 900 high.

## Batch B: three more shops to steal
Same contract as FK_Kiosk/FK_Gunsmith/FK_Signal: body inside 300 x 400, height 285, four lifting eyes at (+-90, +-110, 273), slab base, a `_Lens` mesh for the lit parts, looks right from above and from all four sides.
- `FK_Chemist` heals whoever is on deck. Green cross, one bottle left in the window.
- `FK_Welder` slowly repairs armour panels. Roller shutter, gas bottles, sign says "NO JOB TOO SMALL" with the NO larger than the rest.
- `FK_Pawn` pays more for every kill. Three balls, one missing. The window is full of wedding rings and one zombie tooth.

## Work rules
Write only under Art/ and this file. Not Source/, Content/, Tools/. No Unreal, no game, no compile, no downloads, nothing bought, no commits, no deletions, no sound. One background Blender at a time, never touch an open Blender window. Look at your renders critically and refine before READY. Batch A order: Gate, Hotel, Store, Lamp, Tram, Bank, Cinema, so code can start early. Write READY lines with bounds, solid boxes and triangle counts under Changes as each one is finished.

## Changes
