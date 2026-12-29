# The weighbridge

Breakwater is a town that can be weighed with its sole resident still aboard. Every screen comes from the public works office that certified it. The office has a two-colour press, a set of steel dies and a remarkably casual attitude to ammunition.

The title is a painted steel gate against the live street. A purpose-drawn, condensed WRONG CALIBER mark fills the gate, with clipped corners, stencil cuts and a gold second line. A small municipal mark echoes the scoops. An amber selector engages one row at a time. On the other side of the glass the crawler gets its own builder's plate. Keep the sky, scoops and tracks clear. Pause is the same gate with a brake notice and the current trip figures.

The first choice puts three printed ammunition sleeves under the inspection light. The drawings are the identifiers. Long bottleneck case, round-nosed pistol cartridge, ribbed hull with brass foot. Every sleeve carries only what it issues. Selecting a sleeve raises its contents, sets the ink colour and engages the shoe at its base.

Settings is a calibration sheet alongside the driving instructions. Requisitions is a parts book with thumb tabs, live prices and an illustrated inspection window. The pump punches out a fuel docket, then closes the account with a stamp. All numbers belong to the current run.

The movement comes from machinery. The gate seats, the selector slides, the ruler advances, a purchase trips the indicator. Motion uses real time through pause. The controls stay in their final positions, with no input lockout. Any key or click finishes the entrance. Reduce motion parks the machinery. The illustrations and lettering are procedural Slate geometry, so the package needs no external files or font imports.

## Integration

- In CityHud.cpp replace only the panel construction in Construct with one SWCCityMenu child and include CityMenu.h. Leave gameplay painting untouched.
- In CityMode.cpp use SWCCityMenu::Where for the four menu targets in Clicks. Retain the actual Slate pointer and key path.
- Add a new page alongside the page layout and draw switches in CityMenu.cpp. Extend the requisitions section names and assign the matching Column in BuildShop. Prices, visibility, availability and purchases stay with the city.

