# The weighbridge

Breakwater is a town that can be weighed with its sole resident still aboard. Every screen comes from the public works office that certified it. The office has a two-colour press, a set of steel dies and a remarkably casual attitude to ammunition.

The title is a painted steel gate against the live street. A purpose-drawn, condensed WRONG CALIBER mark fills the gate, with clipped corners, stencil cuts and a gold second line. A small municipal mark echoes the scoops. An amber selector engages one row at a time. On the other side of the glass the crawler gets its own builder's plate. Keep the sky, scoops and tracks clear. Pause is the same gate with a brake notice and the current trip figures.

The first choice puts three printed ammunition sleeves under the inspection light. The drawings are the identifiers. Long bottleneck case, round-nosed pistol cartridge, ribbed hull with brass foot. Every sleeve carries only what it issues. Selecting a sleeve raises its contents, sets the ink colour and engages the shoe at its base.

Settings is a calibration sheet alongside the driving instructions. Requisitions is a parts book with thumb tabs, live prices and an illustrated inspection window. The pump punches out a fuel docket, then closes the account with a stamp. All numbers belong to the current run.

The movement comes from machinery. The gate seats, the selector slides, the edge chain advances, a purchase trips the indicator. Motion uses real time through pause. The controls stay in their final positions, with no input lockout. Any key or click finishes the entrance. Reduce motion parks the machinery. The illustrations and lettering are procedural Slate geometry, so the package needs no external files or font imports.

## Integration

- CityHud.cpp includes CityMenu.h and constructs `ChildSlot[SNew(SWCCityMenu).Game(GM)]` in SWCCityHud::Construct. The original panel functions are unused. The gameplay painter is unchanged.
- CityMode.cpp includes CityMenu.h and adds MenuClick beside ClickAt. The existing Clicks route calls SWCCityMenu::Where through MenuClick for Start, 9mm, Sorter and Resume. It still sends pointer events through Slate.
- To add an order board, extend ECityPage and the Stop, Layout, Activate and OnPaint switches in CityMenu.cpp. For another shop tab, append to Departments and assign its Column in BuildShop. Each tab has space for six visible rows. Prices, visibility, availability and purchases stay with the city.
- The only new setting is `[WrongCaliber] ReduceMotion` in GGameUserSettingsIni, default off. The optional `-wcmenuperf` flag logs game-thread widget Tick and OnPaint in blocks of 30 visible frames.


## In-game checks

The 1080p proof and 720p revision are under `Saved/Shots2/menuProofA` and `menuProofB`. The first revision added the paper feed, moving shadows, salvage empty state and slider hit limits. The second cut a clearer W, enlarged the control hints, added scale ticks, varied turret elevations and made the purchase prompt clickable.

The final page sets use `Saved/Shots2/menu1080`, `menu720`, `menu1440` and `menuWide`. Each has p1_title, p2_settings, p3_pick, p4_shop, p5_pause and p6_report PNGs. Extra captures in `menuKeys` show the slug, motion switch, turrets and empty bench. Hidden runs use -nosound, so the captured volume is zero.

The temporary keyboard route passed 16 checks in `Saved/Logs/menuKeys.log` and was removed before the final build. The installed -wcclick route passed all 12 checks through Resume in `Saved/Logs/menuClick.log`. The existing Nanite warnings on the translucent build ghost also appear during that run.

In the 1080p page walk without screenshots, `Saved/Logs/menuTiming.log` recorded 2,610 visible frames in complete 30-frame blocks. Per-page block means averaged 0.063 to 0.107 ms for Tick plus OnPaint. The worst sample was 4.535 ms. The 1 ms budget held on average and was exceeded on individual frames. The game reported worst whole frames of 201.9 ms and 39.4 ms in successive ten-second windows. This scope excludes GPU work, Slate batching, input callbacks, level loads and graphics settings application. It cannot certify a whole-game hitch limit.
