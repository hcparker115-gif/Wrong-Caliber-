"""Shared modeling kit for Wrong Caliber. Run scripts with: blender -b --factory-startup -P <script>.py
Units are meters, Z up, guns point along +X, origin on the ground at the mounting point (ammo: center of base).
Workflow: reset() -> model with the helpers -> asset = finish(name, parts) -> render(asset, ...) -> bake(asset) -> export(asset)
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPORT, RENDERS = os.path.join(ROOT, 'Export'), os.path.join(ROOT, 'Renders')
os.makedirs(EXPORT, exist_ok=True); os.makedirs(RENDERS, exist_ok=True)
MATS = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
    s = bpy.context.scene; s.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    s.cycles.device = 'GPU'; s.cycles.use_denoising = True; s.unit_settings.system = 'METRIC'
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'


# ---------- materials: every one exposes BC / R / M so it can be baked for Unreal ----------
def _hex(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return (*[x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c], 1)


def mat(name, base, rough=.5, metal=0., wear='#8f8c86', wear_rough=.32, wear_metal=1., wear_amt=.5, dirt='#2b2117', dirt_amt=.5,
        var=.12, bump=.12, scale=1., edge=.004, streaks=.25, brushed=0., patina=.35, scratch=.35, rust=0.):
    """Painted or bare surface with chipped edges, cavity grime, rain streaks and fine bump.
    edge: width in meters of the worn edge (about 1/200 of the part). scale: larger = finer noise."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()

    def put(v, sock):
        if isinstance(v, bpy.types.NodeSocket): L.new(v, sock)
        else: sock.default_value = v

    def math_(op, a, b=0., clamp=True):
        x = N.new('ShaderNodeMath'); x.operation = op; x.use_clamp = clamp; put(a, x.inputs[0]); put(b, x.inputs[1]); return x.outputs[0]

    def mix(f, a, b, col=True):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA' if col else 'FLOAT'
        for s, v in zip([i for i in x.inputs if i.enabled], (f, a, b)): put(v, s)
        return [o for o in x.outputs if o.enabled][0]

    def ramp(v, lo, hi):
        x = N.new('ShaderNodeMapRange'); x.clamp = True; put(v, x.inputs[0]); x.inputs[1].default_value = lo; x.inputs[2].default_value = hi; return x.outputs[0]
    co = N.new('ShaderNodeTexCoord').outputs['Object']

    def noise(sc, det=6, stretch=None, turn=None):
        t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc * scale; t.inputs['Detail'].default_value = det; t.inputs['Roughness'].default_value = .62; src = co
        if stretch: mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; src = mp.outputs[0]; pre = co
        if stretch and turn: rt = N.new('ShaderNodeMapping'); rt.inputs['Rotation'].default_value = turn; L.new(co, rt.inputs[0]); pre = rt.outputs[0]
        if stretch: L.new(pre, mp.inputs[0])
        L.new(src, t.inputs['Vector']); return t.outputs[0]
    big, mid, fine = noise(3), noise(14, 8), noise(90, 4)
    geo = N.new('ShaderNodeNewGeometry'); bev = N.new('ShaderNodeBevel'); bev.samples = 6; bev.inputs['Radius'].default_value = edge
    dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; L.new(geo.outputs['Normal'], dot.inputs[1])
    # a wider bevel finds the edge even where the mesh itself is already rounded
    wide = N.new('ShaderNodeBevel'); wide.samples = 8; wide.inputs['Radius'].default_value = edge * 2.6; L.new(wide.outputs[0], dot.inputs[0])
    curve = math_('SUBTRACT', 1., dot.outputs['Value'])
    ao = N.new('ShaderNodeAmbientOcclusion'); ao.samples = 8; ao.inputs['Distance'].default_value = max(edge * 14, .001)
    cav = math_('SUBTRACT', 1., ao.outputs['AO'])
    # probing from inside the metal finds every outside corner, rounded or not
    ins = N.new('ShaderNodeAmbientOcclusion'); ins.samples = 12; ins.inside = True; ins.only_local = True; ins.inputs['Distance'].default_value = edge * 1.8
    corner = ramp(math_('SUBTRACT', 1., ins.outputs['AO']), .05, .30)
    convex = math_('MULTIPLY', math_('MAXIMUM', corner, ramp(curve, .004, .07)), math_('SUBTRACT', 1., ramp(cav, .25, .6)))
    chips = ramp(math_('ADD', math_('MULTIPLY', convex, .75), math_('MULTIPLY', mid, .55), False), 1.04 - .42 * wear_amt, 1.08 - .42 * wear_amt)
    flakes = ramp(mid, .84 - .13 * wear_amt, .86 - .13 * wear_amt)
    worn = math_('MAXIMUM', chips, math_('MULTIPLY', flakes, min(1, wear_amt * 1.4)))
    halo = 0.
    if rust:      # weathered paint: big irregular losses near corners with a rusty rim, instead of even flecks
        ed = N.new('ShaderNodeAmbientOcclusion'); ed.samples = 8; ed.inside = True; ed.only_local = True; ed.inputs['Distance'].default_value = edge * 2.2
        loss = math_('ADD', noise(6, 9), math_('MULTIPLY', ramp(math_('SUBTRACT', 1., ed.outputs['AO']), .03, .35), .2), False)
        worn = math_('MAXIMUM', math_('MAXIMUM', chips, math_('MULTIPLY', flakes, .35 * wear_amt)), ramp(loss, .69, .70)); halo = math_('MULTIPLY', ramp(loss, .63, .69), rust)
    run = ramp(noise(9, 4, (1, 1, .06)), .52, .8)
    grime = math_('ADD', math_('MULTIPLY', ramp(cav, .12, .75), dirt_amt * 1.3), math_('MULTIPLY', math_('MULTIPLY', run, ramp(big, .35, .7)), streaks * dirt_amt * 1.6))
    # tarnish blotches and hairline scratches: what stops clean metal looking computer-made
    blotch = math_('MULTIPLY', ramp(math_('ADD', math_('MULTIPLY', mid, .6), math_('MULTIPLY', big, .4), False), .47, .64), patina)
    sc1 = ramp(noise(75, 1, (1, 1, .03), (.5, .35, 0)), .70, .715); sc2 = ramp(noise(60, 1, (.025, 1, 1), (.3, .9, .45)), .70, .715); hair = math_('MULTIPLY', math_('MULTIPLY', math_('MAXIMUM', sc1, sc2), ramp(big, .46, .62)), scratch)
    b = _hex(base); dark = tuple(max(0, c * (1 - var * 2.2)) for c in b[:3]) + (1,); lite = tuple(min(1, c * (1 + var * 1.4)) for c in b[:3]) + (1,)
    bc = mix(ramp(big, .3, .7), dark, lite); bc = mix(blotch, bc, _hex(dirt)); bc = mix(hair, bc, _hex(wear)); bc = mix(halo, bc, _hex('#5a2f18')) if rust else bc; bc = mix(worn, bc, _hex(wear)); bc = mix(math_('MULTIPLY', grime, .85), bc, _hex(dirt))
    r = math_('ADD', rough - .1, math_('MULTIPLY', mid, .2)); r = math_('ADD', r, math_('MULTIPLY', blotch, .45)); r = mix(halo, r, .88, False) if rust else r; r = mix(worn, r, float(wear_rough), False); r = mix(grime, r, .92, False)
    me = mix(worn, float(metal), float(wear_metal), False); me = mix(grime, me, 0., False)
    h = math_('ADD', math_('MULTIPLY', fine, .35), math_('MULTIPLY', math_('SUBTRACT', 1., math_('MAXIMUM', worn, hair)), .5), False)
    if brushed: h = math_('ADD', h, math_('MULTIPLY', noise(60, 2, (.03, 1, 1)), brushed), False)
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = edge * .6; L.new(h, bp.inputs['Height']); L.new(bev.outputs[0], bp.inputs['Normal'])
    s = N.new('ShaderNodeBsdfPrincipled'); put(bc, s.inputs['Base Color']); put(r, s.inputs['Roughness']); put(me, s.inputs['Metallic']); L.new(bp.outputs[0], s.inputs['Normal'])
    o = N.new('ShaderNodeOutputMaterial'); o.name = 'OUT'; L.new(s.outputs[0], o.inputs[0])
    for tag, sock in (('BC', bc), ('R', r), ('M', me)): x = N.new('NodeReroute'); x.name = tag; L.new(sock, x.inputs[0])
    MATS[name] = m; return m


