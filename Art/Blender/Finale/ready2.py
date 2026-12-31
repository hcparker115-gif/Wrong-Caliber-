from pathlib import Path
import json
root=Path(__file__).resolve().parents[3];out=root/'Art'/'ExportFinale';proof=root/'Art'/'Concepts'/'FinaleKit'
stats=json.loads((proof/'checks2.json').read_text());p=root/'Docs'/'FINALE-KIT.md'
assert (proof/'batch2.png').is_file() and 'READY FL_Weir' not in p.read_text(encoding='utf8')
def fmt(v):return '('+', '.join(str(round(a,3)) for a in v)+')'
doc="""
### Batch 2 · The edge lane and lift pods

[Contact sheet](../Art/Concepts/FinaleKit/batch2.png) · [Counts and fit checks](../Art/Concepts/FinaleKit/checks2.json) · [FBX and UV readback](../Art/Blender/Finale/lanes.log) · [Motion evaluator](../Art/Blender/Finale/motion2.py)

Use the batch 1 FBX, map and six-field placement conventions. Each `<name>.json` is an independent assembly. Its `<name>_fit.json` contains zero-based groups, part bounds, solids with centre and half extents, travel data and `runtimeLines`. All distances are UE cm. Each line gives start, end, ordered via points, radius, and parent where needed. Points are relative to the assembly root, except lane cables which use the Gate pivot. Draw hoses and chains at runtime. The pressure vessel's fixed brass elbows are rigid fittings. Luminous geometry always ends in `_Lens` and has its own slot. Apply the same paint contract as the hull.

#### F3 · Deck Z 420

The lane assembly list is a **sample** gated metre followed by a right corner and a 50 cm terminal. Build the ship with the 134 `ring` entries in the fit file. For each entry, place every part in `modules[module].meshes` at that entry's pivot and yaw. Ignore the sample row transform when using a module this way. Apply Gate as an overlay on a 100, including its three selectable lenses. Use End only on a cut run. `solids` describes the sample, `modules[...].solidsLocal` the reusable module. Block the cabinets and housings, leave the working gaps between Rack posts open. The terminal is centred on the last 50 cm. The straight is centred on its 100 cm cell. The turn pivots on its entry tangent.

All three base contacts are at Z +44 (world 464). A, B, C offsets d are −22, 0 and +22. The two outer contacts match the old twin belt. Move X from −50 to +50 on a straight. The turn follows (r sin θ, 50 − r cos θ, 44) for θ from 0 to π/2 and r = 50 − d. Exit (72,50), (50,50), (28,50) respectively. Turn lengths are 113.097, 78.540 and 43.982 cm. Hand off at yaw +90°. The three separate `_A_Surface`, `_B_Surface`, `_C_Surface` meshes scroll forward at one U per metre with V across. Sample U + (ring.priorCm[lane] − travelledCm) / 100 with wrap enabled. Retain U above 1 on the outside bend. Hide the single loop phase reset under a gate. Fade the run lens independently and flash only the selected Gate lens. The `Gate.ports` polylines describe light transfers. Despawn at takeoff and resume at (0,+50,44) for the feed.
"""
notes={
'FL_Weir':'Three lined troughs. Float rounds just above Z 44. Cross at Z 49 through the inboard bridge slot. The lift eyes increase overall height above the concept to preserve the 44 cm contact and round clearance.',
'FL_Rack':'Hang each round by its base on the underside at Z 44. Release downward to Z 10 before handing off. The cable guides stay inboard. The upper housing and its two cable bends give the rack its height.',
'FL_Board':'The common trunk passes through at Z 44. The cabinet also carries B and C on staging shelves at Z 71 and 98 at the same offsets. Use modules[...].lanes[].shelf for these routes. Gate light transfers the selected shelf to the front tray and the inboard feed. The shelves use the same scrolling components as their base lanes.',
'FP_Churn':'Vessel fixed. Move Skirt1, Skirt2, Skirt3 and their matching lenses down 20u, 40u and 65u from Z −198, −235 and −269. Heave 65u. Fade the lowest ring first on failure. Four hoses run from the neck to the front and rear glands.',
'FP_Jack':'Set h = 177 + 45u and a = sqrt(333² − h²) / 2. Heave 45u. Use s = −1 for Port and +1 for Starboard. Arm, Slide and corresponding lens X = s × a at Z −54. Keep each original Y. Pitch only the arm by s × asin(h / 333) in degrees. Cross Z = −54 − h/2. Move Shoe, Sole_Lens and both heels to Z = −54 − h, heels X = −s × a. Use the lower eye coordinates and 186 cm chain length in runtimeLines. The upper chains retain fixed sag. The lower chains gain slack as the sliders close. This differs from the taut-at-full-lift drawing.',
'FP_Bag':'Frame fixed. Scale Bladder and Seam_Lens as one about (0,0,−57) with Z factor 0.825 + 0.175u. Heave 49.525u. A brief landing squash can use 0.78. Webbing and repairs share the skin. Inflation is axial, with no radial cloth simulation. Two air hoses connect the fixed head fittings.'}
for i,(n,s) in enumerate(stats.items()):
 if i==3:doc+="""

#### F5 · Underside datum

Choose any one pod per socket. Use `placements` at X ±900, Y ±810, Z 348.45 on the lower transverse beams. Face the detailed side out, yaw 0 at negative Y and 180 at positive Y. X is the long dimension between bogies. Use the actual underside datum, not the deck Z. All subsequent offsets are relative to that socket. Keep the four sockets independent. Load u ranges from 0 seated to 1 raised. The recommended heave values refer to hull rise above the seated pose. Clamp each u to the rise actually available over local ground. Do not add four heave values together.

PinL_Lens and PinR_Lens each extend from 8 to 20 cm along local −Z. Keep their top pivots fixed and scale Z by 1 + 1.5u. The other journal lights follow their parent group. For moving collision transform each `parts[mesh].solidLocal` by the live row, including scale. `solids` is the rest placement of those boxes. The boxes conservatively cover the round skins and arms. The flexible lines and lit pieces do not block.
"""
 f=json.loads((out/(n+'_fit.json')).read_text());chk=s['checks']
 doc+='\n- **READY '+n+'** · [placements](../Art/ExportFinale/'+n+'.json) · ['+str(s['boxes'])+' solids and fit](../Art/ExportFinale/'+n+'_fit.json) · '
 if n.startswith('FL'):
  c=s['cells'];doc+=f"{c['100']} straight, {c['100']+c['Gate']} gated, {c['Turn']} turn and {c['End']} terminal triangles. Gated bounds "
  a,b=f['modules']['100']['bounds'];u,v=f['modules']['Gate']['bounds'];doc+=fmt(list(map(min,a,u)))+' to '+fmt(list(map(max,b,v)))+'. '+notes[n]+f" Static. {chk['joins']} joins passed, extra margin to the 90 cm walk {chk['walk90Margin']} cm."
 else:
  doc+=f"{s['triangles']:,} triangles. Swept bounds "+fmt(s['bounds'][0])+' to '+fmt(s['bounds'][1])+'. '+notes[n]+f" Minimum level-ground gap {chk['lowestGroundCm']} cm, old track gap {chk['innerTrackGap']} cm, long crawler gap {chk['outerTrackGap']} cm."
b=sum(x['mapBytes'] for x in stats.values())/1e6
doc+=f"""

Reopened {sum(q['fbx'] for q in stats.values())} FBXs in Blender. Checked one UV set, material slot, local zero, bounds, triangles and the scrolling coordinates of the 27 surface meshes, including the extra Switchboard shelf strips. Each pod was sampled at 101 loads against the hull and track envelopes. The closest pod stays over 6.9 m forward of the garage and over 10 m from the hatch ladder and bow plough in X. The figures, rounds, flexible lines, receiving beam and light pools are for the sheet only. Maps total {b:.1f} MB this batch. Unreal import, live feed timing, terrain response and collision in play remain untested.
"""
with p.open('a',encoding='utf8') as f:f.write(doc)
