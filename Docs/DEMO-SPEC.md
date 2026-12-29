# Wrong Caliber: demo spec (Unreal, solo, style 3 "Straight Face")

Supersedes BRIEF.md where they differ. The browser prototype is a rules reference only.

## The demo in one line
Twenty to thirty minutes: 10,000 zombies, 100,000 rounds, three pile layers, one wall. Ends with the first
piece of future tech and a door marked "Level 4: Authorized Personnel".

## The loop
Dig -> sort -> stockpile -> belt to guns -> kills pay money -> money buys machines -> machines sort more ->
sorting earns XP -> XP unlocks what money can buy -> dig deeper.

- **Money** comes only from kills (plus small scrap sales).
- **XP** comes only from rounds arriving in the CORRECT stockpile. Bigger calibers are worth more.
- XP unlocks, money buys. Neither alone is enough, so the player keeps moving between both halves.

## Pile layers
| Layer | Opens at | Rounds found | XP each | Unlocks |
|---|---|---|---|---|
| 1. Surface | start | 5.56, 9mm, junk | 1 | Riflemen, SMG guards, hopper, belt, sorter |
| 2. Packed | 25% of layer 1 dug | 12 gauge, 7.62 | 3 | Shotgun post, machine gun nest, your turret |
| 3. Deep | 25% of layer 2 dug | .50 cal, 40mm | 8 | Heavy gun, grenade launcher, steel wall |
| Demo finale | layer 3 crate | one case of rail slugs | 100 | A single railgun, for the last surge |

Full game continues: 20mm and 30mm, 120mm, missiles, then rail slugs, energy cells and plasma.

## Stockpiles
One physical bay per caliber. The heap grows and shrinks with the real count. Belts and carriers draw from bays.
A bay never accepts the wrong round: the sorter rejects it to the return chute. A gun fed by hand with the wrong
round jams; hit it with a wrench.

## Hard visual rule
A weapon only ever shows its own ammunition: belts, magazines, feed trays, casings and tracers. Mixed ammo appears
only between the pile and the sorter. The player's turret uses one selected caliber; switching visibly swaps the feed.
Enforced in data: visuals read from the weapon's ammo definition, never set by hand.

## Defenders
Riflemen (start with 2) -> SMG guards -> shotgun post -> machine gun nest -> heavy gun -> grenade launcher -> railgun.
Each has three visible upgrade tiers. Defenses: sandbags -> concrete -> steel, plus wire, lights, repair crew.

## Pressure, kept gentle
One endless horde with a counter that never resets. A trickle always arrives. Every 3 to 4 minutes a surge builds,
announced a minute ahead by the PA and a siren.
A breach costs outer defenses and 10% of cash on hand, then the horde falls back. Never lost: XP, unlocks, stockpiles.
Riflemen always keep a small emergency reserve, so no state is unwinnable.

## Horde
Demo target: 1,500 active and several thousand distant at 60 fps, 1440p, on an RTX 5070 Ti.
Near: full skeletal characters. Middle: baked vertex animation. Far: impostors.

## Built so co-op can be added
- All rules run in one authoritative simulation owned by the game mode; screens and effects only read state.
- Players send requests ("place belt here"), never change state directly.
- Money, XP, stockpiles and upgrades belong to the team, not the player.
- State is compact counts and events, not thousands of replicated bullets.
- No code may assume there is exactly one player.

## Humor
Deadpan public address captions. Recorded or synthetic voice is off by default.

## Order of work
1. Greybox: dig, sort, stockpile, feed, shoot, earn, unlock. Prove it is fun.
2. Horde performance test at target counts.
3. One finished corner at full style 3 quality, as the look to match.
4. Dress the rest, sound, options menu, packaged demo.

## Needs the user's OK
Any paid asset. Characters and animation are the most likely purchase.