SURFACES = {
    'olive':    dict(base='#4a4d35', rough=.62, wear_amt=.55, dirt_amt=.6),
    'hazard':   dict(base='#c08a16', rough=.55, wear_amt=.75, wear='#5a4536', wear_metal=.4, wear_rough=.7, dirt_amt=.7),
    'grey':     dict(base='#5c6062', rough=.58, wear_amt=.5, dirt_amt=.65),
    'gunmetal': dict(base='#23262a', rough=.42, metal=.85, wear='#7d7f82', wear_amt=.4, dirt_amt=.35, brushed=.15),
    'steel':    dict(base='#85878a', rough=.36, metal=1., wear='#b9babb', wear_amt=.3, dirt_amt=.55, brushed=.3),
    'rust':     dict(base='#5d3420', rough=.85, wear='#33251d', wear_metal=.2, wear_rough=.8, wear_amt=.8, dirt_amt=.5, var=.3, bump=.35),
    'rubber':   dict(base='#17181a', rough=.82, wear='#3a3936', wear_metal=0., wear_rough=.9, wear_amt=.35, dirt='#5b5141', dirt_amt=.5),
    'wood':     dict(base='#5b3a22', rough=.6, wear='#8b6a48', wear_metal=0., wear_rough=.7, wear_amt=.45, dirt_amt=.5, var=.25, brushed=.5),
    'concrete': dict(base='#8b887f', rough=.9, wear='#a9a69c', wear_metal=0., wear_rough=.92, wear_amt=.6, dirt='#3b372f', dirt_amt=.8, var=.2, bump=.4),
    'brass':    dict(base='#b8893b', rough=.27, metal=1., wear='#e8c987', wear_amt=.4, dirt='#4a3214', dirt_amt=.5, patina=.6, var=.1, brushed=.12),
    'copper':   dict(base='#a55a36', rough=.3, metal=1., wear='#dc9a74', wear_amt=.4, dirt='#3f2115', dirt_amt=.5, patina=.6),
    'shellred': dict(base='#9c1d18', rough=.45, wear='#b9554d', wear_metal=0., wear_rough=.6, wear_amt=.3, dirt_amt=.45),
    'tipgreen': dict(base='#2f7a37', rough=.4, wear='#a55a36', wear_amt=.35, dirt_amt=.3),
    'tipblue':  dict(base='#1f4fa8', rough=.4, wear='#a55a36', wear_amt=.35, dirt_amt=.3),
    'orange':   dict(base='#cf5a14', rough=.48, wear='#8f8c86', wear_amt=.45, dirt_amt=.45)}


