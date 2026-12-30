# The country (demos 18 to 21)

Decided 2026-12-30. 16 x 16 km, no loading screens, always loaded around whoever is there. The source glows in the middle. Edge to middle takes hours.

## Measures
World units are cm. The country runs X -61,250 .. 1,538,750 and Y -800,000 .. 800,000. The source stands at X 738,750, Y 0.
The first street keeps its place at the western edge (X -6,000 .. 34,000, Y -10,000 .. 10,000). East is inward.
Ground cell 1 m. Tile 25 m (25 x 25 cells). 640 x 640 tiles, one pointer each. A tile that nobody has touched is worked out from the seed and thrown away when everyone has left. A tile somebody has dug is kept and saved (about 2.5 KB).

| Ring | Distance from the source | Character | Depth of ammunition | Mixture |
|---|---|---|---|---|
| 1 Outskirts | 8 to 6 km | streets, small towns, fields | 0.4 to 2.5 m | pistol, rifle, shells |
| 2 Industry | 6 to 4 km | rail yard, flooded port, mall | 1 to 4 m | more 7.62, first .50 |
| 3 Military | 4 to 2 km | airfield, depot, dam, bunkers | 2 to 6 m | .50, 20 mm |
| 4 The glow | under 2 km | what the source did to everything | 3 to 9 m | heavy, and strange |

## Rules for the code
- Anything may have several ships, several players and several trucks. New code takes the ship or the player it works for as an argument. No new use of `Ship::` or `GM->City` outside the ship's own files.
- Nothing may ask how big the field is. Ask whether a tile is loaded (`Field->In`), or work in a window round something.
- Anchors keep tiles loaded: every player 250 m, every ship 250 m, the drone 200 m.
- Small random things come from the seed and the tile number, so that every machine builds the same country.
- Budget per frame for loading: 1.5 ms. Never a hitch over 8 ms from a tile.

## What happens where the player is
The danger follows the PLAYER. Hordes, ambushes and rare rigs are placed round the player, ahead of where they are going.
Away from the ship, the ship gets small encounters only: a handful of visitors now and then, which two guns can handle. A radio line tells the player. It is never lost while they are out.

## Player gear
Slots: head, body, hands, back, boots, belt, two hand guns. Found in buildings, bought from guilds, or made at the bench. Every piece changes one thing a player can feel (carry more, wade deeper ammunition, fewer bites, quieter steps, longer light). Outfits are looks on top and never change numbers.

## Truck (demo 19; a plain one in 18)
Frame, cab, engine, wheels or tracks, bed, scoop, gun mount, lamp bar, paint. Everything clips to sockets on the frame.

## Drone ship
A small skiff the player flies from a chair or a hand set. Three jobs, by what is slung under it: a cargo grab for loot and crates, a survey head that marks things on the map, an ammunition crate that tops up the truck, the player's guns or a deck gun. Limited by battery and weight. Can be shot at and lost cheaply, never permanently.

## Fuel
A tank today lasts 300 m. New: a full tank carries the ship about 1.5 km at the start and 6 km fully upgraded. Fuel comes from pumps, drums brought by truck and later the core.

## Demos
18 open country, plain truck, fuel, map, drone ship first flight. 19 designed truck, player gear. 20 rail yard, port, mall, loot-only upgrades, narrow places. 21 airfield, depot, dam, outposts, storms, migrating hordes, rare rigs.
