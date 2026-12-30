# Breakwater at gun scale

Keep the 1917, small automatics and hand guns unchanged. Compare on the same deck, at arm’s length and at 25 m. The old ship had enough pixels on many surfaces. It spent them on stretched streaks and large, randomly placed chips. The guns put wear on contact edges and dirt in joints. The Cistern also needs smaller radii and mechanical detail.

## Benchmarks and working limits

| Feature | Evidence from the source | Target for the refit |
|---|---|---|
| Section | Tub shield 132 mm, rail shield 138 mm, bucket wall 30–34 mm. Auto fork cheek 25 mm. | 18–25 mm shields, 8–14 mm folded returns and bucket sheet, 40–60 mm rail stock. Leave the outer stop, top and foot datums in place. |
| Edge radius | Tub 24 mm, rail shield 27 mm, Cistern box 7.2 mm. Gun rail and sight details are millimetric. | 1–3 mm visible steel breaks, 0.4–1.5 mm close hardware, 4–7 mm concrete. Use a sharp low-cost fold and texture relief on narrow repeats. |
| Fasteners | Original tub heads Ø58–62 mm. Typical 1917 stud Ø18 mm, Auto cap Ø12 mm. | Ø16–28 mm deck heads, Ø7–15 mm gun screws, larger bearing nuts at pivots. Use washers, pairs and meaningful spacing. |
| Density | Area-weighted median on the 1917 gun 1,267 px/m, Auto 7.62 1,285, pistol 1,635. Original Cistern action 3,925. | Aim for 1,200–3,500 px/m on weapon bodies, more on small fittings, 450–1,000 on nearby fittings, 300–750 on broad plate. Check the visible face at eye height. Reuse trims with 8 px gutters. |
| Colour | Old teal #347674 and Works #23817A have HSV saturation 56% and 73%. The 1917’s old green #40534A is 23%. | Broad painted areas 15–32% saturation and 65–105 peak sRGB byte. Dark metal 35–75, bright rubbed steel 130–175. Keep saturated marks local. |
| Finish | 1917 enamel roughness .52, metal .13 before dirt. Blued steel .52 / .79. Old deck .51 / .58. | Enamel .55–.66 / .08–.15, dark steel .43–.53 / .72–.85, exposed steel .32–.42 / .90–1, rubber .72–.85 / 0. Oxide loses metal and gains roughness. |
| Wear and grain | Old city maps include a 5-sample axis and a random crop per face. Gun wear probes edges at roughly 1–4 mm. | Break up a 1–4 mm contact line, up to 8 mm on hull steel. Allow one texel minimum. Interrupt it with clean stretches. Use isotropic pits, multidirectional scratches, radial wear on rims and cylindrical UVs with the seam on a section boundary. Reserve long parallel lines for tread, welds and intentional tooling. |

**Palette in sRGB**  Service green #46594F, including the Cistern, cast iron #393E40, blue steel #30373D, deck #606461 / #676962 / #696A66, brass #AA8042, oxide #76472F. Use amber #BD8C32 on a lip or moving contact, diagonal #C8973B over #262724 at hazards, walk ochre #D0A048 and chalk #D2C6A6 at route edges. Retain the existing widths, breaks and sight lines. Keep 7.62 as black numerals on #98D9F3. Preserve every other caliber’s established hue and numeral. Check the marking in greyscale too.

## Player paint contract

Every new player-ship mesh gets `T_<name>_Paint.png` beside its four PBR maps, including the gun modules. Use an 8-bit RGB PNG matching BaseColor dimensions and UVs, no embedded profile, non-sRGB sampling, linear masks. Reuse the existing slot. On a part without paint supply all zeros, including both rubber ribbons.

| Linear channel | Paint on the mesh | sRGB reference | RGB bytes |
|---|---|---|---|
| R | Main body, shield faces and painted gun housings | #46594F | 70, 89, 79 |
| G | Decorative caps, lips, trim bands and edge returns | #BD8C32 | 189, 140, 50 |
| B | Secondary painted sheet and casing where present | #555A57 | 85, 90, 87 |

Use these same three references on every batch. Vary lightness over one colour per channel. At full coverage write 255 to one channel. Feather coverage with wear, oxidation and dirt opacity. Cut it to zero at bare metal, exposed chips, rust, obscuring grime, glass, lamps and rubber. Protect warning chevrons, walk lines, the tub safety ring, dial faces, caliber plates, signs and lettering even where they share a paint hue. Use semantic material tags. Never key by hue. Keep the channel sum at or below 255, including gutters and filtered mips.

For the proofs, decode swatches and BaseColor to linear RGB. Per channel multiply the target by BaseColor luminance divided by reference luminance, capped at 1.55. Mix the three targets by their masks and leave the residual weight on BaseColor. Preserve the exported normal, roughness and metal values. Bypass recolouring for the original finish. `match_livery.py` supplies the swatches and Blender node implementation. Read the [preset bytes](../Art/Concepts/MatchGuns/liveries.json) as sRGB8. The existing importer needs separate game-side support for Paint.

