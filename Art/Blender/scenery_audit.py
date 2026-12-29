"""Offline audit. Run with Blender after exports. The system Python branch reads back PNGs."""
import os,sys,glob,json,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def maps(name,tile=False):
    import cv2,numpy as np
    ratios=[]
    for tag in ('BaseColor','Metallic','Roughness','Normal'):
        path=os.path.join(root,'Export',name,'T_'+name+'_'+tag+'.png')
        b=cv2.imread(path,cv2.IMREAD_UNCHANGED)
        n=1024 if name.startswith('Ammo_') else 2048
        assert b is not None and b.shape[:2]==(n,n) and b.dtype==np.uint8,path
        if b.ndim==3: b=b[:,:,:3]
        if tag=='BaseColor': assert b.ndim==3 and b.std()>1
        if tag=='Normal':
            assert b.ndim==3
            v=b.astype(np.float32)/127.5-1; v=v[np.max(b,axis=2)>0]
            assert (np.abs(np.linalg.norm(v,axis=1)-1)<.04).mean()>.98,path
        if tile:
            a=b.astype(np.float32)
            for ax in (0,1):
                x=np.moveaxis(a,ax,0)
                e=np.abs(x[0]-x[-1]).mean()
                d=np.abs(x[1:]-x[:-1]).mean()
                ratios.append(round(float(e/max(d,.01)),3))
    print(name,'read OK',ratios,flush=True)
    return max(ratios,default=0)
if __name__=='__main__' and '--png' in sys.argv:
    for name in sys.argv[2:]: maps(name,True)
    sys.exit()


def collect(name):
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path=os.path.join(root,'Export',name,'SM_'+name+'.fbx')
    bpy.ops.import_scene.fbx(filepath=path,use_image_search=False)
    a,=bpy.context.selected_objects
    assert a.type=='MESH' and a.location.length<1e-5 and len(a.data.materials)==1
    assert len(a.data.uv_layers)==1 and all(math.isfinite(t) for l in a.data.uv_layers.active.data for t in l.uv)
    assert all(math.isfinite(t) for v in a.data.vertices for t in v.co)
    if name=='Terminal_Screen':
        for axis in range(2):
            vals=[l.uv[axis] for l in a.data.uv_layers.active.data]
            assert abs(min(vals))<1e-5 and abs(max(vals)-1)<1e-5
    pts=[a.matrix_world @ Vector(c) for c in a.bound_box]
    lo,hi=[[fn(p[i] for p in pts) for i in range(3)] for fn in (min,max)]
    t=sum(len(p.vertices)-2 for p in a.data.polygons)
    if name.startswith('Rounds_'):
        assert a.data.materials[0].name=='M_Ammo_'+name[7:],a.data.materials[0].name
        assert 120<=t<=300 and max(abs(x+y) for x,y in zip(lo,hi))<1e-5
        assert len(os.listdir(os.path.dirname(path)))==1
    return t,lo,hi


loose=['Rounds_'+k for k in ('556','9mm','12ga','762','50','40mm','Rail','Junk')]
piles=['Pile_L'+str(i) for i in range(3)]
beds=['PileGround_L'+str(i) for i in range(3)]
notes={
    'Pile_L0':'329 rounds. Mostly 5.56 with 9 mm and crushed cases.',
    'Pile_L1':'193 rounds. 7.62, red 12 gauge, 5.56 and scrap.',
    'Pile_L2':'70 rounds. Blue .50 tips, orange 40 mm and 7.62.',
}
for name in loose: notes[name]='Uses M_Ammo_'+name[7:]+' and the original 1024 maps. +X long axis.'


tiles={k:(2,'Surface mix, packed layer and deep layer respectively. Plan view, wrapped round footprints.') for k in beds}
tiles.update({'Ground_Yard':(4,'Concrete slabs, saw cuts, crazing, aggregate, oil.'),
              'Ground_Field':(4,'Churned mud, tread, boot prints, straw and wet hollows.'),
              'Metal_Painted':(2,'Grey panel paint, scuffs and rusty edges. Tint the base colour.'),
              'Hose':(1,'Ribbed rubber, metal bands. U along spline, V around circumference.')})


def verify_sets(mesh_names):
    import subprocess
    files=[name.replace('Rounds_','Ammo_') for name in mesh_names]+list(tiles)
    subprocess.run(['python.exe',__file__,'--sets',*files],check=True)
if __name__=='__main__' and '--sets' in sys.argv:
    for name in sys.argv[2:]: maps(name,name in tiles)
    sys.exit()
def row(name,limit,pivot,note):
    tris,low,high=collect(name)
    assert tris<=limit
    assert all(os.path.isfile(os.path.join(root,'Renders',name+s+'.jpg')) for s in ('','_close'))
    dims=lambda v:' '.join(f'{(t if abs(t)>.000005 else 0):.5f}' for t in v)
    return f'| {name} | {dims(low)} | {dims(high)} | {pivot} | {tris:,} | {note} |'