def lib(k, edge=.004, scale=1.):
    """The game's standard surfaces. Use these before inventing new ones, so everything matches."""
    return mat(f'{k}_{edge:g}_{scale:g}', edge=edge, scale=scale, **SURFACES[k])


# ---------- modeling ----------
def _obj(name, me, m):
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if m: me.materials.append(m)
    return o


def _bevel(o, w, seg):
    if w > 0: b = o.modifiers.new('bev', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(32)


def _mesh(bm, name):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return me


def box(size, loc=(0, 0, 0), m=None, bevel=.004, seg=3, rot=(0, 0, 0), taper=None, name='box'):
    """taper=(x,y): scale of the top face."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        t = taper if taper and v.co.z > 0 else (1, 1); v.co = Vector((v.co.x * size[0] * t[0], v.co.y * size[1] * t[1], v.co.z * size[2]))
    o = _obj(name, _mesh(bm, name), m); o.location = loc; o.rotation_euler = rot; _bevel(o, bevel, seg); return o


def lathe(profile, m=None, seg=48, axis='Z', loc=(0, 0, 0), rot=(0, 0, 0), bevel=0, name='lathe'):
    """profile: [(radius, height)...] bottom to top. radius 0 closes an end. axis: direction the height runs."""
    bm = bmesh.new(); rings = []
    for r, z in profile:
        rings.append([bm.verts.new((0, 0, z))] if r <= 1e-7 else [bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg; f = ([a[0]] if len(a) == 1 else [a[i], a[j]]) + ([b[0]] if len(b) == 1 else [b[j], b[i]])
            if len(f) > 2: bm.faces.new(f)
    me = _mesh(bm, name)
    if axis == 'X': me.transform(Matrix.Rotation(math.pi / 2, 4, 'Y'))
    if axis == 'Y': me.transform(Matrix.Rotation(-math.pi / 2, 4, 'X'))
    o = _obj(name, me, m); o.location = loc; o.rotation_euler = rot; _bevel(o, bevel, 2); return o


def cyl(r, h, loc=(0, 0, 0), m=None, axis='Z', seg=32, bevel=.003, r2=None, rot=(0, 0, 0), name='cyl'):
    r2 = r if r2 is None else r2; return lathe([(0, -h / 2), (r, -h / 2), (r2, h / 2), (0, h / 2)], m, seg, axis, loc, rot, bevel, name)


def tube(r, ri, h, loc=(0, 0, 0), m=None, axis='Z', seg=40, bevel=.002, rot=(0, 0, 0), name='tube'):
    o = lathe([(ri, -h / 2), (r, -h / 2), (r, h / 2), (ri, h / 2), (ri, -h / 2)], m, seg, axis, loc, rot, 0, name)
    w = o.modifiers.new('weld', 'WELD'); w.merge_threshold = 1e-6; _bevel(o, bevel, 2); return o


def poly(points, depth, m=None, plane='XZ', loc=(0, 0, 0), bevel=.004, seg=3, rot=(0, 0, 0), name='poly'):
    """Extruded outline, centered on its thickness. The way to get real silhouettes instead of boxes."""
    bm = bmesh.new(); f = {'XZ': lambda a, b, d: (a, d, b), 'XY': lambda a, b, d: (a, b, d), 'YZ': lambda a, b, d: (d, a, b)}[plane]
    a = [bm.verts.new(f(x, y, -depth / 2)) for x, y in points]; b = [bm.verts.new(f(x, y, depth / 2)) for x, y in points]
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(len(a)): j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
    o = _obj(name, _mesh(bm, name), m); o.location = loc; o.rotation_euler = rot; _bevel(o, bevel, seg); return o


def pipe(points, r, m=None, seg=12, name='pipe', cyclic=False):
    """Smooth tube through points: cables, hoses, rails, handles."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = max(2, seg // 4); c.resolution_u = 8; c.use_fill_caps = True
    s = c.splines.new('BEZIER'); s.bezier_points.add(len(points) - 1); s.use_cyclic_u = cyclic
    for p, q in zip(s.bezier_points, points): p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o); me.materials.clear(); return _obj(name, me, m)


