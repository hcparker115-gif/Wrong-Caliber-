# Model rules (shared by Claude and GPT)

Target look: `C:/Users/hcpar/.t3/scratch/2026-12-29-ok-do-me-a-favor-4fd51a9a/art/C-yard.jpg` and `C-gun.jpg`.
Grubby, grounded, heavily used industrial realism. The game never winks; the joke is that nobody mentions the zombies.

1. Everything is made by script in `Art/Blender/<asset>.py` using `wckit.py`. Original designs, no real brands or logos.
2. Meters, Z up, true size. Forward is +X. Origin on the ground at the mounting point.
3. Detail in this order: silhouette, then secondary shapes (housings, ribs, brackets), then fasteners, welds, cables, hinges, then
   surface wear. A box with noise on it is not a finished model. Every part must look like it was made, bolted on and used.
4. Things that move are separate assets sharing one origin convention (barrel, turntable, flap, wheel), so Unreal can animate them.
   Name them `<Asset>_<Part>` and note the pivot in the script header.
5. A weapon shows ONLY its own ammunition. Mixed rounds appear only between the pile and the sorter.
6. Unreal uses Nanite for static models: up to about 150k triangles for a hero prop, 40k for a repeated one.
7. Refine by looking. Render a full view and a close-up, READ the images, list the three weakest things, fix them, repeat.
   At least three rounds. Keep the final renders as `Art/Renders/<asset>.jpg` and `<asset>_close.jpg`.
8. When done: `bake()` at 2048 (4096 for hero props) and `export()`. Re-render once from the baked material to prove the bake works.
9. Do not edit `wckit.py` or another asset's script. If the kit lacks something, put a helper in your own script and mention it.
