# Wrong Caliber | Rework art direction

**Depot 9, just after rain.** From the sorting bench you can see the last few metres of your line, the little gun you installed and a single figure crossing the ridge. The gun turns. Two clicks, a shot, a payment. You keep working. By the end the *same view* should sell the scale of what you built. Use the worn metal, damp paving and broken cloud in the C-yard and C-gun references. Disregard the mixed belt in the gun reference.

## A. Decisions for the first playable rework

| Opening proposal | Call | Direction |
|---|---|---|
| 1. Finish the pile | **Keep** | Make **SORTED** the largest number. Finish on the last correct delivery with the wall standing. Count every original item once, including junk reaching scrap, regardless of later expenditure. Nothing outstanding in the pile, bucket, hopper, sorter or unsorted transit. A breach triggers repair, a short retreat and a cash deduction. Preserve work. If the last item lands during repair, close on recovery. No kill quota or compulsory last wave. Kills pay cash, correctly filed rounds earn XP, junk clears without either reward. |
| 2. Twelve heat sectors | **Change** | Keep twelve 4 m bays. Cut permanent pressure from inventory and runaway escalation from sustained fire. A purchase should buy relief. Deployed, supplied weapons raise the arrival budget gradually. Recent fire biases **where** visitors gather and gives a capped lift to **how many**. Keep a cold lane viable. |
| 3. Matched starting kit | **Keep** | One handheld equipped, one matching movable automatic, one movable hopper, a bucket and free manual sorting trays. No soldiers or mounted gun at start. Keep four distinct steps per handheld as listed in D. 9 mm conserves heat, 5.56 buys reach, slugs punch through a file. Give each kit equal time to first resupply. |
| 4. Freeform yard | **Change** | Let the player draw one continuous wall across a choice of three surveyed lines. Preview all twelve sections, ramps and rail in one drag. Fix depth on clock-in, keep kit movable. Use 1 m cells, 90° turns and snapping ports. Move for free with contents intact. Refund actual paid cost on undo, never pay for free issue. Belts remain optional. |
| 5. Heavy on rails | **Keep** | First paid heavy is the water-cooled 7.62. Push left/right while mounted, release to brake, fire when stopped. Keep the same handles and sledge through five generations. Give it its own clear track behind the auto mounts. Show a sightline and the next dock before committing. |
| 6. Yard menus | **Change** | Keep a composed live title and the three crates. Freeze simulation until clock-in. Put build tools on the yard itself. Separate requisitions, settings and the closing receipt. The empty apron is the victory image. |

**First minute.** Pick kit → drag wall → slide the automatic to a numbered socket → put the only hopper anywhere reachable on the pile edge, with a free tray bank clipped to its discharge → confirm. Show the first wanderer in the chosen arc after 5–8 s, then one every 8–12 s for the first minute. No prewarmed pack, distant extras or timed surges. Replace the 14 opening spawns and the 2,400 waiting silhouettes. The current `ShowWaiting` only reduces the count. Reveal distant groups from actual incoming traffic as heat rises.

**Tune two signals separately.** Prototype local noise as 0–100 per sector, half-life 12 s. Add 1 / 2 / 4 / 5 / 8 / 10 / 16 per shot in the ammo order **9 mm / 5.56 / slug / 7.62 / .50 / 40 mm / rail**, capped at +6 per second per sector. Spread 20% to each available neighbour, retaining the balance locally. Leave noise where the gun fired. Send 70% of new approaches by relative heat, 30% by broad wandering. At zero heat favour covered arcs. Retarget only distant walkers. Never slide a crowd sideways at the parapet.

After the grace minute, blend deployed capacity over 45 s. Start with an arrival budget of 50% of sustainable automated kills/s for loaded, enabled guns, floor 0.1/s. Add at most 20% of that budget from the hottest sector. A mounted heavy contributes only while operated. Count recent handheld output at quarter weight. Exclude idle, packed and empty weapons. Let stronger tiers unlock occasional brutes, replacing several normal arrivals at equal threat. After a breach return to trickle for 25 s. These are playtest seeds. Keep one authoritative team ledger for builds, heat, stock and progress. Reserve ports during a move and commit or cancel as one transaction.

**Six inexpensive improvements**