[Near-black and orange](../Art/Concepts/MatchGuns/black.png) · [Cream and dark red](../Art/Concepts/MatchGuns/cream.png) · [Grey-blue and white](../Art/Concepts/MatchGuns/blue.png)

| Preset | Main | Trim | Secondary |
|---|---|---|---|
| Night shift | #24282B | #DE7029 | #454B4C |
| Tea service | #D8CEAE | #792E28 | #827965 |
| Clear skies pending | #B5CBD5 | #F3F1E7 | #637886 |
| Municipal property | #536B5C | #DDAC43 | #374842 |
| Return to sender | #863E35 | #E3D5AF | #463E3A |
| Dust included | #AF956D | #4A4237 | #74634D |
| Last ferry | #324B63 | #E1BB63 | #728589 |
| Management reserve | #594455 | #C4A478 | #3E3842 |
| On our way | #AF5225 | #E5D9BA | #424B4A |
| Primer is final | #757C7D | #2D383A | #505C60 |

## Build and review

From the project root use system Python. The launcher runs one idle-priority Blender 5.3 process with three CPU threads, factory settings and audio off. Run each command to completion in order.

```
python -B Art/Blender/match_run.py audit baseline
python -B Art/Blender/match_run.py build all
python -B Art/Blender/match_run.py audit check fit
python -B Art/Blender/match_metrics.py
python -B Art/Blender/match_clearance.py
python -B Art/Blender/match_livery.py
python -B Art/Blender/match_run.py proof before after eye close distance black cream blue
python -B Art/Blender/match_rollout.py
```

The build also accepts one or more exact names, `deck` or `gun`. Geometry lives in `match_deck.py` and `match_gun.py`. The per-mesh UV library and raster rules live in `match_build.py` and `match_maps.py`. Write only to `Art/ExportMatch/<name>`. Keep one slot, UV0, the original FBX names and centimetre placement via Blender metres and inverted Y. Retain SV_Slide red and preserve each belt ribbon byte for byte. Use sRGB BaseColor and linear Roughness, Metallic and +Y Normal. The importer flips green and consumes roughness in R and metal in G. Keep 1K on straight belts, surfaces and bucket, 4K on the hull, 2K elsewhere. Cap repeat geometry at 125% and other meshes at 150% of source triangles.

[Before](../Art/Concepts/MatchGuns/before.png) · [After](../Art/Concepts/MatchGuns/after.png) · [At the gun](../Art/Concepts/MatchGuns/eye.png) · [Side by side](../Art/Concepts/MatchGuns/close.png) · [25 m](../Art/Concepts/MatchGuns/distance.png)

Proofs use neutral daylight and the same AgX transform without a contrast look. The corner mixes phases to show all parts. The side-by-side view brings both bores to the same height on a test mounting. These are staged comparisons. Check collision, scroll, text at gameplay resolution and the engine’s additional wetness and dust in Unreal before rollout. [Original measurements](../Art/Concepts/MatchGuns/baseline.json) and [readback](../Art/Concepts/MatchGuns/measured.json) use Blender-local cm. [Samples](../Art/Concepts/MatchGuns/samples.json) use 40,000 surface-area-weighted UV points per mesh, including hidden faces. This avoids measuring unused atlas space.

[Measured inventory](../Art/Concepts/MatchGuns/inventory.csv) lists triangles, bound deltas, active paint channels and map sizes. The pass moves 79,418 to 111,906 triangles for one of each asset. The Cistern accounts for 5,568 to 8,060. Median density on top-facing deck surfaces is 704 px/m, upper tub 452, Cistern action 2,709. The hull underside and lower tub get fewer pixels. The hatch matched 625 reference rays. A [1 cm projection check](../Art/Concepts/MatchGuns/clearance.json) found matching tub and station footprints and unchanged rail openings. Narrower bevels filled small deck corner gaps of up to 4 cm² each, with no lost deck coverage. The thinner rolled bucket lip sweeps Z 1.10 to 198.90 cm over 384 positions, inside the original 0.97 to 199.03 interval. The original Salvage clearance sweep passed all 10,206 builds with the nine replacements and the remaining production parts.

## Batch 2. Sorting line, flanks and access

**Status** 59 complete export folders, including the revised first-pass `BW_Hull`. There are 78 distinct replacements across both passes. Group 1 is reviewed. The next full group is 2, starting with the hopper, ready rack and bucket. In group 3 skip the nine ladder lengths, pad arm, both hulls, both flanks, both noses and both rail sets. In group 4 skip `BW2_Section`. The lists below retain the original planning order and counts.

