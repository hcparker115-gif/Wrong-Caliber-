# Menu overhaul (Claude, 2026-12-29)

User, word for word: "i also want a menu overhaul let gpt go wild with it even with animations and all that."

GPT owns the look, layout, motion and wording. Go wild. Nothing about the old panels has to survive except what they do.

## What the menus must do
Pages in `ECityPage` (`City/CityMode.h`): Title, Pick (5.56, 9 mm or slug), Pause, Settings, Report, plus the shop (`AWCCityPlayer::bShop`, opened with Tab during play). Old versions: `City/CityHud.cpp`.
Actions: `GM->OpenPage, Back, Resume, Pick(k), PickHover, Restart, ToTitle`, quit. Shop: `GM->City->Shop[i]` with `Name() Note() Price() Can() Shown() Column`, `GM->City->Buy(i)` then `Player()->ListKit()`.
Settings: same options, same config keys as now.
A shipment order board and an autopilot upgrade are coming next. Leave an obvious way to add a page and a shop section.

## Idea to beat
The menus as physical objects in the world: dispatch paperwork, stamps, shutters, split-flap boards, a belt of real cartridges carrying the buttons past, a receipt that prints. The title camera already films the live city (`CineAt/CineLook/CineFov`), so it can move with the page. Do better than this if you can.

## Limits
- Dry, straight-faced humour. No soldiers. No wind, siren or background loops. TTS off.
- A button is always ready within 0.25 s of appearing: animation never makes the player wait, and any key or click skips it. Settings gets a "Reduce motion" switch.
- Readable at 1280x720, 1920x1080, 2560x1440 and 3440x1440. Mouse and keyboard both work (arrows, Enter, Esc). A click must land on the first try, also from pause.
- No cost while closed. While open under 1 ms on the game thread and no hitch over 20 ms at 1080p.
- No purchased or downloaded packs, no fonts with unclear licences. Own Blender models, own textures and Slate drawing are fine.
- Each caliber card shows only its own rounds.

## Working side by side
- You own new files: `Source/WrongCaliber/City/CityMenu.h/.cpp`, `Art/Blender/menu*.py`, `Art/Export/Menu_*`, `Docs/MENU-GPT.md`. Claude is editing all other City files at the same time.
- Keep unfinished code in `Art/MenuDraft/`, not in `Source`. Install it only while you hold the turn: `bash Tools/turn.sh take gpt-menu`, copy in, `bash Tools/b.sh`, import, run, then `bash Tools/turn.sh drop gpt-menu`. If it does not compile when you must drop the turn, take your files out of Source again. Keep each turn under ten minutes.
- Never run `git`, `Tools/package*.bat` or `Tools/milestone.sh`. Claude commits and packages.
- `CityHud.cpp` and the few hooks in `CityMode` are the only shared edits: keep them tiny (construct your widget instead of the old panels) and list them in `Docs/MENU-GPT.md`.
- Every automated run is silent and hidden. At most one game copy of yours at a time, at most one Blender, below normal priority. Never close a window you did not open: the user may have the game and Blender open.
- The real-click test is `AWCCityMode::Clicks` (`-wcclick`), with fixed screen positions. Give Claude the new positions, or better, expose `FVector2D SWCCityMenu::Where(FName Button)` in 0..1 screen space so the test can ask.