1. **Guarantee the first feed.** The current surface roll has zero slugs. Swap a finite pocket of the selected ammo into the top layer from deeper stock as needed. Guarantee a matching first scoop, then a viable share through the first layer. Preserve total inventory. Issue both guns 90 s of opening supply outside the pile tally.
2. **Give the automatic a hold-fire lever.** Preview the arc, predicted hot sectors and rounds remaining while dragging. Let the player quiet one end and draw traffic to another.
3. **Follow one round.** Point at a port to trace its route with marching chevrons. Stop at the first fault and name it. Move loaded equipment without deleting or duplicating transit. Return disconnected loads to their source buffer. Never grant XP twice for moving sorted stock.
4. **Make a better scoop feel different.** On breaking into a layer, reveal a local patch of larger rounds, change the bucket clatter and pop a single stamped depth label. Leave the rest of the pile alone.
5. **Offer one useful purchase early.** Price the first short belt run at four ordinary kills. Preview seconds of carrying saved. Manual trays accept carried loads with no belt built.
6. **Locate the last load.** Below 1% show outstanding counts by location and a single locator on demand. Let the hopper collect isolated remnants across the exhausted face. Finish on the last tray click, then hold the cleared concrete for two seconds.

**Three biggest risks to fun**

- **Success causes a death spiral.** Check that a new gun gives at least 30 s of visibly easier work and that ceasing fire cools a lane. Remove any timer that silently defeats this.
- **The quiet start starves the economy.** At the old $1.33 per kill a $40 belt takes 30 kills, roughly five minutes at opening pace. Test all three kits for a first purchase within 60–90 s and a first reload without buying anything.
- **Sorting becomes a long cleanup job.** At 5 items/s a 100,000-item pile takes 5 h 33 min. For a 25-minute shift require 67/s *average*, with headroom above 100/s late. Upgrade throughput in batches, show representative real moving items, and test a belt-free clear with upgraded hand loads. Never make a player hunt a collision-sized last round.

## B. Light and materials

**What the five demo frames show.** In `depot.jpg` the bucket lip, pavement, windows and sky all compete at near-white. The exposed triangular horizon left of the shed needs a perimeter berm and distant tree line. In `hopper.jpg` the rusty seams work, but the sunlit brass and pale apron merge. In `horde.jpg` the workers, grass and hill collapse into one brown band. In `turret.jpg` the pale sky takes over half the aim view. In `win.jpg` a full pile, live shopping tips and volume controls contradict the result. Raise the mounted horizon to the upper third by aiming down the approach, keep the sight on the actual aim ray and clear the HUD on close.

**Why.** `WCScenery.cpp::Light` pairs a soft 3° key at intensity 5, pitch −24°, yaw 140° with 2.6× nearly neutral sky capture, a warm lower hemisphere and four unshadowed floods. The exposure window spans −4 to +4 EV with +0.5 bias. Framing the sky or a dark receiver can move every value. The grade trims saturation globally. `WCAssets.cpp` excludes child meshes and instances from distance-field and dynamic indirect lighting contribution. Check grounding under moved machines, especially off-screen occluders. Keep the crowd exclusions.

In `Tools/import_art.py`, `M_WC` passes baked colour × Tint, RM and one normal straight through. Wear already exists in the bakes. Both grounds repeat every 400 cm and multiply by another desaturated sample at 0.137× UV plus a fixed tint. The field then overrides texture roughness with **0.96** and specular with **0.05**. The 8×8 flat yard has no relief for pooling. The pile linearly blends layers using vertex R/G. None of these gives wet tracks, changing surface response across a slope or broad warm/cool variation.

### First lighting pass

Stay on the demo's low-intensity scale. These are starting targets for matched captures, unverified in engine. +X looks out at the field. Use colour temperature with a white multiplier or the stated linear RGB approximation alone.