**Deck** All 36 G entries in group 1 have model and map replacements. Curved side strips follow arc length and the original centreline. The sorter has folded bin lips, a bolted drive cover and smaller latches. The dispatch house keeps its door, transaction window, glazing and sign. The original printed labels and landing stencil use their own protected tiles. The courier uses faded brick red and ivory. Its three exports have no Paint file.

**Map review** The old turquoise lid stood out on the green crate, the orange lever dominated the new dock and the roller window carried a much heavier wear pattern than the feed. `BW_Crate_Lid`, `BW_Dock_Lever` and `BW_Feed_Window` have updated maps and byte-identical source FBXs. The latter two have zero masks. All seven scrolling ribbons stay in the source kit, including their original textures. Both lenses keep their emissive overrides. The eleven M dressing items retain their existing small-scale materials, decals and lettering. No replacement folders were created for those 20 entries.

**Paint** The side panels use main paint with two secondary bays per side on 01, four on 02 and six on the upper run of 03. The lower quay panels on 03 have two secondary bays per side. The top band stays continuous across the bays. Lamps, chevrons, walk lines, lettering and the old tide line remain fixed. Independent chart variants, mirrored placement, clusters of chipped enamel and a coarser noise field break up repeated wear. The raster changes are opt-in for this pass.

**Access** The telescoping sections keep their mounting planes, rung heights and stops. The BW winch has a recessed plate, button collar and bracket pins. The grab rails have dark grips and narrow trim rings. The two rising bars across each opening are runtime boxes using `M_Hazard` in `AWCCity::Setup`, `HangTower` and `HangGallery`. No FBX controls their finish. The gate posts and surrounding rails are included. The runtime bars are unchanged and absent from these Blender views.

### Rebuild and verify

Run from the project root in this order. Run batch 2 last if also rebuilding the original 20, because both builds include `BW_Hull`. The original batch commands and measurements above describe the first pass.

```
python -B Art/Blender/match_run.py batch2 baseline
python -B Art/Blender/match_run.py batch2 all
python -B Art/Blender/match_run.py batch2_check
python -B Art/Blender/match_batch2_metrics.py
python -B Art/Blender/match_run.py batch2_proof deck_before deck_after side_service side_cream side_red ladder_before ladder_after
```

The build also accepts `line`, `maps`, `sides`, `access` or exact replacement names. It stages on the same volume in the system temporary directory, reimports the FBX, checks its bounds, pivot, slot, UVs, triangle budget and map dimensions, then moves the complete folder into place. Previous folders stay in the staging directory. Only hulls use 4K. Small parts use 1K and the other assets use 2K.

**Batch 2 checks** One of each delivered mesh totals 489,364 triangles against 437,398 in the source kit. Every replacement has one material slot, one UV channel and its original pivot. The largest bound delta is below 0.0003 cm. No exported UV triangle is collapsed. Every mask has mutually exclusive channels and a channel sum at or below 255. The inventory reports area-weighted median density over all faces, including hidden interiors. The sorter measures 412 px/m. The control house still has a low whole-mesh median of 115 px/m because the nested cabin shells and large roof faces share the 2K atlas.

The 5 cm floor grid found no lost coverage. All 1,875 hatch probes and four rail opening comparisons passed. The revised 01 hull has identical vertex and face-index streams to the first pass. The earlier edge changes still account for up to 9 mm against the original export. The pad has 4,228 identical triangles above its base slab. The raw ray test still reports a 1.5 mm discrepancy. Comparing the complete upper triangle sets directly confirms that the walkable geometry matches.

The seven ribbons passed 19,170 clearance probes. The picker retains 15 mm above the belt at full stroke. The fan has 30.8 mm radial throat clearance and 5 mm at the hub. The three ladder assemblies were compared at 101 positions each. The original BW adjacent guides touch throughout the stroke and the replacements have the same contact pattern. BT and UP have no inter-section contacts. The full 84 degree gate sweep clears the sections. The checks also cover the dock handle, cargo opening, receiving bins, hopper, door sill and board text plane.

[Source measurements](../Art/Concepts/MatchGuns/batch2_baseline.json) / [Export inventory](../Art/Concepts/MatchGuns/batch2_inventory.csv) / [Clearance measurements](../Art/Concepts/MatchGuns/batch2_clearance.json)

[Deck before](../Art/Concepts/MatchGuns/batch2_deck_before.png) / [Deck after](../Art/Concepts/MatchGuns/batch2_deck_after.png) / [Ladder before](../Art/Concepts/MatchGuns/batch2_ladder_before.png) / [Ladder after](../Art/Concepts/MatchGuns/batch2_ladder_after.png)

[Service green at 25 m](../Art/Concepts/MatchGuns/batch2_side_service.png) / [Tea service](../Art/Concepts/MatchGuns/batch2_side_cream.png) / [Return to sender](../Art/Concepts/MatchGuns/batch2_side_red.png)

