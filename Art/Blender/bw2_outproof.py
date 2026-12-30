"""Reopen the saved hand-off. Validate timeline, material links and counts, render full views."""
import sys,os,bpy,csv
from pathlib import Path
sys.dont_write_bytecode=True
art=Path(__file__).resolve().parents[1];out=art/'Concepts'/'Breakwater20'
bpy.ops.wm.open_mainfile(filepath=str(out/'hull03-kit.blend'))
sc=bpy.context.scene
refresh=next((arg.split('=',1)[1] for arg in sys.argv if arg.startswith('--refresh=')),None)
if refresh:
    # Same silhouette, pivots, swatch set and mounts. Preserve the original object's
    # visibility curves, collection, and material with its relative paths.
    k=refresh;o=bpy.data.objects[k];previous=o.data
    sc.frame_set(11)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.fbx(filepath=str(art/'Export'/k/('SM_'+k+'.fbx')),use_image_search=False)
    obj,=bpy.context.selected_objects
    mesh=obj.data;mesh.transform(obj.matrix_world);mesh.materials.clear()
    mesh.materials.append(o.data.materials[0])
    for instance in sc.objects:
        if instance.data==previous:instance.data=mesh
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.context.view_layer.update()
    expected=next(q for q in csv.DictReader((out/'Hull03-kit-inventory.csv').open()) if q['Mesh']==k)
    assert len(mesh.polygons)==int(expected['Triangles'])
    bpy.context.preferences.filepaths.save_version=0
    sc.camera=bpy.data.objects['bow']
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'hull03-kit.blend'),relative_remap=False,compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(out/'hull03-kit.blend'));sc=bpy.context.scene
linked=0
for im in bpy.data.images:
    if im.source=='FILE' and im.users and im.filepath:
        assert os.path.isfile(bpy.path.abspath(im.filepath)),im.filepath
        assert im.filepath.startswith('//'),im.filepath
        linked+=1
names=set()
for frame in (9,10,11):
    sc.frame_set(frame)
    objs=[o for o in sc.objects if o.type=='MESH' and not o.hide_render]
    assert all(not o.hide_viewport for o in objs)
    show=[o.name.split('.')[0] for o in objs];names.update(k for k in show if k.startswith('BW3_'))
    print('REOPEN',frame,len(show),'objects',flush=True)
    assert show.count('BW_Link')=={9:0,10:168,11:460}[frame]
    assert show.count('BW2_BigSkiff_Fan')==(16 if frame==9 else 0)
    assert show.count('BW3_Outrigger')==(4 if frame==9 else 0)
    assert show.count('City_Shoe')==(0 if frame==9 else 3)
    assert show.count('BW2_Edge2_100')=={9:0,10:82,11:130}[frame]
    assert show.count('BW2_Crane_Rail')=={9:0,10:32,11:56}[frame]
    assert show.count('BW3_Crane_Leg')==(12 if frame==11 else 0)
    assert show.count('BW3_Crane_Rod')==(12 if frame==11 else 0)
    assert show.count('BW3_Plot')==(12 if frame==11 else 0)
    assert show.count('BW2_Crane_Bridge2')==(frame!=9)
    assert not any(k.startswith('BW_Stair_') and k!='BW_Stair_Gate' for k in show)
    assert all(max(abs(d-1) for d in o.scale)<.00001 for o in objs if 'Silo_Fill' not in o.name)
inventory={row['Mesh'] for row in csv.DictReader((out/'Hull03-kit-inventory.csv').open())}
assert names==inventory,(names-inventory,inventory-names)
print('REOPEN PASS',len(names),'meshes',linked,'file references',flush=True)
if refresh:
    from types import SimpleNamespace
    sys.path.insert(0,str(art/'Blender'))
    from bw_kit_l import path
    from bw3_audit import audit
    mounted=[(o,11,11) for o in objs if o.name!='Sweep']
    db={o.name.split('.')[0]:o.data for o,_,_ in mounted}
    # Use the saved objects themselves. Do not import the stage builder, which
    # would reset the scene before the independent clearance check.
    mounted.extend((o,9,9) for o in sc.objects if o.name.startswith('BW3_Outrigger'))
    audit(SimpleNamespace(inst=mounted,get=db.__getitem__), 'N',path)
sc.timeline_markers.clear();sc.render.use_persistent_data=True
sc.render.resolution_x=1600;sc.render.resolution_y=900;sc.cycles.samples=6
for view in sys.argv[sys.argv.index('--')+1:]:
    if view.startswith('--'):continue
    sc.frame_set(10 if view=='before' else 9 if view=='yard' else 11)
    sc.camera=bpy.data.objects['bow' if view=='before' else view]
    sc.render.filepath=str(art/'Renders'/('BW3_'+view+'.jpg'))
    bpy.ops.render.render(write_still=True)