def bolt(loc, r=.012, m=None, axis='Z', flip=False):
    """Hex bolt on a washer. axis: the way the head faces."""
    k = -1 if flip else 1; ax = {'X': Vector((1, 0, 0)), 'Y': Vector((0, 1, 0)), 'Z': Vector((0, 0, 1))}[axis] * k; m = m or lib('steel', r * .1)
    return [cyl(r * 1.45, r * .25, Vector(loc) + ax * r * .12, m, axis, 24, r * .06), cyl(r, r * .7, Vector(loc) + ax * r * .55, m, axis, 6, r * .1)]


def cut(o, *tools):
    """Boolean subtract. The cutters are deleted by finish()."""
    for t in tools:
        b = o.modifiers.new('cut', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.object = t
        o.modifiers.move(len(o.modifiers) - 1, 0); t.hide_render = True; t['cutter'] = 1
    return o


def dup(o, loc=None, rot=None, mirror=None):
    d = o.copy(); d.data = o.data.copy(); bpy.context.collection.objects.link(d)
    if loc is not None: d.location = loc
    if rot is not None: d.rotation_euler = rot
    if mirror: bpy.context.view_layer.update(); d.matrix_world = Matrix.Scale(-1, 4, Vector([1 if a == mirror else 0 for a in 'XYZ'])) @ o.matrix_world
    return d


def flat(x): return [y for i in x for y in (flat(i) if isinstance(i, (list, tuple)) else [i])]


def finish(name, parts, smooth=38):
    """Applies modifiers, joins the parts, sets shading, unwraps. Returns one object with its origin at the world origin."""
    parts = flat(parts); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); new = []
    for o in parts:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0: me.flip_normals()
        new.append(_obj(o.name, me, None))
    for o in set(parts) | {o for o in bpy.data.objects if o.get('cutter')}: bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in new: o.select_set(True)
    bpy.context.view_layer.objects.active = new[0]
    if len(new) > 1: bpy.ops.object.join()
    a = bpy.context.object; a.name = a.data.name = name; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
    print(f'ASSET {name}: {sum(len(p.vertices) - 2 for p in a.data.polygons):,} triangles, size', [round(v, 3) for v in a.dimensions]); return a