The comparisons use matching cameras, neutral daylight and AgX. Before views use the source kit. After views use the exported FBXs and maps. Runtime labels, dust, wetness and animated gate bars need an in-engine check. The original bogies and wheel hardware still carry the older saturated finishes and are conspicuous under pale paint. They remain in group 4.

## Batch 3. Running gear, player weapons and later decks

**Scope** 112 complete six-file replacements, including two revisions to the first Cistern set. This adds 110 new names to the previous 78 for a total of 188. The historical groups below retain their original ordering. Use the batch inventories to select imports.

The running gear keeps the original hinge barrels, shoe profile, wheel radii and guide locations. The ploughs use service enamel between the ribs, with the cutting edge, pin heads and warning panels left out of the paint mask. Wheel rings have radial tooling and tyre mould lines. The crawler uses individual upper panels and fasteners.

The action and barrel shapes still identify the six builds. Survey has a raised bolt handle, Witness a bridge and underslung rod, Cistern a jacket, Water Works the paired cam covers and longitudinal ribs, Handbill two ports and Print Run a five-port bank. The last two use small fixed brick-red identifiers. The scope has a knurled adjustment cap. The loop uses swept copper returns, hexagonal unions and a graduated pressure gauge with figures and units. The 7.62 plates, capacity numbers, sight glass and moving indicators are protected. The jig and die reserve both original upper atlas rows for the packet material overrides. The line, tower and train signs use the original artwork.

### Batch 3 delivery

**Running gear and bow (21)**  `BW_Bogie`, `BW_BigWheel`, `BW_SmallWheel`, `BW_Link`, `BW_Plough_L`, `BW_Plough_R`, `BW2_SidePlough_L`, `BW2_SidePlough_R`, `BW3_SidePlough_L`, `BW3_SidePlough_R`, `BW3_Crawler`, `BW3_Outrigger`, `BW_Reverse_Lamp`, `BW2_BlankingPlate`, `BW2_Intake_M`, `BW2_Scaffold`, `BW2_Scaffold_L`, `BW2_Pad`, `BW3_Plot`, `City_Trunk`, `City_Stand`

**Player gun modules (24)**  `SV_762_A1_Action`, `SV_762_A1_Barrel`, `SV_762_A2_Action`, `SV_762_A2_Barrel`, `SV_762_B2_Action`, `SV_762_B2_Barrel`, `SV_762_C1_Action`, `SV_762_C1_Barrel`, `SV_762_C2_Action`, `SV_762_C2_Barrel`, `SV_Mount_Brake`, `SV_Mount_Snap`, `SV_Trip_Cam`, `SV_Trip_Governor`, `SV_Sight_Twin`, `SV_Sight_Scanner`, `SV_Feed_Stick`, `SV_Feed_Drum`, `SV_Cool_Fins`, `SV_Cool_Sink`, `SV_End_Plain`, `SV_End_Inductor`, `SV_Sight_Scope`, `SV_Cool_Loop`

**Hand tools, salvage and cart (16)**  `SV_HandJig`, `SV_DieHead`, `SV_ReturnBin`, `SV_ReturnRack`, `SV_BenchVise`, `SV_TestStand`, `SV_SortGate`, `SV_Grab_Head`, `SV_Grab_Hopper`, `SV_Grab_Jaw`, `SV_Grab_JawL`, `SV_Grab_Rest`, `AmmoHopper`, `Cart_Body`, `Cart_Steer`, `Cart_Wheel`

**Crane (15)**  `BW2_Crane_Boom`, `BW2_Crane_Bridge`, `BW2_Crane_Bridge2`, `BW2_Crane_Head`, `BW2_Crane_Hook`, `BW2_Crane_Jacks`, `BW2_Crane_Rail`, `BW2_Crane_Rods`, `BW2_Crane_Stands`, `BW2_Crane_Trolley`, `BW3_Crane_Boom_Tip`, `BW3_Crane_Leg`, `BW3_Crane_Rod`, `BW3_Crane_Sleeve`, `BW3_Crane_Stop`

**Bridge, silo, edge belts, Works and Upstairs (36)**  `BT_Base`, `BT_Tower`, `BT_Wheelhouse`, `BT_Mast`, `BT_Lamp`, `BT_Dish`, `BW2_Silo`, `BW2_Edge2_100`, `BW2_Edge2_Turn`, `WK_Press`, `WK_Press_Ram`, `WK_Press_Wheel`, `WK_Assembly`, `WK_Assembly_Arm`, `WK_Assembly_Fore`, `WK_Receiver`, `WK_Drum`, `WK_Barrel_Long`, `WK_Barrel_Short`, `WK_Pocket`, `UP_Bench`, `UP_Bunting`, `UP_Cradle`, `UP_Davit`, `UP_Gallery`, `UP_Gallery_End`, `UP_Gallery_Rail`, `UP_Lift`, `UP_Planter`, `UP_PostBox`, `UP_Sign`, `UP_StreetLamp`, `UP_Train_Claw`, `UP_Train_Loco`, `UP_Train_Wagon`, `UP_Trough`