| Control | First setting and adjustment range |
|---|---|
| Sun | UE rotation **(−17°, 122°, 0°)**, 14 lux (10–18), 4,300 K, approximately (1, .70, .46), source diameter 1.3° (1–1.8°). Enable virtual shadow maps. Let a cloud break rake across the hopper ribs and silhouettes. Keep the disc clear of the sight. |
| Sky | Real-time capture 1.15× (0.9–1.4), tint (.72, .84, 1), lower hemisphere (.022, .026, .032). Cloud coverage .38–.52, density .025–.05, cloud shadow strength .25. Preserve a bright seam above the ridge and a slate ceiling. Target 2–3× lit/shaded diffuse luminance on the same concrete. |
| Air | Exponential density .008–.012, falloff .18–.25, start 2,500 cm. Cool grey inscatter (.48, .60, .73) where supported by atmosphere. Volumetric distance 9,000 cm, extinction .65–.9, sun scattering .35. Keep the first 25 m clear. Separate the ridge with aerial perspective. |
| Exposure | Set Min and Max EV100 to **2.0**, bias 0. Meter an 18% card on the apron, trim both together ±0.5 EV. If adaptation proves necessary limit to 1.7–2.3 EV, speeds 1 up / .6 down. No jumps on muzzle flash or build view. |
| Grade | White balance 5,800 K, global saturation 1.0, contrast 1.06, shadow gain (.96, .99, 1.04), highlight gain (1.02, 1, .96). Bloom .14, vignette .13, grain .03, motion blur 0. Keep labels and HUD outside the grade. |
| Practicals | 3,000 K shielded sorter and hopper lamps at 250–400 cd, 350 cm reach, 20°/38° cones. 4,800 K wall floods at 900–1,400 cd, 1,800 cm, 14°/28°, aim 15° down. Yard masts 3,600 K, 600–900 cd, 2,200 cm. Shadow the nearest two task lights. Use emissive lenses elsewhere. Attach lamps to the placed equipment. |

### Master material contract

Keep existing BaseColor sRGB, Normal with green flipped once, and linear RM **R roughness / G metal**. `pack_masks.py` writes zero to B today. Use B for normalized ground height on new ground sets. For hero props add one optional linear mask **R convex wear / G cavities / B wet eligibility / A exposed substrate** baked by the owning Blender script. Default all effects off for old sets. Preserve `M_BeltTop` moving UVs and `M_Glow` lens controls. Use static switches for hero and ground features. Leave VAT crowds, cases and loose rounds on cheap paths.

| Feature | Authoring and shader target |
|---|---|
| Macro breakup | Two differently rotated noise scales 350–600 and 1,400–2,200 cm, blend 70/30. Modulate linear colour ±6–12%, warmth ±3%, roughness ±.05. World XY for paving, local space for movable props. Mask labels and caliber bands. |
| Edge wear | Convex mask on 1–3 mm hand edges, 4–10 mm machine edges. Break with noise, cover 3–8% of painted area. Reveal steel only where A allows, metallic .9–1, roughness .26–.40 against paint .52–.72. Rub handles and feet first. Avoid a second white outline on baked wear. |
| Grime and dust | Cavity mask × .20–.45 drives brown-black deposits, albedo × .65–.85, roughness +.08–.16. Dust = smoothstep(.55,.92, geometric world normal Z) × .08–.24, warm grey, roughness toward .82. Suppress on moving contact strips, wet areas and cartridges. |
| Height blend | Use a second grit/soil set. With coverage c and heights h1/h2 in 0–1, blend by smoothstep(.38,.62,c + .35 × (h2 − h1)). Use this weight for colour, RM and normalized normals. Author wheel lanes in a mask, preserve field vertex R and pile R/G depth. Keep field dry roughness .68–.90, specular .35–.50. |
| Water | Pool on low height and slopes with normal Z above .96. Use a painted drainage mask on the flat apron. Damp coverage 15–25%, colour × .68–.82, roughness .32–.48. Standing water 3–6%, roughness .07–.15, metallic 0, flatten normal 75–95%. Keep reflections broken at the edges and out of the primary sightline. |
| Detail normals | Angle-correct blend at 6–12 cm on painted steel, 20–45 cm on paving. Strength .12–.28, fade from 4 to 12 m. Retain broad dents. Keep brass roughness .23–.38 with dark oxidized pockets. |

**Review gate.** Repeat the five framings at fixed exposure with base colour, roughness, lighting-only and final views. Require shadow detail under the hopper, distinct dry/damp/pool highlights, a readable worker against the ridge and visible feed stamps without clipping. Check moving props for sliding texture and missing contact shadows. Compare GPU time with the same crowd before extending hero features.


## C. Colour script