# ---------- output ----------
def bake(a, size=2048, samples=16):
    """Base color, roughness, metallic and normal to Export/<name>/, then swaps in one game material."""
    d = os.path.join(EXPORT, a.name); os.makedirs(d, exist_ok=True); s = bpy.context.scene; s.cycles.samples = samples; s.cycles.use_denoising = False
    # bake alone: anything overlapping would print its shadow into the grime
    seen = [(o, o.hide_render) for o in bpy.data.objects]
    for o, _ in seen: o.hide_render = o is not a
    bpy.ops.object.select_all(action='DESELECT'); a.select_set(True); bpy.context.view_layer.objects.active = a; mats = [m for m in a.data.materials if m]; img = {}
    for tag, suf in (('BC', 'BaseColor'), ('R', 'Roughness'), ('M', 'Metallic'), ('N', 'Normal')):
        i = img[tag] = bpy.data.images.new(f'T_{a.name}_{suf}', size, size); i.colorspace_settings.name = 'sRGB' if tag == 'BC' else 'Non-Color'
        for m in mats:
            nt = m.node_tree; t = nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); t.name = 'BAKE'; t.image = i; nt.nodes.active = t
            if tag != 'N':
                e = nt.nodes.get('EMI') or nt.nodes.new('ShaderNodeEmission'); e.name = 'EMI'
                nt.links.new(nt.nodes[tag].outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], nt.nodes['OUT'].inputs[0])
            else: nt.links.new(next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED').outputs[0], nt.nodes['OUT'].inputs[0])
        bpy.ops.object.bake(type='NORMAL' if tag == 'N' else 'EMIT', margin=8)
        i.filepath_raw = os.path.join(d, i.name + '.png'); i.file_format = 'PNG'; i.save()
    g = bpy.data.materials.new('M_' + a.name); g.use_nodes = True; nt = g.node_tree; p = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
    for tag, inp in (('BC', 'Base Color'), ('R', 'Roughness'), ('M', 'Metallic'), ('N', 'Normal')):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img[tag]
        if tag == 'N': k = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], k.inputs['Color']); nt.links.new(k.outputs[0], p.inputs[inp])
        else: nt.links.new(t.outputs[0], p.inputs[inp])
    a.data.materials.clear(); a.data.materials.append(g)
    for q in a.data.polygons: q.material_index = 0
    s.cycles.use_denoising = True
    for o, h in seen: o.hide_render = h


