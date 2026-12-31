"""Append the reviewed release entries once. Leave all earlier hand-offs byte-for-byte intact."""
from audit3 import *
doc=out.parents[1]/'Docs'/'FINALE-KIT.md'
data=read(out/'Finale_Batch3.json')
info={x['name']:x for x in data['assemblies']}
def link(n):
 x=info[n];f=read(out/x['fit'])
 assert not f['checks']['overlaps']
 return f"""**READY {n}** · [placements](../Art/ExportFinale/{n}.json) · [{len(f['solids'])} solids and fit](../Art/ExportFinale/{n}_fit.json) · {len(f['parts'])} meshes, {x['count']} placements · {x['uniqueTriangles']:,} unique / {x['placedTriangles']:,} placed tris. Sweep {tuple(x['bounds'][0])} to {tuple(x['bounds'][1])}."""
s=f"""
### Batch 3 · F4 and F6 · Hull 03

[Contact sheet](../Art/Concepts/FinaleKit/batch3.png) · [Instance manifest and map totals](../Art/ExportFinale/Finale_Batch3.json) · [Pose sampler](../Art/Blender/Finale/motion3.py)

Choose one spine and one wall independently. All positions are **ship coordinates in UE cm** on the current 4800 × 3200 hull, deck 420. Add no further deck offset. Keep the existing rail jacks, gallery with sliding ladders, tower, crane, corner tubs, pad, train and garage. Each placement list is in the same format as batches 1 and 2. Instantiate one local-zero SM per row, sharing the mesh and material. Apply the row scale before rotation. The fit file has the same row order in `deployed`, plus `gateOpen` on Harbour. Use the per-mesh `instanceCounts` once, without expanding the placement list again. Each FBX has UV0 and one material with BaseColor, Normal, Roughness, Metallic and Paint maps. Only names ending in `_Lens` emit.

Index rows from zero. Transform `parts[mesh].solidLocal` by the current row, using half extents. `solids` gives rest placements. `bounds` and `deployedBounds` use the mesh vertices. The larger `sweptBounds` include box corners, aim limits and gate travel. The boxes are conservative, especially around round drums and diagonal braces. Keep the bridge walk planes separate from the rail solids. Ignore light, hoses and wire for movement collision.

Use normalised deployment u from 0 to 1. Clamp each group interval to 0..1 before applying its transform deltas. Retract in reverse order with the lights off. `markers.hinges` gives the actual pin rows, parent pivots, positive axes and angular limits. Use Unreal Pitch about local Y, Roll about local X and Yaw about Z. A child angle is relative only where explicitly marked. `markers.trunnions` gives crown turntables, barrel pins and ranges. Hold them on their rest bearings at pitch 12° during deployment. At lock turn the base within ±14°, transform the local elevation pin with the new base bearing, then pitch the twin between 9° and 36°. The offset in trunnions is already scaled. Carry the whole mount with the rising deck or island.

#### F4 · The argument

**Crane interlock for all three.** Set H = 400 and keep both running planes at Z 1277. Four crossheads sit across the existing rails at X −1850, −1350, 150 and 650. Use the middle bay only, **bridge X −1150..−50**. Park unloaded at X −600, B = T = D = payout = 0 before fitting, moving the wall or firing. Do not lower the jacks or drive through a crosshead. A new second runway at Y 490 carries nine common 500 cm repeats over the starboard rail, clear of BT at X 1756. Minimum bridge clearance is 17.49 cm, minimum tower clearance 46 cm. The cantilever ends before the bow. The forward overhang is fixed. Service planks at Z 1593.5 are machinery access only.

The spine FBXs contain neither flexible runs nor the centre beam. In `runtimeLines` transform localA by row a and localB by row b. Endpoints are also given explicitly at rest and deployed. Radius and midpoint sag are cm. Offset a straight segment down by 4t(1−t) times the current sag at fraction t. Use the beam markers for the firing axis.

- {link('FG_Viaduct')} Nine fixed hoops at 508 pitch. Pass the beam at Z 1878, fade the individual bore lenses after the leading edge. Each seat settles 6 cm down in its own interval and returns on release. Sixteen service loops of radius 6.
- {link('FG_Concertina')} Roll eight service plates 88° to 0° by u = 0.18. The first housing stays fixed. Apply `markers.sequence` cumulatively in place of interpolating the total case displacements. At u = 0.20, 0.40, 0.60 and 0.80 start a 414 cm stroke lasting 0.20, moving that case and every smaller one in front of it. Terminal travel 1656. The final cap and lens follow case4. Light the vertical slit only at lock. Eight service loops of radius 4.
- {link('FG_Needle')} One draw group translates (+56,0,+16), including both beams and the nib. Run the glint along the eight lens rows. Sixteen stays of radius 2.55 from the mast comb to the beam eyes. Take up midpoint sag 37 to 2 in aft-to-bow pairs, pair i over u = 0.08i..0.08i+0.44. Both ends follow the live rows throughout.

#### F6 · Wall and crown

**Runtime light.** Each entry in `spans` gives four ship-space corners at rest and deployed in A head, B head, B heel, A heel order. In between, transform each `localABCD` point by its corresponding `corners` row. Use two-sided triangles. Do not draw the planes when folded. The straight glazing rails share one part. Separate bisector posts close the four returns. The long stern span at index 42 replaces metal across the train, boarding gate, courier pad and ramp. Drop that field for any of those operations. For Harbour disable the aft field, span 2, during stern operations. No wall, cable or stay mesh is needed in the importer.

- {link('FW_Shutters')} 47 post heads and 47 spans. All local Y hinge pins at Z 668. Pitch −172° to −24° over the full cycle, sweeping outward. Four low mounts seat on the existing corner tub line at (±2359,±1559,634). The physical stern returns stay outside the access opening.
- {link('FW_Bandstand')} 47 lower and 24 upper spans. Pitch lower shutters as above over u = 0..0.38. Raise both galleries 593 cm from 1090 to 1683 over 0.38..0.84. Include the 24 outer wings and lenses in that translation before rolling them from 84° to 0° over 0.84..1. Light the upper drops on lock. **Retract B, T and D for the whole transition.** At full lock, full lateral reach is available in **X −520..−200** with the upper drop at the hook path switched off. Sampled hardware separation 66 cm for the telescope and 76 cm for the unloaded hook. Keep any payload out of the deck, street and wall. These are firing stations, with no added stairs.
- {link('FW_Harbour')} Four identical island bodies, three linked by six copies of Bascule, four fields with 215 cm centre sag. The bow-starboard island is the independent gate. Switch off span 0 before moving it +560 Y after lock. Use the explicit gateOpen rows and anchors. Keep people off that island.

**Harbour sequence and crew route.** The order in `markers.forts` is bow port, bow starboard, stern starboard, stern port. Stowed deck centres (±2435.6,±2320.8,790) lie against the outboard cradles with shoe bottoms 190 off the ground. Clear crew and release first. From u = 0.12..0.92 extend to (±3572,±3836,790). Let d run from 306 to 2200 along each listed outward direction. The fort centre is origin + (d + 420) × dir. Root hinges are (±2000,±1740,790). Pitch the first 1100 cm leaf by a = acos(d / 2200), from 82.00476° to level. Hinge the second at first-local (1100,0,0) by −2a relative, giving −a absolute. The outer tip always meets fort-local (−420,0,0). During 0.92..1 lower shoes and their lenses 190 to ground Z 0 and extend the lower rung sets 181. Keep decks level. On irregular terrain seat each island on a level patch or inhibit deployment. No suspension or terrain solver is included.

After locking, approach the three porches at X ±1964 on their respective sides. Climb from |Y| 1468, Z 420 to the landing at |Y| 1625, Z 790. Connect the porch to the root pin, use bridge-local X 0..1100, |Y| ≤ 66, Z 0 on each half. Cross the landing lip to the inboard arc of the deck at local radius 269..392. Stop at the two beacon pads. Keep the central drum, outside rail and bridge sides solid. Retract ladders and clear all three bridges before moving.

**Verification.** Blender 5.3 FBX readback covered all {sum(len(a['instanceCounts']) for a in data['assemblies'])} parts. Checked local origins, one UV set and material, finite coordinates, triangle area, counts and bounds. Decoded all five maps per part and checked the paint sum. The six fits used 101 deployment samples each, plus the slide gate endpoint and 150 aim combinations per crown. The largest computed bridge tip error was below 0.001 cm. Route envelopes include the 90 cm lower circuit, upper gallery, UP and stern ladders, BT, hatch, garage and ramp, courier, train, scoops, ploughs and reserved crane travel. See `checks.clearances` in each fit for separating distances. This tests the prescribed paths and equipment envelopes, not arbitrary loads, live navigation or every triangle against its neighbours. New maps {data['sourceMapBytes']/1e6:.1f} MB. All three batches {data['wholeKitMapBytes']/1e6:.1f} MB. No Unreal import or play test.
"""
if __name__=='__main__':
 assert (out.parent/'Concepts/FinaleKit/batch3.png').is_file()
 assert '### Batch 3 · F4' not in doc.read_text(encoding='utf8')
 with doc.open('a',encoding='utf8',newline='\n') as stream:stream.write(s)