Keep `WCA::RoundColor` as the source. Hex values below are the sRGB display equivalents of its linear floats. Paint one narrow band on each matching socket, magazine window, tray and bay. Repeat the stencil and shape. Keep brass, steel and hulls physically believable. From the sorter onward, every visible load, feed, case and tracer reads its actual round ID. Hide empty feed meshes. No mixed promotional gun belts.

| ID | Linear RGB | UI | Stencil / silhouette |
|---|---|---|---|
| 556 | .45 .80 .35 | #B3E7A0 | 5.56 / narrow point |
| 9mm | .95 .80 .35 | #F9E7A0 | 9 mm / round nose |
| 12ga | .90 .20 .12 | #F37C61 | SLUG / flat top |
| 762 | .30 .60 .95 | #95CBF9 | 7.62 / long point |
| 50 | 1 .45 .10 | #FFB359 | .50 / double bar |
| 40mm | .75 .70 .60 | #E1DACB | 40 mm / dome |
| Rail | .30 .95 .95 | #95F9F9 | RAIL / fork |
| Junk | .45 .42 .40 | #B3ADAA | SCRAP / cross |

**HEAT** uses the hottest sector for the header. Each strip cell shows its own height, hatch and bay number, 01–12 left to right facing the field. Anchor numbers to the world when turning. Use 5 points of hysteresis. Never recolour the entire yard or flash the screen.

| Local value | Exact heading | Strip and world cue |
|---|---|---|
| 0–19 | QUIET · “Normal staffing.” | #82959C baseline, empty skyline, single moving shapes |
| 20–44 | NOTICED · “Enquiries received.” | #D7BD80 one bar, small knots turn toward the gun |
| 45–74 | BUSY · “Please use both lanes.” | #ED914E two bars, steady amber bay marker, crossing groups |
| 75–100 | CONGESTED · “No further parking.” | #F06449 hatched full cell, steady double marker, dense local silhouettes |

**Sound follows visible work.** Remove `Wind_Outdoor`, `Surge_Siren`, the permanent `Horde_Distant` bed and obsolete wave announcements from every screen. Idle yard can be silent. Gate motors by material flow, spatialize the nearest throw, gate and case, batch cash ticks to one per second at most. Use a physical relay click and steady lamp for a newly hot sector. No replacement alarm.

## D. Model order and handoff

All names are export stems under `Art/Export`. Unreal adds `SM_` once. A suffix in the parts column appends to the stem in that row. Dimensions are **X × Y × Z in cm**, rounded rest envelopes or proposed targets. Budgets are **thousands of triangles per assembly including moving parts**, excluding shared modules listed separately. They are targets, not current counts. **Reuse** keeps geometry, **adapt** requires a scripted derivative or optimization, unmarked entries are new. No paid content.

Author in metres with +Z up, +X forward, local Blender coordinates below. Document any Y conversion at import. **G** = ground centre, **W** = centre of wall line at grade, **I** = ground directly below inlet, **H** = grip top on bore axis, **M** = centre of mounting plane. State each pivot in the script header. Use separate objects for each moving part and preserve common rest transforms unless a local axle is specified. Static assemblies use Nanite where eligible. Dimensions on reuse rows derive from local FBX vertex bounds, rounded to the nearest cm or to the new module pitch. Budget ≤40k repeated, ≤150k hero.

### P0 · Prove the opening with one working lane

