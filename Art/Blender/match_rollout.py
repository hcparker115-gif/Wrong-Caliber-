"""Regenerate the exact, non-overlapping rollout appendix from the source export tree."""
from pathlib import Path
import json,re
root=Path(__file__).resolve().parents[2]
art=root/'Art'
done=set(json.loads((art/'Concepts/MatchGuns/baseline.json').read_text()))
exports={p.name for p in (art/'Export').iterdir() if p.is_dir()}
frozen={n for n in exports if n.startswith(('EmpWater_','EmpAir_','EmpRotary_','Auto_','H9_','H556_','H12_'))}
done-=frozen
assert len(done)==20 and done<=exports
left=exports-done-frozen
rules=[
 ('Walk, sorting line and immediate neighbours',r'BW_(Rails|Belt|Edge|Picker|Intake|Chute|Feed|Board|Dock|Crate|PartBox)|City_(House|Depot|Pad|Bench|Shoe)|Dress_|Courier_'),
 ('Close equipment, cargo and alternative builds',r'SV_|WK_|Ammo|Rounds|Heap_|Case_|Hand_|Bare_|Issue_|Bucket|ScrapBin|ReadyRack|Turret_Clamp'),
 ('Later decks and access',r'BW[23]_(Hull|Rails|Edge|Intake|Nose|Flank|Plot|Outrigger|Pad|Silo|Blanking)|BT_|UP_(?!Train)|BW_(Stair|Ladder|Ramp|PadArm)'),
 ('Ship silhouette, approaches and running gear',r'BW|UP_Train|Cart_|Emp_|City_|Fuel_|Parts_|LightMast'),
 ('Horde, crew and roadside',r'Crowd|Zombie|Guard|RR_|FK_|R2_|Ground_|Pile|Grass_|DeadTree|Rock_|Ruin|Pylon|Water_|Overpass|Baths|CarWreck|Bus_Wreck|Debris|Container|FencePanel|Barrel|Pallet|Shed'),
 ('Other installations, vehicles and legacy kits',r'.*')]
# Proposed scope. Preserve the sockets, rigs, scroll ribbons and instance-only material switches.
maps=r'_Surface|_Lens$|_Fill$|_Window$|_Screen$|_Cable$|_Rods?$|_Flag$|_Wire$|_Glass$|^Dress_(Brass|Cans|Spill|Sweep|Tarp|Tea|Paint|Coil|Sign|Drain|Broken)|^(Ammo_|Rounds_|Case_|Heap_|Hand_|Bare_|Issue_|Ground_|Pile|Grass_|DeadTree|Rock_|Debris|Hose|Metal_|Guard|Zombie|Crowd|Rifle|SMG|Shotgun|GL40_|MG762_|GS_|Rail_|HeavyGun_|Emp_|Turret_Clamp_Stripe)|^SV_(Angle|Spool|ToolRoll|PacketFlag|DieHead|SortGate)|^BW_(Link|SmallWheel|BigWheel|Dock_Lever|Crate_Lid)|^BW2_(Crane_Jacks|Crane_Hook)|^RR_(Link|Wheel)|^Cart_Wheel|^UP_(Bunting|Planter)|^WK_(Barrel|Pocket|Drum)|^City_Track|^Ruin_|^Pallet$'
def code(seq):return ', '.join('`'+n+'`' for n in sorted(seq))
lines=['## Rollout by exposure','',f'{len(exports)} source folders, {len(done)} in this pass, {len(frozen)} locked references and {len(left)} remaining. Each name below is an exact export folder. Crowd, Guard and Zombie include every rig, variant, animation and LOD in their folders. Keep those rigs and motion data intact. Priorities are an art estimate from the deck route and phase order. Confirm actual use before spending time on legacy sets.','',
       'G means model and maps. M means retain the FBX and only update maps where the comparison warrants it. Treat M as a review ceiling for existing weapons, characters, glass and lenses. Keep shared treatment stamp addresses and the emissive overrides.','']
for i,(title,pattern) in enumerate(rules,1):
    chosen={k for k in left if re.match(pattern,k)}
    only={k for k in chosen if re.search(maps,k)}
    left-=chosen
    lines.extend([f'### {i}. {title} ({len(chosen)})',''])
    for tag,group in [('G',chosen-only),('M',only)]:
        if group:lines.extend([f'**{tag}**  '+code(group),''])
assert not left
doc=root/'Docs/MATCH-GUNS.md'
text=doc.read_text(encoding='utf8').split('## Rollout by exposure')[0]
doc.write_text(text.rstrip()+'\n\n'+'\n'.join(lines),encoding='utf8')