### Build and review batch 3

Run from the project root. Keep the builds in numerical order when rebuilding all batches, so the revised Cistern sight and cooling loop are installed last. The launcher uses one background Blender process with factory settings, no audio, idle priority and three threads. The rasterizer uses at most two OpenCV threads while Blender waits.

```
python -B Art/Blender/match_run.py batch3 baseline
python -B Art/Blender/match_run.py batch3 all
python -B Art/Blender/match_batch3_metrics.py
python -B Art/Blender/match_run.py batch3_check all
python -B Art/Blender/match_run.py batch3_proof all
```

The build accepts `gear`, `weapons`, `tools`, `crane`, `more` or exact names. Add `test` for geometry only. Each folder is staged on the same volume, reimported, checked and published as a unit. The previous folder stays in the temporary staging directory. The measurements are in Blender-local centimetres unless a field gives other units.

[Source measurements](../Art/Concepts/MatchGuns/batch3_baseline.json) / [Export inventory](../Art/Concepts/MatchGuns/batch3_inventory.csv) / [Clearances](../Art/Concepts/MatchGuns/batch3_clearance.json)

### Batch 3 comparisons

The track views share the finished flank. The gun row uses the original 1917 at the left, then Survey, Witness, Cistern, Water Works, Handbill and Print Run. Display blocks align the bores. The crane is the third-stage assembly with the telescope partly extended. Before and after use the same neutral daylight, AgX, camera and part transforms.

| View | Source | Refit |
|---|---|---|
| Running gear and plough | [Before](../Art/Concepts/MatchGuns/batch3_running_before.png) | [After](../Art/Concepts/MatchGuns/batch3_running_after.png) |
| Gun families | [Before](../Art/Concepts/MatchGuns/batch3_guns_before.png) | [After](../Art/Concepts/MatchGuns/batch3_guns_after.png) |
| Crane | [Before](../Art/Concepts/MatchGuns/batch3_crane_before.png) | [After](../Art/Concepts/MatchGuns/batch3_crane_after.png) |
| Yard cart | [Before](../Art/Concepts/MatchGuns/batch3_cart_before.png) | [After](../Art/Concepts/MatchGuns/batch3_cart_after.png) |
| Cistern close-up | [Before](../Art/Concepts/MatchGuns/batch3_detail_before.png) | [After](../Art/Concepts/MatchGuns/batch3_detail_after.png) |

### Batch 3 checks and limits

* The 112 FBXs retain their pivot frames, material names and single slot, UV set and colour attributes. No dimensions changed intentionally. The largest absolute bound difference is 0.000261 cm on `BW3_SidePlough_L`. Each directory contains its FBX and five maps. There are 84 sets at 2K and 28 at 1K. The exposed steel of `BW_Link` and fixed post-office red of `UP_PostBox` have zero masks. The complete export audit checks degenerate faces, coincident triangles, UV area, channel exclusivity, PNG formats and the jig and die stamp pixels.
* The link retains all 516 triangles and its original positions. Pitch is 506.005 mm over 28 links and 506.000 mm over 146. All 133,632 tread coverage rays hit. The peak hinge offset is 24.594 mm against 41.5 mm available. Big, small and cart wheel radii remain 1,218, 450 and 380 mm. Their respective counts are 5,872, 3,664 and 13,072 triangles.
* All 10,206 valid gun configurations passed over 41 elevations from -20 to +20 degrees. The solver groups 418,446 cases into 1,195 distinct pairs and 225 mount sweeps. The station test traced 700,608 rays. On the lower deck the legacy feet at 15 and 20 cm clear the rail. At 25 cm four placements overlap the rail and at 35 cm sixteen do. Keep the existing placement and firing restrictions. The continuous yaw checks cover 31 degrees either side with ports up to 4.4 cm off axis and 41 degrees either side on axis.
* All 118,272 floor comparisons and 6,120 belt probes passed. The five telescoping crane pairs stayed clear in 221 poses. Across all ten crane pairs the sweep found no new contact poses. The same comparison covered 128 cart wheel poses, 128 bogie wheel poses and 101 die positions. Axles, rollers and guides already touch by design, so these comparisons cannot rule out a change in penetration depth at an existing contact. Both grab jaws, tower, Works and Upstairs also passed their production motion and fit checks.
* The combined triangle count is 415,858 against 372,978 in the originals, an increase of 11.5%. All 112 meshes passed their individual caps. The FBX and map checks found no degenerate or duplicate triangles, invalid UVs or overlapping mask channels.
* The octagonal wheelhouse plates now use shorter UV sections for a mesh median of 481 px/m. Eleven area-weighted medians still fall below the 300 px/m broad-plate target. They are `BW3_Crane_Rod` 150, `BT_Base` 176, `BW2_Crane_Jacks` 197, `AmmoHopper` 234, `BW2_Crane_Stands` 243, `BW3_Outrigger` 248, `BW2_Edge2_Turn` 268, `WK_Press` 268, `UP_Davit` 272, `SV_Grab_JawL` 279, `BW_Bogie` 292. Long hydraulic parts and the base look softer at close range. On the Cistern, the copper returns still show eight-sided sections and the scope silhouette remains angular. The backing under the eyepiece is recessed to prevent flicker without moving the glass.
* This batch leaves every separate lens, moving surface, the existing Upstairs ladders, the 1917 reference and the other Cistern modules alone. The proof views use exported models. No game, editor, import or in-engine five-metre readability test was run.