| Stem | cm | Pivot and separate parts | k |
|---|---|---|---:|
| Wall_T1 / Wall_T2 / Wall_T3 | 116×400×276 / 119×400×275 / 107×400×263 | W, adapt scrap / concrete / bolted armour to a 400 pitch. T1 first. Trim overhang at seams. Defer T2/T3 to P2. | 39 each |
| Wall_Walkway / Wall_WalkOpen | 128×400×262 / 136×400×262 | W, reuse, walking surface Z160. Open rail at ramp bays. | 30 each |
| Wall_Ramp | 380×120×160 | low edge at grade, climbs +X, fixed | 12 |
| Wall_AutoSocket | 52×54×14 | M on parapet cap, +Z clamp, fixed | 5 |
| Auto_Base | 46×46×31 | M, separate Auto_Yoke yaws Z at centre, pitch pin (0,0,28) | 12 |
| Auto9_Gun | 48×23×20 | pin at receiver, pitches Y, Auto9_Bolt slides X, Auto9_Mag drops Z. Short square nose, upright stick. | 14 |
| Auto556_Gun | 76×22×21 | same pin, Auto556_Bolt X, Auto556_Mag drops Z. Long thin guard, curved box. | 16 |
| Auto12_Gun | 62×29×24 | same pin, Auto12_Pump X, Auto12_Tray tips Y at rear lip. Fat tube, side saddle. | 16 |
| Auto_Kit2 / Auto_Kit3 | 32×39×18 / 44×43×25 | pitch pin, fixed to head. T1 bare fork, T2 adds twin cheek guards, T3 adds bridge sight and cooling ribs over guards. Keep magazine window clear. Defer kits to P1. | 4 / 6 |
| Pistol9 | 20×4×14 | H, _Slide X, _Mag down grip | 42 |
| Rifle | 86×7×29 | H, adapt early semi, Rifle_Mag, split Rifle_Bolt X | 70 |
| Break12 | 97×5×15 | H, _Barrel Y at (12,0,−3), _Extractor along barrel | 45 |
| Hand_Grip_R / Hand_Support_L | 24×12×10 each | wrist joint, adapt glove forms, separate reload poses on mag, pump and fore-end sockets | 20 each |
| Hopper | 315×290×311 | G, reuse Hopper_Gate slides −X 28, Hopper_MotorWeight spins X at (23.5,−109,175.4). Reserve 4×4 cells. | 30 |
| Sorter_TrayBank | 180×48×85 | G, seven labelled removable Sorter_Tray inserts (22×40×16, rear lip pivot) plus scrap chute. Hand-sort and buffer every ID for free. | 18 total |
| Place_Cell / Place_Arrow / Place_Socket | 100×100×0.2 / 54×24×0.2 / 46×46×0.2 | centre on plane, arrow points +X, socket ring on mount. No collision. | .02 / .02 / .08 |
| IssueCrate | 112×42×26 | G, _Lid hinges X at rear long edge (0,21,26), swap real starter gun and matching insert. Repeat three on existing bench scenery or trestles. | 14 |

Use **the placed mesh** with `M_PlaceGhost` override and simple opaque footprint corners. No duplicate ghost exports. Checkmark with solid edge for valid, crosshatch plus specific reason for blocked. Use the same socket transforms for preview and commit. Clear ramps, rail travel, pile access and at least one walkable path to each hand port. Offer wall X = 0, −200 or −400 cm with a clear reserved strip. Move fixed ramps, invisible collision, lights and crowd contact plane with it. Clear conflicting dressing and relocate the old fixed racks.

### P1 · Automate the line and put the first heavy on rails

| Stem | cm | Pivot and separate parts | k |
|---|---|---|---:|
| Belt / BeltShort | 200×84×84 / 100×84×84 | I, reuse long, each _Surface scrolls +X at Z75. Fixed idlers. | 28 / 16 |
| BeltTurnL / BeltTurnR | 142×142×84 | I, _Surface follows arc to (100,±100,75). Radius 100. Script both directions. | 29 each |
| BeltMerge / BeltSplit | 100×100×90 | G, centred edge ports at Z75, _Surface and _Gate rotating Z about cell centre. Two in or two out. | 24 each |
| Sorter | 443×205×221 | G, adapt to 5×3 cells, reuse Sorter_Beacon, separate Sorter_Diverter at chute axle. Inlet (−200,0,75). | 39 |
| Sorter_Dock | 90×80×90 | I, _Roller Y at (45,0,69). Slides under a selected drop to raise a dedicated outgoing lane to Z75. | 9 |
| Bay | 255×255×251 | G, reuse 3×3 cells. Front +X lip (146,0,79), separate Bay_Gate slides Z. Use existing per-ID heap instances. | 30 |
| Wall_Feed | 100×86×200 | I, _Lift translates Z from 75 to 185 inside cage, _Latch Y on top edge. One keyed ID per socket. | 18 |
| Wall_Rail / RailCart | 26×400×16 / 88×108×20 | M, continuous +Y track at deck level. Cart translates Y, RailCart_Wheel spins X at four axle sockets, RailCart_Brake pivots X at handle. | 6 / 26 |
| MGWater | 142×57×123 | M, _Mount fixed, _Yoke yaw Z, _Gun pitch Y at Z108, _Belt advances toward receiver, _Handle X. Broad water jacket, hose and dented can on cart. 7.62. | 95 |
| MG762 | 137×86×76 | M on MG762_Riser (80×80×46, M, 2k), reuse _Mount, _Gun yaw Z / pitch Y at Z62, _Belt, _Strut Y at (−31.2,0,22.6). Omit static nest. Perforated shroud, 7.62. | 76 |

