# three_tiers.py: the first three hull sizes side by side, each fully fitted, as plain still objects that can be edited.
# blender -b --factory-startup -P three_tiers.py -- <project root> <scratch folder>
import bpy, sys, os, math
from mathutils import Matrix, Vector
root, tmp = sys.argv[-2:]; con = f"{root}/Art/Concepts/Breakwater20"
SRC = [("breakwater-kit", 5, "TIER 1  Salvage, 24 x 16 m", 0), ("hull02-kit", 10, "TIER 2  The works, 36 x 20 m", 32), ("breakwater-20-phases", 15, "TIER 3  The town, 48 x 33 m", 74)]
def owner(o): return o.users_collection[0].name if o.users_collection else ''
for f, frame, name, y in SRC:
    bpy.ops.wm.open_mainfile(filepath=f"{con}/{f}.blend"); s = bpy.context.scene; s.frame_set(frame); vl = bpy.context.view_layer; vl.update()
    keep = {o: o.matrix_world.copy() for o in s.objects if o.type in {'MESH', 'FONT', 'CURVE'} and not o.hide_render and not o.hide_viewport and 'Studio' not in owner(o) and not any(k in o.name.lower() for k in ('apron', 'backdrop'))}
    if not keep or any(o.type == 'EMPTY' and o.instance_type == 'COLLECTION' and not o.hide_render for o in s.objects):
        # Parts placed as grouped copies become real objects, still sharing their meshes.
        Real = []; group = {}
        for i in bpy.context.evaluated_depsgraph_get().object_instances:
            if not i.is_instance or i.object.type not in {'MESH', 'FONT', 'CURVE'}: continue
            p = i.parent.original
            if p.hide_render or 'Studio' in owner(p): continue
            Real.append((i.object.original, i.matrix_world.copy(), owner(p), p.name))
        for src, m, own, pn in Real:
            n = src.copy(); n.name = f"{pn.split('.')[0]}  {src.name}"; n.hide_render = n.hide_viewport = False; c = group.get(own) or group.setdefault(own, bpy.data.collections.new('R ' + own)); c.objects.link(n); keep[n] = m
        for c in group.values(): s.collection.children.link(c)
    big = [o for o in keep if max(o.dimensions.x, o.dimensions.y) > 70]; print('@ dropped', [(o.name, [round(v) for v in o.dimensions]) for o in big]); keep = {o: m for o, m in keep.items() if o not in big}
    for o in [o for o in bpy.data.objects if o not in keep]: bpy.data.objects.remove(o, do_unlink=True)
    for o, m in keep.items():
        o.animation_data_clear(); o.constraints.clear(); o.parent = None; o.matrix_world = m; o.hide_set(False); o.hide_select = False
    top = bpy.data.collections.new(name); flat = {}
    for o in keep:
        n = ' '.join(owner(o).replace('/', ' ').replace('|', ' ').split()); flat.setdefault(n, []).append(o)
    for n, L in sorted(flat.items()):
        c = bpy.data.collections.new(f"T{name[5]}  {n}"); top.children.link(c)
        for o in L:
            for u in list(o.users_collection): u.objects.unlink(o)
            c.objects.link(o)
    print('@', f, len(keep), 'kept', [round(min(m.translation[i] for m in keep.values()), 1) for i in range(3)], [round(max(m.translation[i] for m in keep.values()), 1) for i in range(3)])
    bpy.data.libraries.write(f"{tmp}/{f}.t.blend", {top}, path_remap='ABSOLUTE', fake_user=True)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.name = 'Three tiers'; s.unit_settings.system = 'METRIC'
def mat(n, c, r=.8):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
stage = bpy.data.collections.new('Stage  camera, light, ground, names'); s.collection.children.link(stage)
for f, frame, name, y in SRC:
    with bpy.data.libraries.load(f"{tmp}/{f}.t.blend") as (a, b): b.collections = [name]
    c = b.collections[0]; c.use_fake_user = False; s.collection.children.link(c); bpy.context.view_layer.update()
    e = bpy.data.objects.new(name.split('  ')[0] + '  move me', None); e.empty_display_type = 'ARROWS'; e.empty_display_size = 6; c.objects.link(e)
    for o in c.all_objects:
        if o is not e: o.parent = e
    e.location = (0, y, 0)
    t = bpy.data.curves.new(name, 'FONT'); t.body = name; t.size = 2.4; t.align_x = 'LEFT'; t.materials.append(mat('Name ' + name[5], (.02, .05, .05))); to = bpy.data.objects.new('Name ' + name, t); to.location = (36, y - 1, .03); to.rotation_euler = (0, 0, math.pi / 2); to.location.y = y - 14 if name[5] == '1' else y - 15; stage.objects.link(to)
g = bpy.data.meshes.new('Ground'); g.from_pydata([(-300, -300, 0), (300, -300, 0), (300, 400, 0), (-300, 400, 0)], [], [(0, 1, 2, 3)]); g.materials.append(mat('Ground', (.42, .43, .44), .95)); go = bpy.data.objects.new('Ground', g); go.location.z = -.02; go.hide_select = True; stage.objects.link(go)
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3.2; l.angle = .12; lo = bpy.data.objects.new('Sun', l); lo.rotation_euler = (math.radians(48), math.radians(12), math.radians(40)); stage.objects.link(lo)
w = bpy.data.worlds.new('Sky'); s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.62, .69, .76, 1); bg.inputs[1].default_value = .55
def cam(n, at, to, lens=40):
    c = bpy.data.objects.new(n, bpy.data.cameras.new(n)); c.data.lens = lens; c.data.clip_end = 1500; c.location = at; c.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); stage.objects.link(c); return c
A = cam('All three', (112, -38, 62), (0, 42, 2), 38); B = cam('From above', (0, 40, 190), (0, 40.01, 0), 30)
B.rotation_euler = (0, 0, math.pi / 2)
s.camera = A; s.render.resolution_x, s.render.resolution_y = 1920, 1080; s.view_settings.view_transform = 'AgX'
for scr in bpy.data.screens:
    for ar in scr.areas:
        for sp in ar.spaces:
            if sp.type == 'VIEW_3D': sp.shading.type = 'MATERIAL'; sp.clip_end = 2000
out = f"{con}/breakwater-three-tiers.blend"; bpy.ops.wm.save_as_mainfile(filepath=out, relative_remap=True); bpy.ops.file.make_paths_relative()
miss = [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]; bpy.ops.wm.save_mainfile()
print('@ saved', round(os.path.getsize(out) / 1e6), 'MB objects', len(bpy.data.objects), 'images', len(bpy.data.images), 'missing', len(miss), miss[:5])
s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.use_denoising = True; s.cycles.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = 10
for c, n in ((A, 'tiers'), (B, 'tiers_top')): s.camera = c; s.render.filepath = f"{con}/{n}.png"; bpy.ops.render.render(write_still=True)
