# Wrong Caliber

You live on Breakwater, a town on tracks that crawls across a country buried in loose ammunition. Scoop it up, sort it by caliber, and feed the right rounds to the right automatic guns before the visitors get over the rail.

Unreal Engine 5.9, C++. All models and textures are made for this game in Blender with the scripts in `Art/Blender`.

## What is in here

| Folder | |
|---|---|
| `Source/WrongCaliber/City` | the moving town: ship, belts, guns, crane, rival rigs, saving, menus, paint |
| `Source/WrongCaliber/Game`, `Rules` | shared weapons, effects and the rules they run on |
| `Config`, `Content/Data` | settings and data |
| `Tools` | build, import, test and packaging scripts |
| `Docs` | design notes. Start with `BREAKWATER-20.md` |
| `Art/Blender` | the scripts that build the models |

`Content/WC` holds the imported art, about 7 GB, in Git LFS. Install [Git LFS](https://git-lfs.com) before cloning, or the art arrives as small text files. It is refreshed at milestones, not at every change.

**Not in here:** the original exports from Blender and the concept pictures (`Art/Export`, `Art/ExportMatch`, `Art/Concepts`, about 12 GB). They are only needed to import art again.

## Building

Needs Unreal Engine 5.9, Visual Studio 2022 with the C++ game workload, Python 3, and Git Bash.

```
bash Tools/b.sh                        # compile
bash Tools/i.sh                        # import art that is missing
bash Tools/t.sh p1 70 PAINT -wccal=1 -wcpaint    # one check: name, seconds, word to look for, flags
bash Tools/milestone.sh m17 DemoCity   # package, then check the packaged game
```