**Routing fit.** The existing BeltCorner exits at 127.3 cm on each axis. Substitute the 100 cm radius turns and time UV scroll by true travel length (157.1 cm per turn). Reserve swept bounds. Bridge port offsets with Belt_Lip (50×72×6, inlet pivot, fixed telescoping plates, 1k). The seven sorter drops are only 46.5 cm apart at Z43.5. Put trays under all seven and allow a powered dock only where its neighbours clear. A dock carries one ID. Hand transfer to any bay always works. Only merge like IDs downstream. Reject wrong connections in preview. Lock a bay's ID while stocked.

**Rail fit.** Set cart top at deck +20 cm. First two bore pivots then sit at world Z288. Keep auto sockets off the heavy firing axis in each bay. Allow transit past occupied slots with barrel raised and trigger disabled, show blocked traverse/fire arcs. Test the longest barrel, player clearance and the rear feed path before dressing. Do not let the player or cart seal the only ramp.


### P2 · Finish the three handheld paths and escalation

Read each row in order after its P0 starter. All handhelds use H. Magazines and drums withdraw down the well, bolts and slides travel along X. Keep original, unbranded silhouettes. Show the MP5-type endpoint with a hooded front sight, compact fore-end and curved 9 mm magazine.

| Stem | cm | Separate parts and cues | k |
|---|---|---|---:|
| MachinePistol9 | 29×5×22 | _Slide, _Mag, _Stock telescopes X | 48 |
| SMG | 60×9×28 | reuse open-bolt SMG_Bolt and SMG_Mag | 56 |
| Compact9 | 68×7×27 | _Bolt, _Mag, _Stock X, MP5-type | 72 |
| Carbine556 | 74×7×27 | _Bolt, Rifle_Mag, short handguard | 64 |
| Carbine556_Kit2 | 16×6×8 | fixed optic and rail on Carbine556, retain moving parts | 8 |
| Support556 | 101×19×30 | _Bolt, _Box, _Belt advances inward, _Cover Y on front hinge. 5.56 only. | 92 |
| Shotgun | 99×7×14 | reuse Shotgun_Pump X, animate single Ammo_12ga at port | 24 |
| Semi12 | 106×8×17 | _Bolt, _Gate Y at loading port | 54 |
| Drum12 | 94×23×32 | _Bolt, _Drum, _Rotor X on hub | 76 |
| HeavyGun | 189×80×134 | M, adapt _Base, _Yoke Z, _Body Y at Z116, _Barrel recoils −X, _Belt. .50 only. | 145 |
| Rotary50 | 202×91×148 | M, _Yoke Z, _Gun Y at Z122, _Cluster rolls X, _Belt feeds inward. Keep .50 bay. | 138 |
| Rail | 313×104×152 | M, adapt _Mount, _Yoke Z, _Gun Y at Z125, _Rack feeds toward bore, _Coils pulse on discharge. Rail slugs only. | 148 |

Keep the existing 40 mm launcher as an optional later side branch. Never require it to finish sorting. Return incompatible stock to its bay before a heavy swap. Show the appropriate feed only once a round is available. Reveal the final rail case early enough to fire it during the last layer. No forced finale.

**Production check.** Existing FBX geometry puts Wall_T1 near 111k and Sorter near 47k. Simplify hidden backs, wire and fasteners first. Reduce repeated belt links and coil tessellation on the .50 and rail assemblies to meet the total targets. Keep current scripts and `wckit.py` intact, build derivatives in their own `Art/Blender/<asset>.py`. Follow `Art/MODEL-RULES.md` for three full/close critique-and-fix rounds, final `Art/Renders/<asset>.jpg` and `<asset>_close.jpg`, 2048 bakes (4096 hero), export and baked proof. The importer currently caps textures at 1024/2048. Allow 4096 selectively on a first-person receiver if a close comparison warrants it. Register new walkable blockers and custom moving surfaces explicitly.

