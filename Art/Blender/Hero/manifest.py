"""Item names & tunable suggestions only. Cosmetics never apply gameplay modifiers."""
from catalog import *
import json
items={
 'Head':[('Second Sunrise','Extend headlamp runtime by 40%'),('Brief Eclipse','Reduce welding flash duration by 60%'),('Pardon?','Halve noise-induced aim shake'),('Fresh Air Supplement','Double time in fumes')],
 'Body':[('One Size Pending','Add 4 kg of carrying capacity'),('Tea Break','Reduce cold stamina drain by 25%'),('Right of Way','Reduce frontal bite damage by 30%'),('Indoor Weather','Halve wet stamina drain')],
 'Hands':[('Both Supplied','Speed up looting by 15%'),('Still Warm','Reduce contact burn damage by 40%'),('Loose Change','Increase loose cartridge pickup radius by 25 cm'),('Do Not Feed','Halve forearm bite damage')],
 'Back':[('Personal Effects','Add six general inventory spaces'),('Some Assembly','Reduce crate carry slowdown by 20%'),('Pocket Change','Add 120 rounds of loose ammunition capacity'),('Out of Office','Extend drone control range by 30 m')],
 'Boots':[('Clock In','Reduce walking stamina cost by 10%'),('Dry Enough','Raise the safe wading limit by 20 cm'),('Mind the Step','Halve damage from dropped loads'),('Accounts Department','Reduce footstep hearing radius by 25%')],
 'Belt':[('Minor Adjustment','Speed up field repairs by 15%'),('One More','Add two ready magazine slots'),('Paper Cut','Reduce bandaging time by 20%'),('Lost and Found','Reveal salvage within 8 m')]}
catalog={}
for k,v in items.items():
 for n,(title,effect) in zip(SLOTS[k],v):
  catalog[n]=dict(slot=k,name=title,proposedEffect=effect,hide=['Face'] if n=='Filter' else [],replace=k)
  if k=='Body':catalog[n].update(broad=n+'Wide',firstPerson='FP_'+n)
  if k=='Hands':catalog[n]['firstPerson']='FP_'+n
looks=[dict(name=title,sRGB8=[list(bytes.fromhex(c)) for c in palette.split()],displayMeshes=outfit(code),gameplayModifiers=[]) for title,palette,code in LOOKS]
manifest=dict(gear=catalog,looks=looks,base=SLOTS['Base'],faces=SLOTS['Face'],firstPerson=SLOTS['Sleeve']+SLOTS['Grip'],props=SLOTS['Props'],clips={k:dict(intervals=f,seconds=f/30,cm_s=s,loop=k not in ['Bitten','Reload','Fall','Wave','Point']) for k,(f,s) in CLIPS.items()})
(OUT/'kit.json').write_text(json.dumps(manifest,indent=2))
print('## Gear\n')
print('Each pick replaces its previous slot. The hide column lists additional sections to suppress. A dash means the garment is already cut to fit. Each effect is a proposal for tuning.\n')
print('| Slot | Mesh | Name | Suggested effect | Hide |\n|---|---|---|---|---|')
for n,item in catalog.items():print('|',item['slot'],'|',n,'|',item['name'],'|',item['proposedEffect'],'|',', '.join(item['hide']) or '-','|')
print('\n## Wardrobe\n')
print('The eight looks are paint recipes with one belt keepsake each. The example loadouts show the dressing room arrangement. Applying a look changes colours and keepsake only. Keep the equipped items and all their gameplay effects.\n')
print('| Look | Main / trim / secondary, sRGB hex | Example meshes in sheet order |\n|---|---|---|')
for title,palette,code in LOOKS:print('|',title,'|',palette,'|',', '.join(outfit(code)),'|')
print('\n## Motion\n')
print('30 fps, in place. Each clip includes a closing sample after the listed intervals. Ground speeds are magnitudes. StrafeL travels to character left, StrafeR to character right and Ladder upwards.\n')
print('| Clip | Intervals | Seconds | cm/s | Mode |\n|---|---:|---:|---:|---|')
for k,v in manifest['clips'].items():print('|',k,'|',v['intervals'],'|',round(v['seconds'],3),'|',v['cm_s'],'|','Loop' if v['loop'] else 'Once','|')
