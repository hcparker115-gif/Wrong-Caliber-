"""The wall: 4 m modules in three tiers, plus the things bolted to it. "-- --final" bakes and exports.
Module origin: ground, center of the wall line. Zombies come from +X, defenders stand on the -X side. Modules repeat every 4 m along Y.
  Wall_T1  scrap: pallets, corrugated sheet, tyres, sandbags      top of walkway 1.6 m, parapet 2.6 m
  Wall_T2  precast concrete barriers with bolted steel straps     same heights, so guards never need moving
  Wall_T3  riveted steel armor with angled plow and spikes        same heights
  Wall_Walkway (behind every tier), Wall_Wire (2 m roll), Wall_Floodlight, Wall_PA (horn speakers; the siren)
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wckit import *
reset(); random.seed(21); pi = math.pi; rnd = random.Random(4)
S = dict(patina=.55, scratch=.5)
wood = mat('wl pallet', '#6f5a41', .85, 0., wear='#a08a6a', wear_metal=0., wear_rough=.9, wear_amt=.7, dirt='#2b231a', dirt_amt=.85, edge=.006, scale=3, var=.35, brushed=.6, bump=.35, streaks=.6, **S)
tin = mat('wl tin', '#7b7f7e', .5, .55, wear='#6a3a20', wear_metal=.1, wear_rough=.9, wear_amt=.95, dirt='#3a2417', dirt_amt=.9, edge=.0008, scale=1.6, var=.2, streaks=.95, bump=.3, **S)
tinr = mat('wl tin red', '#6e3127', .6, .2, wear='#8b8780', wear_amt=.9, dirt='#2a1a12', dirt_amt=.9, edge=.0008, scale=1.6, var=.25, streaks=.95, bump=.3, **S)
con = mat('wl concrete', '#8d8a81', .92, 0., wear='#b0ada3', wear_metal=0., wear_rough=.95, wear_amt=.75, dirt='#35322b', dirt_amt=.9, edge=.018, scale=1.5, var=.22, streaks=.8, bump=.6, patina=.5, scratch=.15)
arm = mat('wl armor', '#4d5350', .58, .25, wear='#a19c92', wear_amt=.85, dirt='#33210f', dirt_amt=.85, edge=.007, scale=1.8, var=.2, streaks=.9, bump=.25, **S)
frm = mat('wl frame', '#34383a', .55, .5, wear='#8c7a62', wear_amt=.85, dirt='#33210f', dirt_amt=.8, edge=.005, scale=2.5, streaks=.7, **S)
rst = mat('wl rust', '#6b3d24', .88, .1, wear='#8c5a36', wear_metal=.2, wear_rough=.8, wear_amt=.7, dirt='#26160d', dirt_amt=.7, edge=.004, scale=3, var=.35, bump=.5, patina=.6, scratch=.2)
bag = mat('wl sandbag', '#8c7a58', .95, 0., wear='#a99871', wear_metal=0., wear_rough=.95, wear_amt=.35, dirt='#3c3122', dirt_amt=.95, edge=.005, scale=7, var=.3, bump=1., patina=.6, scratch=0.)
tyre = mat('wl tyre', '#1d1d1c', .88, 0., wear='#4a4740', wear_metal=0., wear_rough=.95, wear_amt=.6, dirt='#5d5341', dirt_amt=.95, edge=.006, scale=3, bump=.4, patina=.6, scratch=.2)
hz = mat('wl hazard', '#c08a16', .6, 0., wear='#4f4338', wear_metal=.3, wear_rough=.8, wear_amt=.95, dirt_amt=.7, edge=.0012, scale=3, streaks=.7, **S)
ink = mat('wl ink', '#17150f', .85, wear_amt=0., dirt_amt=.1, edge=.0002, scale=4, patina=.15, scratch=0.)
wht = mat('wl paint', '#c9c3b2', .8, 0., wear='#8d8a81', wear_metal=0., wear_rough=.95, wear_amt=1., dirt_amt=.5, edge=.0004, scale=5, patina=.5, scratch=.4)
lens = mat('wl lens', '#dfe6e2', .12, 0., wear='#a9aba6', wear_metal=0., wear_amt=.1, dirt_amt=.5, edge=.002, scale=6, patina=.3, scratch=.3)
st, rb = lib('steel', .002, 5), lib('rubber', .003, 5)
FRONT, BACK = (pi / 2, 0, pi / 2), (pi / 2, 0, -pi / 2)           # stencil facing +X (zombies) or -X (staff)


def stencil(text, size, loc, rot, m=None):
    c = bpy.data.curves.new('txt', 'FONT'); c.body = text; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .0012; c.offset = size * .02; c.space_line = .9; c.resolution_u = 3
    o = bpy.data.objects.new('txt', c); bpy.context.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear()
    o = bpy.data.objects.new('txt', me); bpy.context.collection.objects.link(o); me.materials.append(m or ink); o.location = loc; o.rotation_euler = rot; return o


def limb(p, q, r, m, seg=16, bevel=None):
    p, q = Vector(p), Vector(q); o = cyl(r, (q - p).length, (p + q) / 2, m, 'Z', seg, r * .15 if bevel is None else bevel); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (q - p).to_track_quat('Z', 'Y'); return o


def beam(p, q, w, h, m, bevel=.004):
    """I-beam between two points."""
    p, q = Vector(p), Vector(q); L = (q - p).length; t = w * .11
    o = poly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h / 2 + t), (t / 2, -h / 2 + t * 1.4), (t / 2, h / 2 - t * 1.4), (w / 2, h / 2 - t), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, h / 2 - t), (-t / 2, h / 2 - t * 1.4), (-t / 2, -h / 2 + t * 1.4), (-w / 2, -h / 2 + t)], L, m, 'XY', (p + q) / 2, bevel, 2)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (q - p).to_track_quat('Z', 'Y'); return o


def corrugated(w, h, loc, m, rot=(0, 0, 0), pitch=.076, amp=.010, dents=3, seed=0):
    """Sheet in the YZ plane, waves running up and down, with bends and torn bottom corners."""
    r = random.Random(seed); ny, nz = int(w / pitch * 8), max(6, int(h / .10)); bm = bmesh.new(); D = [(r.uniform(-w / 2, w / 2), r.uniform(0, h), r.uniform(.12, .32), r.uniform(-.05, .05)) for _ in range(dents)]; V = []
    for j in range(nz + 1):
        row = []
        for i in range(ny + 1):
            y, z = -w / 2 + w * i / ny, h * j / nz; x = amp * math.sin(2 * pi * y / pitch) + sum(d * math.exp(-((y - a) ** 2 + (z - b) ** 2) / s ** 2) for a, b, s, d in D); e = max(0, abs(y) - w * .40) / (w * .10)
            x += .035 * e ** 2 * math.sin(z * 5 + seed); row.append(bm.verts.new((x, y, z + .008 * math.sin(y * 9 + seed) * (j == nz))))
        V.append(row)
    for j in range(nz):
        for i in range(ny): bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
    me = bpy.data.meshes.new('tin'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('tin', me); bpy.context.collection.objects.link(o); me.materials.append(m); o.location = loc; o.rotation_euler = rot
    k = o.modifiers.new('s', 'SOLIDIFY'); k.thickness = .0022; return o


def plank(p, q, w, t, m=None, up=(1, 0, 0), k=0):
    """Weathered board with split, uneven ends."""
    r = random.Random(k); p, q = Vector(p), Vector(q); L = (q - p).length; n = 10; bm = bmesh.new(); rings = []; bow = r.uniform(-.008, .008)
    for i in range(n + 1):
        z = -L / 2 + L * i / n; b = bow * (1 - (2 * i / n - 1) ** 2); f = r.uniform(.985, 1.01); rings.append([bm.verts.new((sx * w / 2 * f, sy * t / 2 + b, z + (r.uniform(-.012, .012) if i in (0, n) else 0))) for sx, sy in ((-1, -1), (-.33, -1.02), (.33, -.98), (1, -1), (1, 1), (.33, 1.02), (-.33, .98), (-1, 1))])
    for a, b in zip(rings, rings[1:]):
        for i in range(8): bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1]); o = bpy.data.objects.new('plank', bpy.data.meshes.new('plank')); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); bpy.context.collection.objects.link(o); o.data.materials.append(m or wood)
    z = (q - p).normalized(); y = Vector(up); x = y.cross(z).normalized(); y = z.cross(x); o.matrix_world = Matrix.Translation((p + q) / 2) @ Matrix((x, y, z)).transposed().to_4x4(); b = o.modifiers.new('bev', 'BEVEL'); b.width = .004; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = .7; return o


def nail(loc, axis='X', r=.007): return cyl(r, .006, loc, rst, axis, 10, .0015)


def sandbag(loc, size, yaw, k):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=9, use_grid_fill=True); r = random.Random(k); ph = [r.uniform(0, 6) for _ in range(6)]
    for v in bm.verts:
        x, y, z = v.co; e = 4.4; n = (abs(x) ** e + abs(y) ** e + abs(z) ** e) ** (1 / e); x, y, z = x / n, y / n, z / n
        y *= 1 + .06 * math.sin(x * 4 + ph[0]); z *= (1 - .42 * abs(x) ** 6) * (1 + .12 * math.sin(x * 3 + ph[1]) + .07 * math.sin(y * 4 + ph[2])); z = max(z, -.9); w = .012 * (math.sin(x * 21 + y * 5 + ph[3]) + math.sin(y * 17 - x * 7 + ph[4])); v.co = (x * size[0] / 2 * (1 + w), y * size[1] / 2 * (1 + w), z * size[2] / 2 * (1 + 2 * w))
    me = bpy.data.meshes.new('bag'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('bag', me); bpy.context.collection.objects.link(o); me.materials.append(bag); o.location = loc; o.rotation_euler = (r.uniform(-.05, .05), r.uniform(-.04, .04), yaw); c, s = math.cos(yaw), math.sin(yaw)
    return [o] + [box((.036, size[1] * .74, .008), (loc[0] + sx * size[0] * .492 * c, loc[1] + sx * size[0] * .492 * s, loc[2] + .004), bag, .003, 2, rot=(0, sx * .35, yaw)) for sx in (-1, 1)]


def bagrow(x, z, y0, y1, k, step=.47): n = round((y1 - y0) / step); return [sandbag((x + rnd.uniform(-.02, .02), y0 + (i + .5) * (y1 - y0) / n, z), (step * 1.06, .27, .165), pi / 2 + rnd.uniform(-.06, .06), k * 50 + i) for i in range(n)]


def tyre_(loc, rot, k=0):
    p = [(.19, -.085), (.20, -.10), (.27, -.108), (.315, -.095), (.330, -.075), (.334, -.03), (.334, .03), (.330, .075), (.315, .095), (.27, .108), (.20, .10), (.19, .085), (.205, .07), (.29, .07), (.29, -.07), (.205, -.07), (.19, -.085)]
    o = lathe(p, tyre, 56, 'Z', loc, rot); w = o.modifiers.new('weld', 'WELD'); w.merge_threshold = 1e-5; T = Matrix.Translation(loc) @ __import__('mathutils').Euler(rot).to_matrix().to_4x4(); out = [o]
    for i in range(36):
        for s in (-1, 1): b = box((.014, .034, .060), (0, 0, 0), tyre, .003, 1); b.matrix_world = T @ Matrix.Rotation((i + .25 * s) * pi / 18, 4, 'Z') @ Matrix.Translation((.334, 0, s * .042)) @ Matrix.Rotation(s * .35, 4, 'X'); out.append(b)
    return out


ALL = {}
def want(k): return not [a for a in sys.argv if a in NAMES] or k in sys.argv
NAMES = ('t1', 't2', 't3', 'walkopen', 'walk', 'wire', 'flood', 'pa')

for KIND in [k for k in ('walk', 'walkopen') if want(k)]:      # walkopen has a 1.3 m gap in the rail, where a ramp arrives
    P = []; OPEN = KIND == 'walkopen'
    for y in (-1.92, 0, 1.92): P += [limb((-.42, y, 0), (-.42, y, 1.50), .030, frm), limb((-1.50, y, 0), (-1.50, y, 1.56 if OPEN and y == 0 else 2.62), .030, frm), limb((-1.50, y, .10), (-.42, y, 1.35), .020, frm), box((.16, .16, .012), (-.42, y, .006), st, .003), box((.16, .16, .012), (-1.50, y, .006), st, .003), beam((-1.56, y, 1.50), (-.32, y, 1.50), .08, .10, frm)] + [tube(.041, .030, .06, (x, y, z), rst, seg=24) for x, z in ((-.42, 1.33), (-1.50, .12), (-1.50, 1.42), (-1.50, 2.08), (-1.50, 2.58)) if not (OPEN and y == 0 and z > 2)]
    P += [plank((-1.50 + i * .205, -2.0, 1.578), (-1.50 + i * .205, 2.0, 1.578), .19, .042, wood, (0, 0, 1), i) for i in range(6)] + [nail((-1.50 + i * .205 + d, y, 1.601), 'Z') for i in range(6) for y in (-1.92, 0, 1.92) for d in (-.055, .055)]
    RUNS = ((-2.0, -.66), (.66, 2.0)) if OPEN else ((-2.0, 2.0),)
    P += [limb((-1.50, a, z), (-1.50, b, z), .021, frm) for z in (2.10, 2.60) for a, b in RUNS] + [plank((-1.535, a, 1.69), (-1.535, b, 1.69), .16, .022, wood, (1, 0, 0), 40) for a, b in RUNS]
    if OPEN: P += [limb((-1.50, y, 1.50), (-1.50, y, 2.62), .030, frm) for y in (-.66, .66)] + [tube(.041, .030, .06, (-1.50, y, z), rst, seg=24) for y in (-.66, .66) for z in (2.08, 2.58)] + [plank((-1.60, -.62, 1.603), (-1.60, .62, 1.603), .16, .02, hz, (0, 0, 1), 41)]
    else: P += [box((.006, .62, .26), (-1.553, .9, 2.34), hz, .002), stencil('DAYS SINCE LAST\nINCIDENT:  0', .072, (-1.5570, .9, 2.34), BACK), limb((-1.53, .66, 2.45), (-1.53, .66, 2.60), .004, st, 8), limb((-1.53, 1.14, 2.45), (-1.53, 1.14, 2.60), .004, st, 8)]
    ALL[KIND] = finish('Wall_WalkOpen' if OPEN else 'Wall_Walkway', P)

if want('t1'):
    P = [beam((0, y, -.05), (0, y, 2.55), .10, .12, rst) for y in (-1.9, -.65, .65, 1.9)] + [limb((-.05, y, .9), (-.36, y, .0), .025, rst) for y in (-1.9, -.65, .65, 1.9)]
    sheets = [(1.12, 2.35, -1.45, .02, tin, .03), (1.05, 2.05, -.48, .06, tinr, -.04), (1.10, 2.45, .50, .0, tin, .02), (1.08, 2.20, 1.46, .05, tin, -.03)]
    for i, (w, h, y, z, m, a) in enumerate(sheets): P.append(corrugated(w, h, (.075 + .018 * (i % 2), y, z), m, (a, 0, 0), seed=i + 1)); P += [bolt((.098 + .018 * (i % 2), y + dy, zz), .011, axis='X') for dy in (-.42, 0, .42) for zz in (.35, 1.15, 1.95)]
    P += [plank((.125, -2.0, .62), (.13, -.1, .70), .19, .036, wood, (1, 0, 0), 1), plank((.13, -.3, 1.42), (.125, 2.0, 1.30), .19, .036, wood, (1, 0, 0), 2), plank((.16, -1.9, 1.85), (.16, -.2, 1.22), .16, .034, wood, (1, 0, 0), 3), plank((.16, .55, .30), (.16, 1.85, .98), .17, .034, wood, (1, 0, 0), 4)]
    P += [nail((.150, y, z), r=.008) for y, z in ((-1.85, .60), (-1.85, .66), (-.65, .65), (-.65, .71), (.65, 1.35), (.65, 1.41), (1.88, 1.28), (1.88, 1.34))]
    # an entire door, because someone had one
    P += [box((.045, .82, 1.90), (.212, .93, 1.02), mat('wl door', '#4e6660', .6, 0., wear='#8a745a', wear_metal=0., wear_rough=.85, wear_amt=.95, dirt_amt=.9, edge=.006, scale=2, streaks=.8, **S), .005, rot=(.05, 0, 0))] + [box((.022, .30, .62), (.236 - (zz - 1.02) * .05, .93 + s * .19, zz), MATS['wl door'], .005, rot=(.05, 0, 0)) for s in (-1, 1) for zz in (.62, 1.42)] + [lathe([(0, 0), (.012, 0), (.012, .035), (.030, .045), (.032, .065), (.020, .078), (0, .08)], st, 28, 'X', (.233, 1.27, 1.0)), stencil('PUSH', .10, (.2345, .93, 1.045), (pi / 2, 0, pi / 2), wht)]
    P += tyre_((.42, -1.52, .11), (0, 0, 0)) + tyre_((.40, -1.50, .33), (.04, .03, .4)) + tyre_((.36, -.84, .33), (0, pi / 2 - .20, 0)) + tyre_((.44, 1.62, .11), (0, 0, .2))
    for j, z in enumerate((2.52, 2.655)): P += bagrow(.01, z, -2.0 + (.0 if j == 0 else .22), 2.0 - (.0 if j == 0 else .28), 3 + j)
    P += [plank((.02, -2.0, 2.425), (.02, 2.0, 2.425), .27, .04, wood, (0, 0, 1), 9)]
    P += [limb((.10, y, 1.0 + z), (.62, y + dy, 1.12 + z), .011, rst, 10) for y, z, dy in ((-1.7, .1, .05), (-1.1, .25, -.08), (.1, .2, .06), (1.75, .05, -.1), (1.35, .5, .04))]
    ALL['t1'] = finish('Wall_T1', P)

if want('t2'):
    P = []
    for k, y in enumerate((-1.0, 1.0)):
        b = poly([(-.30, 0), (.42, 0), (.42, .14), (.20, .52), (.13, .80), (.13, 2.58), (.07, 2.64), (-.10, 2.64), (-.14, 2.60), (-.14, .80), (-.20, .52), (-.30, .14)], 1.975, con, 'XZ', (0, y, 0), .020, 4)
        chips = []
        for i in range(9):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rnd.uniform(.05, .13)); [setattr(v, 'co', v.co * rnd.uniform(.72, 1.15)) for v in bm.verts]; me = bpy.data.meshes.new('ch'); bm.to_mesh(me); bm.free(); c = bpy.data.objects.new('ch', me); bpy.context.collection.objects.link(c); side = rnd.choice((-1, 1)); c.location = rnd.choice([(.17, y + rnd.uniform(-.9, .9), rnd.uniform(1.02, 1.5)), (.10, y + side * 1.0, rnd.uniform(.4, 2.5)), (.12, y + rnd.uniform(-.9, .9), 2.66), (.45, y + rnd.uniform(-.8, .8), .16)]); chips.append(c)
        cut(b, *chips, *[cyl(.032, .10, (.13, y + dy, z), None, 'X', 24, 0) for dy in (-.62, .62) for z in (1.10, 2.05)]); P.append(b)
        P += [cyl(.028, .02, (.108, y + dy, z), con, 'X', 24, .003) for dy in (-.62, .62) for z in (1.10, 2.05)]
        for i in range(4): yy, zz = y + rnd.uniform(-.85, .85), rnd.uniform(1.08, 1.5); P.append(pipe([(.10, yy, zz), (.17, yy + .02, zz + .03), (.20, yy + .05, zz + .10)], .007, rst, 8))
    # steel straps, joint plate, lifting loops, tank-trap spikes along the toe
    for z in (.95, 1.62, 2.30): P += [box((.012, 3.98, .11), (.142, 0, z), frm, .003)] + [bolt((.149, y, z), .017, axis='X') for y in [-1.85 + i * .37 for i in range(11)]]
    P += [box((.014, .30, 1.55), (.152, 0, 1.62), arm, .004)] + [bolt((.160, sy * .11, z), .019, axis='X') for sy in (-1, 1) for z in (1.0, 1.3, 1.94, 2.24)]
    P += [pipe([(-.02, y - .07, 2.60), (-.02, y - .06, 2.70), (-.02, y, 2.735), (-.02, y + .06, 2.70), (-.02, y + .07, 2.60)], .010, rst, 10) for y in (-1.5, -.5, .5, 1.5)]
    for y in [-1.75 + i * .5 for i in range(8)]: P += [beam((.24, y, .30), (.86, y + rnd.uniform(-.05, .05), .78), .07, .08, rst, .003), box((.02, .16, .20), (.262, y, .345), frm, .003, rot=(0, -.52, 0))]
    P += [stencil('ZOMBIES MUST\nREPORT TO RECEPTION', .150, (.1312, -1.0, 1.96), FRONT, wht), stencil('RECEPTION\nIS CLOSED', .150, (.1312, 1.0, 1.96), FRONT, wht)]
    ALL['t2'] = finish('Wall_T2', P)

if want('t3'):
    P = [beam((-.06, y, 0), (-.06, y, 2.58), .14, .16, frm) for y in (-1.93, -.65, .65, 1.93)]
    # three rows of overlapping plates: a plow at the foot, armor above, a lip that leans out over the horde
    for i in range(3):
        y = -1.333 + i * 1.333; w = 1.315
        P += [poly([(.08, .86), (.095, .86), (.62, .06), (.62, .0), (.58, .0), (.08, .80)], w, arm, 'XZ', (0, y, 0), .004), poly([(.060, .80), (.085, .80), (.085, 1.72), (.060, 1.72)], w, arm, 'XZ', (0, y, 0), .004), poly([(.085, 1.66), (.112, 1.66), (.112, 2.32), (.30, 2.60), (.285, 2.625), (.085, 2.335)], w, arm, 'XZ', (0, y, 0), .004)]
        for z in (.90, 1.60): P += [cyl(.017, .014, (.090, y + d, z), st, 'X', 20, .006) for d in [-.60 + j * .12 for j in range(11)]]
        P += [cyl(.017, .014, (.117, y + d, z), st, 'X', 20, .006) for d in [-.60 + j * .12 for j in range(11)] for z in (1.72, 2.26)]
        P += [box((.030, .05, .80), (.105, y + d, 1.26), frm, .005) for d in (-.33, .33)]
        # firing slot with a sliding shutter
        P += [box((.030, .56, .20), (.120, y, 2.02), frm, .006), box((.020, .46, .10), (.131, y, 2.02), mat('wl void', '#060606', .95, wear_amt=0., dirt_amt=0., edge=.001), .002), box((.026, .24, .125), (.142, y + rnd.choice((-.10, .12)), 2.02), arm, .003), box((.012, .60, .018), (.140, y, 2.098), st, .002), box((.012, .60, .018), (.140, y, 1.942), st, .002)]
    for y in [-1.80 + i * .40 for i in range(10)]:
        a = .86; s = lathe([(.040, -.02), (.040, .03), (.028, .05), (.009, .30), (.002, .37), (0, .372)], st, 18, 'Z', (.36, y, .47), (0, a, 0)); P += [s, cyl(.062, .026, (.358, y, .458), frm, seg=28, bevel=.005, rot=(0, .99, 0))]
    P += [box((.030, .020, .87), (.355, y, .455), frm, .004, rot=(0, -.585, 0)) for y in (-.6665, .6665)] + [box((.07, 3.98, .06), (.0, 0, 2.60), frm, .006)]
    P += [limb((-.14, y, 1.3), (-.40, y, .02), .032, frm) for y in (-1.93, -.65, .65, 1.93)] + [limb((-.05, -1.93, .2), (-.05, -.65, 1.5), .018, frm), limb((-.05, .65, 1.5), (-.05, 1.93, .2), .018, frm)]
    for i in range(8): P.append(poly([(-.10, -.055), (-.02, -.055), (.10, .055), (.02, .055)], .003, ink, 'YZ', (.1155, -1.80 + i * .115, 2.18), .0005))
    P += [box((.005, .98, .115), (.1135, -1.40, 2.18), hz, .0005), stencil('PLEASE\nDIE QUIETLY', .092, (.1000, 0, 1.24), FRONT, wht), stencil('07', .30, (.0868, 1.333, 1.26), FRONT, wht)]
    ALL['t3'] = finish('Wall_T3', P)

if want('wire'):
    P = []; R0, turns = .30, 13; pts = []; n = turns * 20
    for s in (-1, 1): pts = [((R0 + .010 * math.sin(i * .9)) * math.cos(2 * pi * i / 20 * s + s), -1.0 + 2.0 * i / n, .31 + (R0 + .010 * math.cos(i * .7)) * math.sin(2 * pi * i / 20 * s + s)) for i in range(n + 1)]; P.append(pipe(pts, .0028, st, 6)); \
        P.extend(poly([(-.018, 0), (-.004, .0035), (0, .011), (.004, .0035), (.018, 0), (.004, -.0035), (0, -.011), (-.004, -.0035)], .0012, st, 'XZ', pts[i], 0, rot=(rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))) for i in range(3, n, 5))
    P += [limb((0, y, 0), (0, y, .68), .014, rst, 12) for y in (-.98, .98)] + [limb((0, y, .56), (-.42 * s, y, 0), .010, rst, 10) for y in (-.98, .98) for s in (-1, 1)] + [pipe([(0, -.98, .62), (0, 0, .600), (0, .98, .62)], .002, st, 6)]
    ALL['wire'] = finish('Wall_Wire', P)

if want('flood'):
    P = [limb((0, 0, 0), (0, 0, 2.30), .038, frm, 24), box((.24, .24, .016), (0, 0, .008), frm, .004), box((.10, .62, .06), (0, 0, 2.32), frm, .005)] + [bolt((sx * .085, sy * .085, .016), .012) for sx in (-1, 1) for sy in (-1, 1)] + [box((.012, .10, .20), (0, 0, .11), frm, .003), box((.20, .012, .20), (0, 0, .11), frm, .003), box((.13, .11, .20), (-.085, 0, 1.25), hz, .006), pipe([(-.09, 0, 1.35), (-.11, .02, 1.7), (-.06, .04, 2.1), (-.03, .10, 2.30)], .009, rb, 10), pipe([(-.09, 0, 1.15), (-.10, -.03, .8), (-.07, .0, .3), (-.20, .05, .03), (-.42, .10, .012)], .009, rb, 10)]
    for y in (-.21, .21):
        M = Matrix.Translation((.07, y, 2.52)) @ Matrix.Rotation(.30, 4, 'Y'); L = [box((.13, .34, .28), (0, 0, 0), arm, .012), box((.028, .37, .31), (.070, 0, 0), frm, .008), box((.012, .31, .25), (.079, 0, 0), lens, .003), box((.09, .36, .006), (.115, 0, .155), arm, .002, rot=(0, .12, 0))] + [box((.050, .32, .008), (-.085, 0, -.11 + i * .036), arm, .002) for i in range(7)] + [limb((.105, -.165 + i * .055, -.14), (.105, -.165 + i * .055, .14), .003, st, 8) for i in range(7)] + [limb((.105, -.175, z), (.105, .175, z), .003, st, 8) for z in (-.09, 0, .09)] + [box((.03, .008, .22), (0, s * .182, -.09), st, .003) for s in (-1, 1)] + [bolt((0, s * .188, 0), .011, axis='Y', flip=s < 0) for s in (-1, 1)]
        bpy.context.view_layer.update()
        for o in flat(L): o.matrix_world = M @ o.matrix_world
        P += flat(L) + [limb((.02, y, 2.33), (.04, y, 2.42), .02, st)]
    ALL['flood'] = finish('Wall_Floodlight', P)

if want('pa'):
    P = [limb((0, 0, 0), (0, 0, 3.0), .036, frm, 24), box((.22, .22, .014), (0, 0, .007), frm, .004), lathe([(0, 0), (.04, 0), (.03, .02), (0, .03)], frm, 24, 'Z', (0, 0, 3.0))] + [bolt((sx * .08, sy * .08, .014), .011) for sx in (-1, 1) for sy in (-1, 1)]
    for a, z, t in ((-.5, 2.78, .12), (.9, 2.74, .10), (2.9, 2.62, .05)):
        M = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(t, 4, 'Y'); prof = [(.036, .14)] + [(.036 + .150 * (i / 14) ** 2.1, .14 + .26 * i / 14) for i in range(15)] + [(.193, .403), (.193, .410), (.184, .408)] + [(.030 + .150 * (i / 14) ** 2.1, .14 + .26 * i / 14) for i in range(14, -1, -1)] + [(0, .14)]
        L = [lathe(prof, arm, 56, 'X'), lathe([(0, .10), (.058, .10), (.064, .112), (.064, .19), (.050, .205), (.036, .206)], frm, 40, 'X'), lathe([(0, .20), (.030, .20), (.046, .235), (.030, .29), (0, .305)], hz, 36, 'X'), box((.030, .06, .10), (.055, 0, 0), st, .004), box((.09, .012, .035), (.085, 0, -.055), st, .003)]
        bpy.context.view_layer.update()
        for o in flat(L): o.matrix_world = M @ o.matrix_world
        P += flat(L) + [tube(.046, .036, .07, (0, 0, z), st, seg=32)]
    P += [box((.13, .20, .28), (-.09, 0, 1.45), arm, .008), box((.006, .15, .10), (-.157, 0, 1.52), hz, .001), stencil('PA\nCOMPLAINTS: NO', .019, (-.1612, 0, 1.52), BACK), cyl(.012, .02, (-.16, -.05, 1.38), st, 'X', 24, .003), cyl(.012, .02, (-.16, .05, 1.38), mat('wl red', '#a11d17', .4, wear_amt=.3, edge=.001, scale=8), 'X', 24, .003), pipe([(-.09, .03, 1.58), (-.10, .05, 2.0), (-.05, .05, 2.4), (-.02, .04, 2.62)], .008, rb, 10), pipe([(-.09, -.03, 1.32), (-.10, -.05, .8), (-.06, -.03, .3), (-.25, -.08, .02), (-.40, -.12, .012)], .008, rb, 10)]
    ALL['pa'] = finish('Wall_PA', P)

final = '--final' in sys.argv; sfx = '_baked' if final else ''; O = list(ALL.values())
if final:
    for o in O: bake(o, 4096 if o.name[:6] == 'Wall_T' else 2048); export(o)
VIEW = dict(t1=(-62, 12), t2=(-62, 12), t3=(-62, 12), walk=(60, 16), walkopen=(120, 24), wire=(-55, 14), flood=(-50, 8), pa=(-60, 6))
for k, o in ALL.items():
    for q in O: q.hide_render = q is not o
    y, p = VIEW[k]; render(o, f'wall_{k}{sfx}.jpg', yaw=y, pitch=p, samples=96, res=(1600, 1000))
    if k[0] == 't' and not final: render(o, f'wall_{k}_close.jpg', yaw=-50, pitch=10, focus=(.1, .2, 1.5), focus_radius=.9, samples=96)