## E. Screens and voice

**A depot issue slip.** Square ruled fields, a punched serial number and one crooked approval stamp on the result. Keep grime on the world and paper margins. Use existing Slate Regular/Bold with aligned figure columns. At 1080p use 76 px title, 40 headings, 30 key figures, 22 buttons, 18 body, 16 minimum labels. Scale with viewport and user UI size. Keep a 4% safe margin, 8 px spacing rhythm and 48 px minimum button height. Ink #171F22, paper #ECE5D5, secondary #B7C2C4 on ink, focus #F5C55C, fault #FF8872. Give focus a double rule and pointer. Use opaque text backing over bright sky. Show bindings from the active input map. One dry line per decision, never over the sight.

| Screen | Layout and exact copy |
|---|---|
| Title | Static camera at bench height along the empty apron, idle machinery on right. Left third **WRONG CALIBER** / **DEPOT 9 · AMMUNITION RECOVERY** / “One vacancy. Filled.” **Continue shift** only with a save, **New shift**, **Settings**, **Quit**. |
| Setup | Three open crates, identical camera scale. Highlight one lid and matching gun in place. **SELECT STANDARD ISSUE** / “One of each would be excessive.” **5.56 · SEMI-AUTO RIFLE** — “Reach the far fence. Save the walk.” **9 mm · SERVICE PISTOL** — “Less noise. More paperwork per magazine.” **12 GA · SLUG** — “Best served in a straight line.” Footer **Includes 1 matching automatic, 1 hopper and 1 bucket.** **Plan yard** / **Back**. |
| Build | Raised oblique view, wall across top, tools on left **Wall / Defence / Handling / Belts / Storage**. Right inspector shows footprint, cost, input → output and held stock. **Draw the wall between the posts.** → **Choose a socket for your automatic.** → **Place your hopper beside the pile.** → **Clock in**. Footer **[LMB] Place or drag   [R] Rotate   [E] Move   [RMB] Cancel   [Ctrl+Z] Undo**. Errors **Ramp blocked.** / **Needs a clear outlet.** / **This line carries 9 mm.** Confirm “Further planning will occur on company time.” |
| Live HUD | Top left **SORTED 12,480 / 100,000** with thin progress rule, cash and XP underneath. Centre top 12-cell **HEAT** strip with current bay caret and C heading. Wall integrity appears on damage. Lower right shows equipped item, its ID, loaded / reserve and nearest compatible supply. Lower centre has one prompt. **[B] Build** / **[Tab] Requisitions**. Full bay inventory only on inspection. Separate barrel temperature label **COOLING**. |
| Requisitions | Tabs **Handheld / Automatic / Heavy / Handling / Wall**. Selected path down left, large model with changed parts lit on right. Compare current → next, ammo ID, noise, throughput and price. **Requires {xp} XP** / **Short by ${cash}** / **Buy for ${cost}**. “Sorting earns clearance. Accounts prefers cash.” |
| Pause | Freeze solo play. Narrow left slip **ON BREAK** / “Your absence has been noted.” **Resume / Settings / Save and leave**. In future co-op show **Yard still running** when appropriate. |
| Settings | Left tabs **Display / Sound / Controls / Access**, right value column and live sample. Resolution, quality, brightness card, master/effects/machinery/UI, sensitivity, rebind, captions, UI scale, high-contrast symbols, reduced flash. **Apply / Restore defaults / Back**. No wind or siren toggles. |
| Shift report | Hide all live HUD. Keep the empty slab visible left. Stamp the right-hand receipt **SHIFT COMPLETE** / **Unsorted 0** / **Rounds filed {n}** / **Scrap cleared {n}** / **Visitors processed {n}** / **Breaches {n}** / **Peak heat {level} · Bay {id}** / **Time {mm:ss}**. “The floor has been located.” **New shift / Return to title**. |

**First proof to review**

Capture one uninterrupted 9 mm shift opening from kit choice through first payment, first correct delivery and a moved automatic drawing traffic to a different bay. Repeat with slugs. Then load a near-empty yard with a disconnected last load and verify the receipt against the ledger.