def export(a):
    d = os.path.join(EXPORT, a.name); os.makedirs(d, exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT'); a.select_set(True); bpy.context.view_layer.objects.active = a
    bpy.ops.export_scene.fbx(filepath=os.path.join(d, f'SM_{a.name}.fbx'), use_selection=True, mesh_smooth_type='FACE', use_tspace=True, apply_scale_options='FBX_SCALE_ALL')


def render(objs, fname, yaw=-35, pitch=16, fill=1.12, res=(1600, 900), samples=128, lens=65, focus=None, focus_radius=None):
    """Overcast yard-like studio shot into Renders/. yaw: camera angle around Z, 0 looks along +Y. focus/focus_radius: close-ups."""
    objs = objs if isinstance(objs, (list, tuple)) else [objs]; s = bpy.context.scene; bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo, hi = Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])
    c = Vector(focus) if focus else (lo + hi) / 2; BR = (hi - lo).length / 2; R = focus_radius or BR
    for o in [o for o in bpy.data.objects if o.get('studio')]: bpy.data.objects.remove(o)

    def add(o): o['studio'] = 1; bpy.context.collection.objects.link(o); return o
    w = bpy.data.worlds.get('W') or bpy.data.worlds.new('W'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.50, .56, .64, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8; s.view_settings.exposure = .55
    k = BR * 40; fm = bpy.data.meshes.new('floor'); fm.from_pydata([(-k, -k, 0), (k, -k, 0), (k, k, 0), (-k, k, 0)], [], [(0, 1, 2, 3)])
    fl = add(bpy.data.objects.new('floor', fm)); fl.location = (c.x, c.y, lo.z - BR * 1e-4)
    fm.materials.append(mat('floor', '#6b675e', .85, wear='#7d786d', wear_metal=0., wear_rough=.9, wear_amt=.2, dirt_amt=0., var=.25, bump=.3, scale=.6 / max(BR, .02), edge=BR * .01))
    a = math.radians(yaw); f = Vector((math.sin(a), math.cos(a), 0)); side = Vector((f.y, -f.x, 0)); up = Vector((0, 0, 1))
    for nm, pos, en, sz, col in (('key', -f * 1.3 - side * 1.9 + up * 2.3, 120, 1.3, (1, .93, .82)), ('rim', f * 1.9 + side * 1.2 + up * 1.5, 85, .9, (.78, .88, 1)), ('fill', -f * 1.2 + side * 2.2 + up * .8, 55, 2.4, (.85, .92, 1))):
        l = bpy.data.lights.new(nm, 'AREA'); l.energy = en * BR * BR; l.size = sz * BR; l.color = col; o = add(bpy.data.objects.new(nm, l))
        o.location = (lo + hi) / 2 + pos * BR * 1.5; o.rotation_euler = ((lo + hi) / 2 - o.location).to_track_quat('-Z', 'Y').to_euler()
    cam = add(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); cam.data.lens = lens; cam.data.clip_start = R * .01; cam.data.clip_end = BR * 200
    e = math.radians(pitch); v = -f * math.cos(e) + up * math.sin(e); s.render.resolution_x, s.render.resolution_y = res
    cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); s.camera = cam
    if focus: dist = R * lens / 18 * res[0] / res[1]
    else:
        q = cam.rotation_euler.to_matrix().transposed(); tx = 18 / lens; ty = tx * res[1] / res[0]
        dist = max(max(abs((q @ (p - c)).x) / tx, abs((q @ (p - c)).y) / ty) + (q @ (p - c)).z for p in pts) * fill
    cam.location = c + v * dist; s.cycles.samples = samples; s.render.filepath = os.path.join(RENDERS, fname)
    s.render.image_settings.file_format = 'JPEG' if fname.endswith('.jpg') else 'PNG'; bpy.ops.render.render(write_still=True); print('RENDER', fname)