props={
    'Container':(25000,'Ground at shell centre','Six metre class. +X doors, grey tintable body. Locking gear projects past door.'),
    'Shed':(40000,'Ground at office centre','+X entrance. Bounds include stair, awning and downpipes.'),
    'Shed_Glass':(40000,'Same as Shed','Place at local zero. Warm window, use base colour as emissive.'),

    'FencePanel':(12000,'Ground at span centre','4 m pitch along Y. Two crossed wire families, braces, rails and barbs. Opaque geometry.'),
    'LightMast':(12000,'Ground at mast axis','9 m to lightning rod, three shielded heads facing down and +X.'),
    'LightMast_Lens':(12000,'Same as LightMast','Three panes. Drive emission and spot lights separately in game.'),
    'ReadyRack':(12000,'Ground at trough centre','Belt lip (-0.6665, 0, 0.75) feeds +X. Plain stencil plate on +X, about 0.75 × 0.19 m clear.'),
    'Lift':(15000,'Ground below infeed','Static. Feed (0, 0, 0.75), discharge (1.7415, 0, 1.6), travel +X.'),
    'Platform':(8000,'Ground under deck centre','2 × 2 m deck at 0.5 m. Step extends 0.394 m towards -X. Keep gun mount clear of edge hardware.'),
    'Barrel':(6000,'Ground at drum axis','200 L oil drum. Rolled hoops, dented shoulder, two bungs and curved lettering.'),
    'Pallet':(3000,'Ground at footprint centre','Four-way timber pallet. Splits, metal repairs, stamped blocks, exposed nail heads.'),
    'CarWreck':(30000,'Ground between axles','Original burnt saloon, nose +X, empty windows and rims, buckled roof and hood. Static.'),
    'DeadTree_A':(12000,'Ground at root flare','Tall forked snag, slightly buried roots.'),
    'DeadTree_B':(12000,'Ground at root flare','Shorter windswept snag with a broken leader, roots sink into terrain.'),
    'Pylon':(6000,'Ground at tower base','Distant leaning lattice tower with a severed wire. No spans to neighbouring towers.'),
    'Terminal':(15000,'Ground at post base','Requisition station. Controls and curved screen face +X.'),
    'Terminal_Screen':(15000,'Same as Terminal','Separate CRT. UV0 uses the full display from lower left to upper right, suitable for a live UI.'),
}