## Rollout by exposure

The original inventory had 523 source folders, 20 in the first pass, 61 locked references and 442 remaining. Batch 2 reviewed another 78 of those 442, leaving 364 unreviewed. Each name below is an exact export folder. Crowd, Guard and Zombie include every rig, variant, animation and LOD in their folders. Keep those rigs and motion data intact. Priorities are an art estimate from the deck route and phase order. Confirm actual use before spending time on legacy sets.

G means model and maps. M means retain the FBX and only update maps where the comparison warrants it. Treat M as a review ceiling for existing weapons, characters, glass and lenses. Keep shared treatment stamp addresses and the emissive overrides.

### 1. Walk, sorting line and immediate neighbours (59)

**G**  `BW_Belt50`, `BW_BeltEnd`, `BW_BeltLeft`, `BW_BeltRight`, `BW_BeltUp`, `BW_Board`, `BW_Chute_A`, `BW_Chute_B`, `BW_Crate`, `BW_Dock`, `BW_EdgeTurn`, `BW_Feed`, `BW_Intake_L`, `BW_Intake_R`, `BW_PartBox`, `BW_Picker`, `BW_Picker_Head`, `BW_Rails_3`, `BW_Rails_4`, `City_Bench`, `City_Depot`, `City_House`, `City_Pad`, `City_Shoe`, `Courier_Bin`, `Courier_Fan`, `Courier_Skiff`, `Dress_Bench`, `Dress_Bin`, `Dress_Board`, `Dress_Chair`, `Dress_Chest`, `Dress_Cone`, `Dress_Crates`, `Dress_Generator`, `Dress_Jack`

**M**  `BW_Belt50_Surface`, `BW_BeltLeft_Surface`, `BW_BeltRight_Surface`, `BW_BeltUp_Surface`, `BW_Crate_Lid`, `BW_Dock_Lever`, `BW_EdgeTurn_Surface`, `BW_Feed_Window`, `BW_Intake_L_Surface`, `BW_Intake_R_Surface`, `BW_Picker_Lens`, `Courier_Skiff_Lens`, `Dress_Brass`, `Dress_Broken`, `Dress_Cans`, `Dress_Coil`, `Dress_Drain`, `Dress_Paint`, `Dress_Sign`, `Dress_Spill`, `Dress_Sweep`, `Dress_Tarp`, `Dress_Tea`

### 2. Close equipment, cargo and alternative builds (99)

**G**  `AmmoHopper`, `Bucket`, `Bucket_Handle`, `ReadyRack`, `SV_762_A1_Action`, `SV_762_A1_Barrel`, `SV_762_A2_Action`, `SV_762_A2_Barrel`, `SV_762_B2_Action`, `SV_762_B2_Barrel`, `SV_762_C1_Action`, `SV_762_C1_Barrel`, `SV_762_C2_Action`, `SV_762_C2_Barrel`, `SV_BenchVise`, `SV_Cool_Fins`, `SV_Cool_Sink`, `SV_End_Inductor`, `SV_End_Plain`, `SV_Feed_Drum`, `SV_Feed_Stick`, `SV_Grab_Head`, `SV_Grab_Hopper`, `SV_Grab_Jaw`, `SV_Grab_JawL`, `SV_Grab_Rest`, `SV_HandJig`, `SV_Mount_Brake`, `SV_Mount_Snap`, `SV_ReturnBin`, `SV_ReturnRack`, `SV_Sight_Scanner`, `SV_Sight_Twin`, `SV_TestStand`, `SV_Trip_Cam`, `SV_Trip_Governor`, `ScrapBin`, `Turret_Clamp_T1`, `Turret_Clamp_T2`, `Turret_Clamp_T3`, `WK_Assembly`, `WK_Assembly_Arm`, `WK_Assembly_Fore`, `WK_Press`, `WK_Press_Ram`, `WK_Press_Wheel`, `WK_Receiver`

