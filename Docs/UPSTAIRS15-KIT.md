# M15 kit: Upstairs (brief from Claude, 2026-12-30)

Phase 15 of Docs/BREAKWATER-20.md, on the third hull (HalfL 2400, HalfW 1600, deck Z 420). Three things: a second gun gallery above the outer walk, a street made of the shops people have salvaged, and a little salvage train that hangs on the stern and goes out for scrap. Same grubby realism, green, ochre, bare steel, dry signs. NO stairs anywhere: folding ladders only, and every fence you draw will be made solid.

Units UE cm, +X forward, +Y starboard, heights above the DECK unless noted. Where things are today: outer rail at Y +-1600, small guns at Y +-1535 (42 half, 190 high, they fire outward over the rail), edge belt centre Y +-1300, crane legs Y +-757, plots Y +-1000 (410 square, 500 apart, X -1550 to 950), side ladders amidships at X 0 (check BW3_Rails for the gate), corner tubs at the four corners with radius about 230, guns under the rim at X +-650 and others. Read BW3_Rails, BW2 bucket lift parts, BT_Tower gallery and the station exports for the real sections before you start.

| Name | Pivot | What it is | Max tris |
|---|---|---|---|
| UP_Gallery | section centre, deck, at Y 1500 (starboard, front is +Y) | One 900 long, 190 wide section of upper gun gallery, floor top at 330, clear height below at least 300. Posts on the inner line and at the rail, nothing between that blocks a man walking along the outer walk, or the guns below from firing outward between -20 and +20 degrees pitch: keep posts at the section ends and wide apart. Open at both ends so sections join. Four round gun seats at X -337.5, -112.5, 112.5, 337.5. Same part is turned 180 for port | 9k |
| UP_Gallery_Rail | same | Rails for a section: outer rail low enough (floor + 95) for guns with their eye at floor + 185 to fire over, inner rail with a 100 wide gap for the ladder at X 0 | 4k |
| UP_Gallery_End | end plane, same Y | End rail that closes a run of sections | 1k |
| UP_Lift | base on deck, beside the edge belt | Bucket lift from the edge belt up to the gallery, stands on the inner side of a section, ends in a chute that feeds a trough. Match the reach of the existing BW2 lift and tell me where the buckets run | 5k |
| UP_Trough | section pivot | Feed trough along the back of the gun seats, runs the length of a section, open top so rounds show | 2.5k |
| UP_Ladder_Top, _Mid, _Low | as BT ladder | Folding ladder deck to gallery floor, folds up under the floor. Reuse the existing ladder's action and give me the slide lengths | 2k |
| UP_StreetLamp | base | Salvaged municipal street lamp cut down to 380 high, bolted to the deck. UP_StreetLamp_Lens separate | 2k |
| UP_Bunting | midpoint at 340 | String of washing, flags and bulbs, 500 long, sagging, spans two lamps | 2k |
| UP_Sign | base | Street name post. BREAKWATER ROW, with a second plate that says NO THROUGH ROAD | 1.5k |
| UP_Bench, UP_Planter, UP_PostBox | base | Street furniture for between the plots, each within 160 x 60 | 1.5k each |
| UP_Cradle | ship pivot | Davits and shelf on the stern, port side of the courier pad, for the train to hang on: train lies across the ship, along Y, between Y -480 and Y -1450, behind X -2400. Must not touch BW2_Pad, the ladder notch, the ramp or the corner tub. Two arms separate as UP_Davit, pivot at the hinge | 8k |
| UP_Train_Loco | ground centre, +X forward | Salvage train engine, tracked, about 300 x 170 x 210, a face made of headlamps, plate reading THE 4:15 | 9k |
| UP_Train_Wagon | ground centre | Open wagon, 280 x 160, coupling at both ends, room for crates. Two are used | 6k |
| UP_Train_Claw | shoulder on the second wagon | Small salvage grab, turns about Z | 2k |
| UP_Train_Lens | loco pivot | Headlamps | 0.4k |

For each: a READY line here with bounds, tris, solids, pivots, moving axes, travel and rest pose. Say where the brief's numbers were wrong and what you used instead. Renders in Art/Renders: UP_gallery (outside, with guns on both levels), UP_walk (eye level on the walk beneath), UP_up (eye level on the gallery), UP_street, UP_stern (train hung up), UP_train (on the road), UP_far (80 m, whole ship).

House rules, export layout, textures and checks as in Docs/WORKS14-KIT.md. Do not touch Source/, Content/ or Tools/. No Unreal, no compile, no commits, no deleted files. One Blender process at a time, 4 threads, background only; never close or save over a Blender window the user has open. Packaged checks are running on this PC, so go easy.
