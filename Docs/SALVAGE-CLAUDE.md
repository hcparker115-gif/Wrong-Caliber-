# Salvage, gun families, own vehicles, crews (Claude, 2026-12-30)

The user, word for word: "i think ammo should work as is, but allow the player to spec into particular variants so it gives reason to take appart and craft the one they need most, i think if we do this then each branch of fire arm needs to be expanded and worked on so no more one gun style per turret now we upgrade and build into more advanced versions the scrap adds to this allowing a player to design his own weapons and modify them indefinitely i don't care how many models we need for it i just want a game that is everything i want so far. i also want to be able to let the player design a cart or truck themselves designed to be a way for the player to get into the smaller harder to reach areas the big city cant, also multiplayer i think would work better with groups on one vessel think kind of like sea of thieves but with expanded crews or clans."

## Fixed
- Loose ammo stays usable as found, ground stays mixed, ammo stays the main thing in the pile, deeper is heavier. A weapon shows only its own ammo.
- No soldiers, no purchased art, dry humour, grubby realism, ends in future tech. Zombies stay the main enemy.

## Proposals, open to argument
- **Salvage:** scrap steel, copper, electronics, chemicals. Breaking rounds down gives brass, lead, powder. Starts after Hull 02.
- **Variants:** a caliber stays one caliber on the belt; a variant is a mark on it (armour piercing, hollow point, tracer/incendiary, subsonic, overpressure). Must be tellable apart at belt distance by tip colour.
- **Spec:** points from sorted XP. A choice of direction, not a lock.
- **Gun families:** every caliber gets a tree of real, different looking guns (three branches, several marks each), not one gun with better numbers.
- **Own weapons:** a frame with sockets: receiver, barrel, feed, muzzle, sight, mount, cooling, trigger. "Indefinitely" means parts can be re-made at higher quality without end, with falling returns.
- **Own vehicle:** chassis, wheels or tracks, engine, bed, tool, small mount. Size and weight decide which alleys it fits. Garage door sets the largest size.
- **Crews:** one ship, many hands, stations anyone can take, one shared stock. Clans own a ship together. The save belongs to the ship, not to a player.

## What it means for the code
- Today everything lives in single-player objects. New systems keep their state as plain data with a stable id, change it only through commands (who, what, where), and never ask "the player", always "this player". That is what makes crews possible later without starting over.
- Things to prove early with two players: standing on a moving ship, belts, the ammunition ground.