if __name__=='__main__':
    import bpy
    mesh_names=piles+loose+list(props)
    docs=['# Scenery and pile assets','',
          'Blender 5.3.1, metres, Z up. Min and max are local XYZ bounds from fresh FBX imports, rounded to 0.01 mm. Each file contains one mesh with one material and UV0. Triangle counts are per mesh. The budget table includes separately exported companion parts in the parent total.','',
          '## Meshes','',
          '| Asset | Min XYZ (m) | Max XYZ (m) | Pivot | Triangles | Notes |',
          '| --- | --- | --- | --- | ---: | --- |']
    stats={}
    for name in mesh_names:
        lim,piv,note=props.get(name,(60000 if name in piles else 300,'Ground below bed centre' if name in piles else 'AABB centre',notes.get(name)))
        line=row(name,lim,piv,note)
        stats[name]=int(line.split('|')[5].strip().replace(',',''))
        print('PASS',name,stats[name],flush=True);docs.append(line)
    docs+=['','## Triangle budgets','','| Asset group | Actual | Limit |','| --- | ---: | ---: |']
    extra={'Shed':'Shed_Glass','LightMast':'LightMast_Lens','Terminal':'Terminal_Screen'}
    for k in mesh_names:
        if k in extra.values(): continue
        t=stats[k]+stats.get(extra.get(k),0)
        limit=props[k][0] if k in props else (60000 if k in piles else 300)
        assert t<=limit
        pair=k+(' + '+extra[k] if k in extra else '')
        docs.append(f'| {pair} | {t:,} | {limit:,} |')
    docs+=['','## Seamless materials','','Texture sets only. Each square covers one repeat. No mesh, pivot or triangle count applies.','','| Asset | Coverage | Notes |','| --- | --- | --- |']
    for name,(size,desc) in tiles.items():
        assert all(os.path.isfile(os.path.join(root,'Renders',name+s+'.jpg')) for s in ('','_close','_tile'))
        if name in beds: desc='Top projection of the '+['surface','packed','deep'][beds.index(name)]+' mix at 2.5× scale.'
        docs.append(f'| {name} | {size} × {size} m | {desc} |')
    docs.extend(['',"""## Import and placement

- Files live in `Art/Export/<asset>/`. Meshes use `SM_<asset>.fbx`. All new four-map sets use `T_<asset>_BaseColor.png`, `_Roughness.png`, `_Metallic.png` and `_Normal.png` at 2048². Loose rounds contain FBX only. Bind the matching existing Ammo maps in Unreal.
- Read base colour as sRGB. Read the scalar maps as linear. Tangent normals use Blender +Y. Convert the green channel once when importing for a DirectX convention. Keep the tiling sets on wrap sampling.
- The pile is an overlapping surface dressing for a diggable heightfield. Use the matching PileGround material beneath it, align local Z to the terrain normal and vary yaw. The bed tapers below zero at the edge, with no underside. The atlas deliberately shares UVs between repeated rounds. Avoid automatic lightmap generation from these overlaps.
- The round placement solver settles sampled lower envelopes against a height grid and tries multiple positions and pitches. This approximates resting contacts. Intersections and small unsupported spans are possible, particularly around bent cases. The underlayer is a procedural top projection with depth-derived normals. It has no parallax.
- The simplified moving rounds project onto connected UV islands of the original Ammo FBXs. Their painted tips and original texture sets are preserved. Small bevels and the 12 gauge ribbing lose definition at close range.
- Keep separate panes at their parent's transform. Set emissive intensity and lights in Unreal. The CRT is a blank green face for a render target. The other exported scenery meshes are static. No collisions, animations or game code are supplied.
- The field has a repeating track direction. Break up obvious repetition over large areas with landscape blending. The fence uses crossing wire runs in two planes. The tree branch junctions use overlapping tapered limbs and the pylon is intended for distance.

## Visual review

Full and detail views informed two revisions before final inspection. The practical changes were as follows.

| Set | First review and changes | Second review and changes |
| --- | --- | --- |
| Clumps | Reduced excessive stacking, varied ring counts and corrected stretched brass. | Rebalanced the large rounds, adjusted the depth envelope and added tarnish. The final bake also follows the bend when testing scrap contacts. |
| Pile ground | Defined case ends, primers and nose contours. | Improved red ribbing, dark mouth bands and contact shading. |
| Loose rounds | Refined the ogives, shoulder profiles and source-island selection. | Corrected narrow UV projections, the 40 mm driving band and framing. |
| Yard and mud | Broke up dominant stains, clarified ruts and restored soil relief. | Tuned spalled edges, wet patches and boot tread contrast. |
| Paint and hose | Strengthened streaks, panel edges and coupling hardware. | Broadened scratches, detailed band catches and reduced rib distortion. |
| Container and shed | Added fork pockets, lock hardware, vents, canopy and services. | Added capacity lettering, jambs, sign hardware, window slats and stair supports. |
| Fence and mast | Added tension clips, barbed strands, wiring and a service box. | Seated wires on rails, added anchors, ground lead and lightning rod. |
| Rack and lift | Reinforced walls, added handles, motor cooling and return hardware. | Seated inlet edges, detailed braces and fastened drive parts. |
| Platform, drum and pallet | Moved step brackets, dented and marked the drum, added timber grain and splits. | Added tie plates, aged the enamel, detailed bungs and fasteners and triangulated plank cuts. |
| Wreck | Opened up the hood, headlights and cabin detail. | Buckled the roof, grounded the rear seat and added damaged wiring. |
| Trees and pylon | Changed crowns, reduced branch highlights and added lattice bracing. | Added broken branches, root ridges, insulator hardware and wire supports. Renormalised the baked bark maps after readback. |
| Terminal | Added speaker slots, controls, vent panels and a cable. | Closed the post joint, added a nameplate, bezel lights and tray edging. |

## Rebuild and checks

From the project root use Blender 5.3.1 in background mode with factory startup. The local Python on PATH needs NumPy and OpenCV for procedural maps and readback.

```
blender -b --factory-startup --python-exit-code 1 -P Art/Blender/pile.py -- clumps --final
blender -b --factory-startup --python-exit-code 1 -P Art/Blender/pile.py -- tiles --final
blender -b --factory-startup --python-exit-code 1 -P Art/Blender/pile.py -- loose --final
blender -b --factory-startup --python-exit-code 1 -P Art/Blender/ground.py -- --final
blender -b --factory-startup --python-exit-code 1 -P Art/Blender/yard.py -- --final
blender -b --factory-startup --python-exit-code 1 -P Art/Blender/scenery_audit.py
```

Pass individual parent names to yard.py to rebuild a subset. The common kit supplies studio lighting, material bakes and FBX export. scenery_maps.py adds periodic raster operations. scenery_io.py handles mapped meshes, render pairs and FBX checks. scenery_audit.py reads the exports back and writes this inventory.

Full and detail renders are in `Art/Renders/<asset>.jpg` and `<asset>_close.jpg`. Every repeating material also has a `_tile.jpg` straight-down 3 × 3 check. The audit checks file dimensions, normal lengths, UV presence and finite values, mesh counts, material slots, bounds and budgets. Edge changes for each tiling channel are printed relative to differences between interior pixels. Small or infrequent features can change those ratios. The renders were inspected separately. No Unreal import or frame-time benchmark was run."""])
    verify_sets(mesh_names)
    path=os.path.join(os.path.dirname(root),'Docs','SCENERY.md')
    with open(path,'w',encoding='utf-8') as file:file.write('\n'.join(docs)+'\n')
    print('VERIFIED',len(mesh_names),'meshes,',len(tiles),'tiles,',sum(stats.values()),'triangles')