**M**  `Ammo_12ga`, `Ammo_40mm`, `Ammo_50`, `Ammo_556`, `Ammo_762`, `Ammo_9mm`, `Ammo_Junk`, `Ammo_Rail`, `Bare_12ga`, `Bare_556`, `Bare_9mm`, `Case_12ga`, `Case_40mm`, `Case_50`, `Case_556`, `Case_762`, `Case_9mm`, `Hand_Bucket`, `Hand_Turret762_R`, `Hand_Turret_L`, `Hand_Turret_R`, `Heap_12ga`, `Heap_40mm`, `Heap_50`, `Heap_556`, `Heap_762`, `Heap_9mm`, `Heap_Rail`, `Issue_12ga`, `Issue_556`, `Issue_9mm`, `Rounds_12ga`, `Rounds_40mm`, `Rounds_50`, `Rounds_556`, `Rounds_762`, `Rounds_9mm`, `Rounds_Junk`, `Rounds_Rail`, `SV_Angle`, `SV_DieHead`, `SV_PacketFlag`, `SV_SortGate`, `SV_Spool`, `SV_ToolRoll`, `Turret_Clamp_Stripe`, `WK_Assembly_Lens`, `WK_Barrel_Long`, `WK_Barrel_Short`, `WK_Drum`, `WK_Pocket`, `WK_Press_Lens`

### 3. Later decks and access (60)

**G**  `BT_Base`, `BT_Dish`, `BT_Ladder_Low`, `BT_Ladder_Mid`, `BT_Ladder_Top`, `BT_Lamp`, `BT_Mast`, `BT_Tower`, `BT_Wheelhouse`, `BW2_BlankingPlate`, `BW2_Edge2_100`, `BW2_Edge2_Turn`, `BW2_Hull`, `BW2_Intake_M`, `BW2_Nose`, `BW2_Pad`, `BW2_Rails`, `BW2_Silo`, `BW3_Flank_L`, `BW3_Flank_R`, `BW3_Hull`, `BW3_Nose`, `BW3_Outrigger`, `BW3_Plot`, `BW3_Rails`, `BW_Ladder_Low`, `BW_Ladder_Mid`, `BW_Ladder_Top`, `BW_PadArm`, `BW_Ramp_1`, `BW_Ramp_4`, `BW_Stair_1`, `BW_Stair_4`, `BW_Stair_Gate`, `UP_Bench`, `UP_Cradle`, `UP_Davit`, `UP_Gallery`, `UP_Gallery_End`, `UP_Gallery_Rail`, `UP_Ladder_Low`, `UP_Ladder_Mid`, `UP_Ladder_Top`, `UP_Lift`, `UP_PostBox`, `UP_Sign`, `UP_StreetLamp`, `UP_Trough`

**M**  `BT_Flag`, `BT_Lamp_Lens`, `BT_Lens`, `BW2_Edge2_100_Surface_A`, `BW2_Edge2_100_Surface_B`, `BW2_Edge2_Turn_Surface_A`, `BW2_Edge2_Turn_Surface_B`, `BW2_Intake_M_Surface`, `BW2_Silo_Fill`, `UP_Bunting`, `UP_Planter`, `UP_StreetLamp_Lens`

### 4. Ship silhouette, approaches and running gear (60)

**G**  `BW2_BigSkiff`, `BW2_BigSkiff_Fan`, `BW2_Crane_Boom`, `BW2_Crane_Bridge`, `BW2_Crane_Bridge2`, `BW2_Crane_Head`, `BW2_Crane_Rail`, `BW2_Crane_Stands`, `BW2_Crane_Trolley`, `BW2_Scaffold`, `BW2_Scaffold_L`, `BW2_Section`, `BW2_SidePlough_L`, `BW2_SidePlough_R`, `BW3_Crane_Boom_Tip`, `BW3_Crane_Leg`, `BW3_Crane_Sleeve`, `BW3_Crane_Stop`, `BW3_Crawler`, `BW3_SidePlough_L`, `BW3_SidePlough_R`, `BW_Bogie`, `BW_Down_Base`, `BW_Down_Gun`, `BW_Down_Yoke`, `BW_Plough_L`, `BW_Plough_R`, `BW_Reverse_Lamp`, `Cart_Body`, `Cart_Steer`, `City_Hull`, `City_Ramp`, `City_Stairs`, `City_Stand`, `City_Trunk`, `Fuel_Drum`, `Fuel_Pump`, `LightMast`, `Parts_Crate`, `UP_Train_Claw`, `UP_Train_Loco`, `UP_Train_Wagon`

