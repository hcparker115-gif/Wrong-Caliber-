# Optimization log

One round after each milestone: measure, fix the worst offender, write it down.
Measure with `Tools/run.sh prof 40 -wcfresh -wcgive=4 -wcshots=17 -wctour2 -wcstress=1500 -wcprofile` (W=2560 H=1440), then `python Tools/prof.py Saved/prof.out .5`.

## Round 1, 2026-12-29 (RTX 5070 Ti, 2560x1440, 1,500 zombies alive, everything on Epic)

| | Before | After |
|---|---:|---:|
| GPU time, yard view | 11.1 ms | 6.6 ms |
| Frame rate, yard view | about 117 fps | about 168 fps |
| Frame rate, turret and horde views (screenshots being taken) | 77-95 fps | 135-142 fps |
| Packaged demo on disk | 1,646 MB | 1,041 MB (1,095 MB after the depot corner was added) |
| Memory, packaged game (1080p, about 250 zombies) | 1.8-2.0 GB | not remeasured |

* Moving parts and all instanced rounds were in the distance fields and the Lumen surface cache, which were rebuilt every frame (2.5 ms and 2.1 ms). They are now left out of both; screen traces light them.
* The demo is packaged as Shipping without debug symbols (the .pdb alone was 392 MB).
* Unused Android, neural-network and media plugins are switched off.

Left for later: shadow depths (1.7 ms) and temporal upscaling (0.9 ms) are now the biggest single costs. Textures are about 90% of the download; 2K maps on small props are the first place to cut.