**M**  `BW2_BigSkiff_Lens`, `BW2_Crane_Hook`, `BW2_Crane_Jacks`, `BW2_Crane_Rods`, `BW3_Crane_Rod`, `BW_BigWheel`, `BW_Link`, `BW_Reverse_Lamp_Lens`, `BW_SmallWheel`, `Cart_Wheel`, `City_Track`, `City_Trunk_Surface`, `Emp_Cart`, `Emp_Rail`, `Fuel_Pump_Lens`, `LightMast_Lens`, `Parts_Crate_Lens`, `UP_Train_Lens`

### 5. Horde, crew and roadside (67)

**G**  `Barrel`, `Baths`, `Bus_Wreck`, `CarWreck`, `Container`, `FK_Chemist`, `FK_Gunsmith`, `FK_Hole`, `FK_Kiosk`, `FK_Pawn`, `FK_Signal`, `FK_Welder`, `FencePanel`, `Overpass`, `Pylon`, `R2_Bank`, `R2_Cinema`, `R2_Gate`, `R2_Gate_Leaf_L`, `R2_Gate_Leaf_R`, `R2_Gate_Piers`, `R2_Hotel`, `R2_Lamp`, `R2_Store`, `R2_Tram`, `RR_Guild`, `RR_Hull`, `RR_Pirate`, `RR_Turret`, `RR_Turret_Gun`, `RR_Wreck`, `Shed`, `Water_Tower`

**M**  `Crowd`, `DeadTree_A`, `DeadTree_B`, `Debris_A`, `FK_Chemist_Lens`, `FK_Gunsmith_Lens`, `FK_Kiosk_Lens`, `FK_Pawn_Lens`, `FK_Signal_Lens`, `FK_Welder_Lens`, `Grass_A`, `Grass_B`, `Grass_C`, `Ground_Field`, `Ground_Yard`, `Guard`, `Pallet`, `PileGround_L0`, `PileGround_L1`, `PileGround_L2`, `Pile_L0`, `Pile_L1`, `Pile_L2`, `RR_Guild_Lens`, `RR_Link`, `RR_Pirate_Lens`, `RR_Wheel`, `Rock_A`, `Rock_B`, `Ruin_A`, `Ruin_B`, `Ruin_C`, `Shed_Glass`, `Zombie`

### 6. Other installations, vehicles and legacy kits (97)

**G**  `Bay`, `BayFeed`, `Beacon`, `Belt`, `BeltCorner`, `BeltGate`, `BeltGate_Arm`, `BeltIncline`, `BeltSplit`, `BeltSplit_Plate`, `BeltTile`, `BeltTurn`, `Crane_Base`, `Crane_ClawL`, `Crane_ClawR`, `Crane_GrabTop`, `Crane_Jib`, `Crane_Trolley`, `Digger_Spout`, `Hopper`, `Hopper_Gate`, `Hopper_MotorWeight`, `Lift`, `Platform`, `Sorter`, `Sorter_Beacon`, `Terminal`, `Wall_Floodlight`, `Wall_PA`, `Wall_T1`, `Wall_T2`, `Wall_T3`, `Wall_WalkOpen`, `Wall_Walkway`

**M**  `Beacon_Lens`, `BeltCorner_Surface`, `BeltGate_Lens`, `BeltIncline_Surface`, `BeltTile_Surface`, `BeltTurn_Surface`, `Belt_Surface`, `Crane_Cable`, `GL40_Barrel`, `GL40_Drum`, `GL40_Gun`, `GL40_Kit2`, `GL40_Kit3`, `GL40_Mount`, `GL40_Yoke`, `GS_40_Barrels`, `GS_40_Gun`, `GS_40_Yoke`, `GS_50_Barrels`, `GS_50_Gun`, `GS_50_Yoke`, `GS_Chute`, `GS_Drum`, `HeavyGun_Barrel`, `HeavyGun_Base`, `HeavyGun_Belt`, `HeavyGun_Body`, `HeavyGun_Kit2`, `HeavyGun_Kit3`, `HeavyGun_Yoke`, `Hose`, `HoseTube`, `MG762_Belt`, `MG762_Gun`, `MG762_Kit2`, `MG762_Kit3`, `MG762_Mount`, `MG762_Nest`, `MG762_Strut`, `Metal_Painted`, `Rail_Coils`, `Rail_Gun`, `Rail_Kit2`, `Rail_Kit3`, `Rail_Mount`, `Rail_Rack`, `Rail_Yoke`, `Rifle`, `Rifle_Kit2`, `Rifle_Kit3`, `Rifle_Mag`, `SMG`, `SMG_Bolt`, `SMG_Kit2`, `SMG_Kit2_Mag`, `SMG_Kit3`, `SMG_Mag`, `Shotgun`, `Shotgun_Kit2`, `Shotgun_Kit3`, `Shotgun_Pump`, `Terminal_Screen`, `Wall_Wire`
