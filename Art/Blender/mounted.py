"""Mounted weapons for the wall: 7.62 machine gun, 40mm grenade launcher, and the railgun (the demo's piece of future tech).
Original designs. Origin on the ground at the mount's center, guns point along +X. "-- --final" bakes and exports; add mg / gl / rail to do one.
Pivots in meters: *_Mount fixed | *_Gun yaws about Z at (0,0) and pitches about Y at PIV below | belts, drums and barrels are children of *_Gun.
  MG762   PIV (0,0,.62)   MG762_Belt shows 7.62 ONLY; MG762_Strut pivots about Y at its foot (-.312, 0, .226) and follows the receiver
  GL40    PIV (0,0,.70)   GL40_Yoke yaws; GL40_Gun pitches; GL40_Drum spins about X through (0, 0, .68), 40mm ONLY; GL40_Barrel recoils along -X
  Rail    PIV (0,0,1.25)  Rail_Rack holds rail slugs ONLY; Rail_Coils is separate so its glow can pulse
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wckit import *
reset(); random.seed(5); pi = math.pi; u = .001
WANT = [k for k in ('mg', 'gl', 'rail') if k in sys.argv] or ['mg', 'gl', 'rail']
S = dict(patina=.55, scratch=.3)
ol = mat('mt olive', '#4b4e36', .6, wear='#a39d90', wear_amt=.95, dirt_amt=.75, edge=.0034, scale=4.5, streaks=.8, var=.2, rust=.85, **S)
gm = mat('mt black', '#2e3236', .47, .78, wear='#b4b0a8', wear_amt=.84, dirt_amt=.5, edge=.0018, scale=5.5, brushed=.2, rust=.45, **S)
gt = mat('mt thin', '#33373b', .47, .8, wear='#b4b0a8', wear_amt=.7, dirt_amt=.5, edge=.0006, scale=7, **S)
gr = mat('mt grey', '#5a5f61', .55, .1, wear='#a8a59d', wear_amt=.85, dirt_amt=.7, edge=.003, scale=4.5, streaks=.8, rust=.7, **S)
wh = mat('mt ceramic', '#b9b8ae', .42, 0., wear='#5d5c57', wear_metal=.3, wear_rough=.6, wear_amt=.8, dirt_amt=.75, edge=.003, scale=4, streaks=.95, patina=.45, scratch=.3, rust=.55)
hz = mat('mt hazard', '#c9921c', .55, wear='#5a4536', wear_metal=.4, wear_rough=.7, wear_amt=.85, dirt_amt=.7, edge=.0011, scale=5, patina=.4)
ink = mat('stencil', '#15140f', .8, wear_amt=0., dirt_amt=.1, edge=.00008, scale=6, patina=.1, scratch=0.)
wd = mat('mt wood', '#6a3f22', .5, 0., wear='#a87c50', wear_metal=0., wear_rough=.7, wear_amt=.8, dirt_amt=.7, edge=.0014, var=.3, brushed=.5, scale=8, **S)
bag = mat('mt sandbag', '#8c7a58', .95, 0., wear='#a99871', wear_metal=0., wear_rough=.95, wear_amt=.35, dirt='#3c3122', dirt_amt=.9, edge=.004, scale=9, var=.3, bump=1., patina=.6, scratch=0.)
glow = mat('mt glow', '#54c8ff', .3, 0., wear='#d8f4ff', wear_metal=0., wear_amt=.3, dirt_amt=0., edge=.0015, patina=0., scratch=0.)
lk = mat('mt link', '#1a1b1d', .55, .8, wear='#6d6a64', wear_amt=.5, dirt_amt=.5, edge=.0003, scale=12, patina=.6, scratch=.2)
st, br, cu, rb, orng, cub = (lib(k, e, s) for k, e, s in (('steel', .001, 9), ('brass', .0005, 24), ('copper', .0005, 24), ('rubber', .0016, 7), ('orange', .001, 11), ('copper', .002, 6)))


def stencil(text, size, loc, rot, m=None):
    c = bpy.data.curves.new('txt', 'FONT'); c.body = text; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .0003; c.offset = size * .018; c.space_line = .9; c.resolution_u = 3
    o = bpy.data.objects.new('txt', c); bpy.context.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear()
    o = bpy.data.objects.new('txt', me); bpy.context.collection.objects.link(o); me.materials.append(m or ink); o.location = loc; o.rotation_euler = rot; return o


LEFT, RIGHT, REAR = (pi / 2, 0, pi), (pi / 2, 0, 0), (pi / 2, 0, -pi / 2)      # stencil facing +Y, -Y, -X


def cutter(cells):
    """Many cylinders or boxes in one mesh. cells: (kind, matrix) with unit shapes."""
    bm = bmesh.new()
    for kind, M in cells:
        v = (bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=1, radius2=1, depth=1) if kind == 'c' else bmesh.ops.create_cube(bm, size=1))['verts']; bmesh.ops.transform(bm, matrix=M, verts=v)
    me = bpy.data.meshes.new('cutter'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('cutter', me); bpy.context.collection.objects.link(o); return o


def TM(loc, scale, ax=None, a=0):
    M = Matrix.Translation(loc)
    if ax: M = M @ Matrix.Rotation(a, 4, ax)
    return M @ Matrix.Diagonal((*scale, 1))


def seam(points, r=.003):
    """Weld bead."""
    out = []
    for p, q in zip(points, points[1:]):
        p, q = Vector(p), Vector(q); n = max(2, int((q - p).length / (r * 1.6)))
        for i in range(n):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r * random.uniform(.85, 1.15)); me = bpy.data.meshes.new('w'); bm.to_mesh(me); bm.free()
            o = bpy.data.objects.new('w', me); bpy.context.collection.objects.link(o); me.materials.append(st); o.location = p.lerp(q, (i + .5) / n); out.append(o)
    return out


def limb(p, q, r, m, seg=24, r2=None):
    """Straight tube between two points."""
    p, q = Vector(p), Vector(q); o = cyl(r, (q - p).length, (p + q) / 2, m, 'Z', seg, r * .15, r2); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (q - p).to_track_quat('Z', 'Y'); return o


def sandbag(loc, size, yaw, k):
    """A slumped, stitched bag."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=11, use_grid_fill=True); rnd = random.Random(k); ph = [rnd.uniform(0, 6) for _ in range(6)]
    for v in bm.verts:
        x, y, z = v.co; e = 4.6; n = (abs(x) ** e + abs(y) ** e + abs(z) ** e) ** (1 / e); x, y, z = x / n, y / n, z / n
        pinch = 1 - .42 * abs(x) ** 6; y *= 1 + .05 * math.sin(x * 4 + ph[0]); z *= pinch * (1 + .10 * math.sin(x * 3 + ph[1]) + .06 * math.sin(y * 4 + ph[2])); z = max(z, -.86)
        w = .012 * (math.sin(x * 23 + y * 5 + ph[3]) + math.sin(y * 19 - x * 7 + ph[4])) * (1 - abs(z) * .3); v.co = (x * size[0] / 2 * (1 + w), y * size[1] / 2 * (1 + w), z * size[2] / 2 * (1 + 2 * w))
    me = bpy.data.meshes.new('bag'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('bag', me); bpy.context.collection.objects.link(o); me.materials.append(bag); o.location = loc; o.rotation_euler = (0, 0, yaw)
    c, s = math.cos(yaw), math.sin(yaw); st_ = []
    for sx in (-1, 1): x = sx * size[0] * .492; st_ += [box((.034, size[1] * .74, .007), (loc[0] + x * c, loc[1] + x * s, loc[2] + size[2] * .02), bag, .003, 2, rot=(rnd.uniform(-.08, .08), sx * .35, yaw))] + [box((.003, .009, .009), (loc[0] + x * c - y * s, loc[1] + x * s + y * c, loc[2] + size[2] * .02), wd, .001, 1, rot=(0, 0, yaw)) for y in [(k - 5) * size[1] * .065 for k in range(11)]]
    return [o] + st_


sets = {}
# ============================================================ 7.62 machine gun nest ============================================================
if 'mg' in WANT:
    Z = .62; BZ = .665; P = []
    # tripod with spade feet, traverse bar and T&E screw
    hub = (0, 0, .50); P += [cyl(.045, .10, (0, 0, .515), gm, seg=40), cyl(.030, .06, (0, 0, .575), st, seg=36), tube(.060, .040, .018, (0, 0, .49), gm, seg=48)]
    for f, y in (((.52, 0, .044), 0), ((-.52, .36, .044), 1), ((-.52, -.36, .044), -1)):
        d = Vector(f) - Vector(hub); a = Vector(hub) + d * .06; m = Vector(hub) + d * .55; P += [limb(a, m, .021, ol), limb(m - d * .04, f, .0155, gm), limb(m - d * .035, m + d * .005, .0255, gm), limb(Vector(hub) + d * .02, Vector(hub) + d * .10, .027, gm)]
        yaw = math.atan2(d.y, d.x); P += [poly([(-.07, -.035), (.05, -.05), (.085, 0), (.05, .05), (-.07, .035)], .008, gm, 'XY', (f[0], f[1], .028), .002, rot=(0, .0, yaw)), limb(f, (f[0], f[1], .021), .012, st), bolt((m.x, m.y, m.z + .024), .008)]
    p1, p2 = [Vector(hub) + (Vector(f) - Vector(hub)) * .60 for f in ((-.52, .36, .044), (-.52, -.36, .044))]; P += [limb(p1, p2, .0125, st), tube(.018, .012, .05, (p1.x, 0, p1.z), gm, 'Y', 28)]
    strut_at = (p1.x, p1.z)
    P += [box((.0025, .006, .010), (p1.x - .0125, y * .02, p1.z), hz, .0004, 1) for y in range(-9, 10)]
    mount = finish('MG762_Mount', P); X_, Z_ = strut_at
    strut = finish('MG762_Strut', [limb((X_, 0, Z_), (-.245, 0, .592), .009, st), tube(.024, .0125, .024, (X_, 0, Z_), gm, 'Y', 32, .002), cyl(.024, .012, (X_ + .012, 0, Z_ + .05), gm, seg=20, rot=(0, .22, 0)), box((.030, .036, .022), (-.243, 0, .594), gm, .004), cyl(.007, .052, (-.243, 0, .594), st, 'Y', 20)])

    P = []; w = .072
    P += [poly([(-.045, .565), (.09, .565), (.10, .59), (.075, .635), (-.035, .635), (-.052, .59)], .012, gm, 'XZ', (0, s * .047, 0), .002) for s in (-1, 1)] + [box((.13, .094, .012), (.022, 0, .571), gm, .003), cyl(.010, .125, (0, 0, Z), st, 'Y', 24), bolt((0, .062, Z), .010, axis='Y'), bolt((0, -.062, Z), .010, axis='Y', flip=True)]
    rc = poly([(-.27, .615), (-.26, .605), (.18, .605), (.20, .622), (.20, .700), (-.27, .700)], w, gm, 'XZ', bevel=.003); cut(rc, box((.075, .03, .026), (.065, -w / 2, .660), None, 0)); P.append(rc)
    P += [box((.075, .005, .025), (.065, -w / 2 + .011, .660), st, .001), poly([(-.215, 0), (.170, 0), (.170, .014), (.135, .025), (-.08, .025), (-.19, .016)], w * .95, ol, 'XZ', (0, 0, .699), .0025)] + [box((.20, .007, .004), (.02, y, .7245), ol, .0014) for y in (-.022, 0, .022)]
    P += [cyl(.0065, .020, (.180, y, .706), st, 'Y', 20, .0008) for y in (-.024, 0, .024)] + [box((.020, .034, .010), (-.222, 0, .706), st, .002)]
    for s in (-1, 1): P += [box((.23, .004, .034), (-.12, s * (w / 2 + .0015), .640), gm, .0012)] + [cyl(.0038, .005, (x, s * (w / 2 + .004), z), st, 'Y', 14, .001) for x in (-.225, -.17, -.115, -.06, -.02) for z in (.630, .650)] + [cyl(.0044, .005, (x, s * (w / 2), .690), st, 'Y', 14, .001) for x in (-.25, -.17, -.09, -.01)]
    # charging handle, pistol grip, stock
    P += [box((.024, .010, .014), (-.02, -w / 2 - .004, .672), st, .002), cyl(.0052, .045, (-.02, -w / 2 - .026, .672), st, 'Y', 20), lathe([(0, 0), (.009, 0), (.011, .010), (.009, .024), (0, .027)], gm, 28, 'Y', (-.02, -w / 2 - .070, .672))]
    P += [poly([(-.150, .608), (-.105, .608), (-.112, .575), (-.122, .530), (-.128, .500), (-.170, .505), (-.158, .555)], .032, wd, 'XZ', bevel=.008, seg=4), pipe([(-.104, 0, .606), (-.098, 0, .580), (-.075, 0, .572), (-.052, 0, .580), (-.046, 0, .606)], .003, gm, 10), poly([(-.092, .606), (-.083, .606), (-.082, .590), (-.086, .580), (-.090, .590)], .007, st, 'XZ', bevel=.001)]
    P += [poly([(-.262, .690), (-.262, .625), (-.31, .612), (-.46, .575), (-.475, .580), (-.475, .690), (-.462, .697)], .044, wd, 'XZ', bevel=.010, seg=5), poly([(-.473, .575), (-.473, .694), (-.487, .690), (-.487, .580)], .046, rb, 'XZ', bevel=.003), box((.016, .050, .052), (-.268, 0, .656), st, .003), box((.09, .046, .010), (-.40, 0, .694), rb, .004)]
    # barrel with quick-change handle, gas tube, folded bipod, slotted flash hider
    P += [lathe([(0, .18), (.020, .18), (.020, .235), (.0165, .245), (.0150, .50), (.0138, .505), (.0130, .70), (.0052, .70), (.0052, .68), (0, .68)], gm, 44, 'X', (0, 0, BZ)), cyl(.0105, .30, (.345, 0, .628), gm, 'X', 32), tube(.0150, .008, .03, (.205, 0, .628), st, 'X', 6, .001), box((.030, .030, .060), (.485, 0, .646), gm, .004), cyl(.0125, .02, (.505, 0, .628), st, 'X', 24)]
    P += [tube(.0205, .012, .012, (x, 0, BZ), gt, 'X', 40, .001) for x in [.262 + i * .0165 for i in range(13)]]
    fh = lathe([(.0060, .690), (.0165, .690), (.0165, .712), (.0145, .716), (.0185, .775), (.0150, .775), (.0110, .715), (.0060, .715), (.0060, .690)], gm, 40, 'X', (0, 0, BZ)); we = fh.modifiers.new('weld', 'WELD'); we.merge_threshold = 1e-6; cut(fh, cutter([('b', TM((.748, -math.sin(a) * .016, BZ + math.cos(a) * .016), (.036, .0045, .014), 'X', a)) for a in (i * pi / 3 for i in range(6))])); P.append(fh)
    P += [pipe([(.235, 0, BZ + .018), (.240, .004, BZ + .055), (.270, .006, BZ + .066), (.340, .006, BZ + .066), (.352, .006, BZ + .060)], .0042, st, 12), lathe([(0, .272), (.0095, .272), (.0115, .285), (.0115, .335), (.0095, .347), (0, .347)], wd, 32, 'X', (0, .006, BZ + .066))]
    P += [poly([(-.012, 0), (.012, 0), (.004, .046), (-.004, .046)], .007, gm, 'XZ', (.655, 0, BZ + .010), .001), tube(.0105, .0082, .006, (.655, 0, BZ + .064), gm, 'X', 28, .0008), cyl(.0012, .014, (.655, 0, BZ + .062), st, 'Z', 10, 0), box((.030, .030, .007), (-.150, 0, .727), gm, .0015), box((.004, .026, .034), (-.140, 0, .744), gt, .0012), box((.007, .034, .004), (-.140, 0, .752), st, .0008)]
    for s in (-1, 1): P += [limb((.52, s * .012, .628), (.30, s * .030, .600), .0062, gm, 16), limb((.31, s * .029, .601), (.245, s * .034, .594), .0045, st, 14), box((.030, .010, .014), (.238, s * .0345, .593), gm, .002)]
    P += [tube(.018, .0125, .022, (.520, 0, .640), gm, 'X', 32, .001)]
    # feed tray and ammunition box hung on the left
    P += [box((.115, .045, .007), (.065, w / 2 + .020, .652), gm, .0015), box((.008, .050, .036), (.121, w / 2 + .022, .666), gm, .0015), box((.008, .050, .036), (.009, w / 2 + .022, .666), gm, .0015), box((.115, .012, .014), (.065, w / 2 + .003, .694), gm, .002)]
    cy, cz = .175, .535; cn = box((.150, .095, .150), (.065, cy, cz), ol, .005); cut(cn, box((.132, .078, .14), (.065, cy, cz + .02), None, 0)); lid = box((.156, .101, .016), (.065, cy, cz + .072), ol, .003); cut(lid, box((.130, .076, .05), (.065, cy, cz + .072), None, 0))
    P += [cn, lid, box((.156, .101, .008), (.065, cy, cz - .073), ol, .003), box((.110, .0024, .056), (.065, cy + .0485, cz + .004), hz, .0008), stencil('7.62\nNOT 7.63', .0200, (.065, cy + .0498, cz + .004), LEFT), pipe([(.02, cy + .049, cz + .048), (.024, cy + .064, cz + .055), (.065, cy + .067, cz + .056), (.106, cy + .064, cz + .055), (.110, cy + .049, cz + .048)], .0032, st, 10)]
    P += [box((.016, .120, .006), (x, .095, cz + .048), st, .0015) for x in (.02, .11)] + [box((.016, .006, .060), (x, w / 2 + .006, cz + .075), st, .0015) for x in (.02, .11)] + [bolt((x, .088, cz + .0515), .005) for x in (.02, .11)]
    gun = finish('MG762_Gun', P)

    def r762(loc):
        q = lambda k: [(r * u, z * u) for r, z in k]
        return [lathe(q([(0, 0), (5.7, 0), (6, .4), (6, 1.2), (5.1, 1.7), (5.1, 2.5), (6, 3.6), (5.76, 39.6), (4.35, 43.5), (4.35, 51.2), (3.9, 51.2)]), br, 24, 'X', loc), lathe(q([(3.9, 50), (3.9, 56), (3.6, 61), (2.7, 66), (1.4, 70), (0, 71)]), cu, 24, 'X', loc)]
    path = [(w / 2 - .008 + i * .0142, .6655) for i in range(6)]; y, z = path[-1]
    for a in (10, 26, 44, 62, 78, 88, 90, 90, 90): y += .0142 * math.cos(math.radians(a)); z -= .0142 * math.sin(math.radians(a)); path.append((y, z))
    P = []
    for i, (y, z) in enumerate(path):
        x = .030 + random.uniform(-.0008, .0008); P += r762((x, y, z)) + [tube(.0067, .0058, .0085, (x + d, y, z), lk, 'X', 20, .0003) for d in (.014, .030)]
        if i: py, pz = path[i - 1]; P += [box((.0165, .0100, .0024), (x + .022, (y + py) / 2, (z + pz) / 2 - .001), lk, .0004, 1, rot=(math.atan2(z - pz, y - py), 0, 0))]
    belt = finish('MG762_Belt', P)

    P = []; k = 0
    for row in range(3):
        n = 7; R_ = .86 - row * .012
        for i in range(n):
            a = (i - (n - 1) / 2 + (.5 if row % 2 else 0)) * .50; k += 1
            if row == 2 and i in (3,) or abs(a) > 1.8: continue
            P += sandbag((R_ * math.cos(a) - .05, R_ * math.sin(a), .072 + row * .125), (.46, .25, .15), a + pi / 2 + random.uniform(-.07, .07), k)
    P += [box((1.1, .05, .02), (-.02, y * .062, -.012 + .022), wd, .002, rot=(0, 0, random.uniform(-.006, .006))) for y in range(-7, 8)]
    nest = finish('MG762_Nest', P, 60)
    C = (.065, .185, .365); b = box((.22, .13, .17), C, ol, .006); cut(b, box((.14, .05, .085), (C[0], C[1] + .065, C[2] - .008), None, .004, 2)); P = [b, box((.228, .138, .016), (C[0], C[1], C[2] + .088), ol, .004), box((.228, .138, .010), (C[0], C[1], C[2] - .087), ol, .003), stencil('SECOND HELPING', .0145, (C[0], C[1] + .0665, C[2] + .058), LEFT, br)]
    for j in range(5): P += r762((C[0] - .036, C[1] + .047, C[2] - .042 + j * .0155)) + [tube(.0067, .0058, .0085, (C[0] - .036 + d, C[1] + .047, C[2] - .042 + j * .0155), lk, 'X', 20, .0003) for d in (.014, .030)]
    P += [box((.018, .005, .15), (C[0] + sx * .055, .2275, .47), st, .0015) for sx in (-1, 1)]
    P += [box((.09, .036, .014), (.04, 0, .733), gm, .003), lathe([(.016, -.055), (.020, -.055), (.020, .02), (.027, .045), (.027, .10), (.023, .10), (.023, .05), (.016, .02), (.016, -.055)], gm, 48, 'X', (.03, 0, .768)), cyl(.0225, .002, (.115, 0, .768), glow if False else mat('mt lens', '#2a1712', .06, .9, wear_amt=0., dirt_amt=.2, edge=.0004, patina=.1, scratch=.2, scale=15), 'X', 40, 0), cyl(.0155, .002, (-.02, 0, .768), gm, 'X', 40, 0), cyl(.010, .012, (.02, 0, .793), gm, 'Z', 28, .0015), cyl(.010, .012, (.02, -.025, .768), gm, 'Y', 28, .0015), box((.030, .030, .012), (.04, 0, .746), gm, .002)]
    k2 = finish('MG762_Kit2', P)
    sh = poly([(-.29, .52), (.29, .50), (.30, .72), (.22, .80), (.07, .775), (.050, .61), (-.050, .61), (-.07, .775), (-.17, .76), (-.29, .70)], .010, ol, 'YZ', (.262, 0, 0), .003); P = [sh, poly([(.10, .54), (.26, .53), (.27, .70), (.20, .765), (.10, .75)], .008, gr, 'YZ', (.272, 0, 0), .002)] + [bolt((.255, y, z), .008, axis='X', flip=True) for y, z in ((-.26, .55), (-.26, .67), (-.10, .55), (-.10, .73), (.11, .55), (.11, .74), (.25, .55), (.25, .69))] + [bolt((.277, y, z), .007, axis='X') for y, z in ((.12, .56), (.12, .735), (.25, .55), (.25, .69))]
    P += [box((.12, .014, .022), (.205, sy * .052, .618), gm, .003) for sy in (-1, 1)] + [box((.012, .13, .022), (.254, 0, .600), gm, .003)]
    hs = tube(.034, .031, .19, (.375, 0, BZ), gt, 'X', 56, .001); cut(hs, cutter([('b', TM((.375, 0, BZ - .040), (.3, .1, .06)))] + [('c', TM((.30 + i * .028, -math.sin(a) * .032, BZ + math.cos(a) * .032), (.0062, .0062, .03), 'X', a)) for i in range(6) for a in (-.9, 0, .9)])); P.append(hs); P += [box((.012, .058, .010), (x, 0, BZ - .006), gm, .002) for x in (.29, .46)]
    k3 = finish('MG762_Kit3', P)
    sets['mg'] = ([mount, strut, gun, belt, nest], (.03, .04, .63), .27, [k2, k3])

# ============================================================ 40mm grenade launcher ============================================================
if 'gl' in WANT:
    Z = .70; P = [cyl(.27, .02, (0, 0, .01), gr, seg=8, bevel=.004)] + [bolt((.225 * math.cos(a), .225 * math.sin(a), .02), .014) for a in (i * pi / 4 + pi / 8 for i in range(8))]
    P += [lathe([(0, .02), (.12, .02), (.115, .05), (.075, .12), (.068, .40), (.085, .43), (.085, .46), (0, .46)], ol, 48, bevel=.003)]
    for i in range(4): a = i * pi / 2 + pi / 4; g = poly([(.06, .02), (.20, .02), (.20, .04), (.10, .20), (.068, .30), (.06, .30)], .012, ol, 'XZ', bevel=.002); g.rotation_euler = (0, 0, a); P.append(g)
    P += [tube(.105, .07, .026, (0, 0, .452), gm, seg=64)] + [box((.011, .010, .018), (.109 * math.cos(a), .109 * math.sin(a), .452), gm, .001, 1, rot=(0, 0, a)) for a in (2 * pi * i / 44 for i in range(44))]
    P += [box((.10, .07, .13), (-.095, 0, .30), gr, .005), box((.004, .050, .080), (-.147, 0, .30), hz, .001), stencil('LOUD', .020, (-.1494, 0, .30), REAR), pipe([(-.10, .02, .235), (-.16, .06, .14), (-.24, .13, .03), (-.36, .18, .018)], .009, rb, 12)]
    mount = finish('GL40_Mount', P)
    P = [cyl(.095, .026, (0, 0, .478), ol, seg=56)]
    for s in (-1, 1):
        c = poly([(-.09, .485), (.09, .485), (.085, .56), (.045, .68), (.03, .725), (-.03, .725), (-.045, .68), (-.085, .56)], .014, ol, 'XZ', (0, s * .155, 0), .0025); cut(c, cyl(.022, .05, (0, s * .155, .585), None, 'Y', bevel=0)); P += [c, box((.17, .07, .014), (0, s * .125, .490), ol, .002), tube(.036, .016, .012, (0, s * .168, Z), gm, 'Y', 40), cyl(.016, .05, (0, s * .165, Z), st, 'Y', 32), bolt((0, s * .19, Z), .010, axis='Y', flip=s < 0)] + seam([(-.085, s * .164, .497), (.085, s * .164, .497)])
    yoke = finish('GL40_Yoke', P); P = []
    # frame around the drum: two end plates joined by rails
    DZ = Z - .02; RD = .118
    for x, t in ((-.115, .022), (.125, .022)):
        pl = poly([(RD * 1.13 * math.cos(a), DZ + RD * 1.13 * math.sin(a)) for a in (pi / 8 + i * pi / 4 for i in range(8))], t, gm, 'YZ', (x, 0, 0), .003); P.append(pl); P += [bolt((x + (.011 if x > 0 else -.011), .105 * math.cos(a), DZ + .105 * math.sin(a)), .0065, axis='X', flip=x < 0) for a in (i * pi / 4 for i in range(8))]
    P += [box((.262, .040, .016), (.005, 0, DZ + RD * 1.10), ol, .003), box((.24, .018, .030), (.005, .139, DZ), gm, .003), box((.24, .018, .030), (.005, -.139, DZ), gm, .003), box((.20, .03, .02), (.005, 0, DZ - RD * 1.08), gm, .003)]
    P += [poly([(-.126, DZ + .10), (-.126, DZ - .09), (-.23, DZ - .06), (-.27, DZ - .01), (-.27, DZ + .07), (-.22, DZ + .10)], .11, ol, 'XZ', bevel=.006), box((.004, .070, .040), (-.2715, 0, DZ + .030), hz, .001), stencil('40 MM\nNO RETURNS', .0086, (-.2738, 0, DZ + .030), REAR)] + [bolt((-.20, s * .055, DZ + z), .006, axis='Y', flip=s < 0) for s in (-1, 1) for z in (-.04, .07)]
    P += [pipe([(-.255, s * .040, DZ - .02), (-.32, s * .058, DZ - .025), (-.345, s * .080, DZ + .0)], .008, st, 12) for s in (-1, 1)] + [lathe([(0, -.045), (.014, -.045), (.017, -.03), (.0165, .0), (.0175, .03), (.014, .045), (0, .045)], rb, 32, 'Z', (-.348, s * .083, DZ + .035)) for s in (-1, 1)]
    a0, a1 = 1.18 * pi, 1.82 * pi; arc = [(.128 * math.cos(a0 + (a1 - a0) * i / 24), DZ + .128 * math.sin(a0 + (a1 - a0) * i / 24)) for i in range(25)]; arc += [(y * .965, DZ + (z - DZ) * .965) for y, z in arc[::-1]]; P += [poly(arc, .215, ol, 'YZ', (.005, 0, 0), .0012)]
    # ladder sight, for a weapon that barely needs aiming
    P += [box((.05, .034, .010), (-.06, 0, DZ + RD * 1.10 + .012), gm, .002)] + [box((.004, .005, .085), (-.06, s * .017, DZ + RD * 1.10 + .058), gt, .001) for s in (-1, 1)] + [box((.004, .034, .0035), (-.06, 0, DZ + RD * 1.10 + .03 + i * .017), gt, .0008) for i in range(5)] + [poly([(-.012, 0), (.012, 0), (.003, .045), (-.003, .045)], .007, gm, 'XZ', (.12, 0, DZ + RD * 1.10 + .006), .001)]
    gun = finish('GL40_Gun', P)
    # open drum: six chambers with the shells plainly visible between the discs
    ax = DZ; P = [cyl(.022, .215, (.005, 0, ax), st, 'X', 36)]
    for x in (-.088, .034, .100):
        d = cyl(RD * .97, .012, (x, 0, ax), gm, 'X', 72, .002); cut(d, cutter([('c', TM((x, .074 * math.cos(a), ax + .074 * math.sin(a)), (.0215 if x > -.08 else .012, .0215 if x > -.08 else .012, .05), 'Y', pi / 2)) for a in (pi / 2 + i * pi / 3 for i in range(6))] + [('c', TM((x, .104 * math.cos(a), ax + .104 * math.sin(a)), (.010, .010, .05), 'Y', pi / 2)) for a in (pi / 2 + (i + .5) * pi / 3 for i in range(6))])); P.append(d)
    P += [tube(.0235, .0207, .060, (.067, .074 * math.cos(a), ax + .074 * math.sin(a)), gm, 'X', 40, .001) for a in (pi / 2 + i * pi / 3 for i in range(6))]
    P += [limb((-.088, .078 * math.cos(a), ax + .078 * math.sin(a)), (.100, .078 * math.cos(a), ax + .078 * math.sin(a)), .0055, st, 16) for a in (pi / 2 + (i + .5) * pi / 3 for i in range(6))]
    for i in range(6):
        a = pi / 2 + i * pi / 3; L = (-.080, .074 * math.cos(a), ax + .074 * math.sin(a)); q = lambda k: [(r * u, z * u) for r, z in k]
        P += [lathe(q([(0, .8), (8, .8), (8.4, 0), (21.2, 0), (21.2, 2.2), (19.6, 3.2), (19.6, 4.8), (20.4, 5.6), (20.4, 45), (19.4, 46)]), st, 44, 'X', L), lathe(q([(19.4, 45), (19.4, 50), (20.2, 50.6), (20.2, 54), (19.4, 55), (19.4, 60)]), cu, 44, 'X', L), lathe(q([(19.4, 60)] + [(11.5 + 7.9 * (1 - (j / 10) ** 2.1), 60 + 24 * j / 10) for j in range(1, 11)]), orng, 44, 'X', L), lathe(q([(12, 83.5), (12, 88), (9.5, 91), (6, 93), (0, 93.6)]), st, 24, 'X', L)]
    drum = finish('GL40_Drum', P)
    BZ = ax + .074; P = [tube(.0320, .0205, .30, (.285, 0, BZ), gm, 'X', 56, .002), tube(.040, .021, .035, (.152, 0, BZ), gm, 'X', 56, .003), tube(.0375, .0205, .030, (.425, 0, BZ), st, 'X', 56, .003)] + [tube(.0350, .031, .007, (.20 + i * .017, 0, BZ), gt, 'X', 48, .0012) for i in range(11)] + [box((.012, .008, .020), (.425, 0, BZ + .044), gm, .002)]
    P += [cyl(.0085, .23, (.255, s * .046, BZ - .032), st, 'X', 24) for s in (-1, 1)] + [box((.020, .115, .020), (.365, 0, BZ - .034), gm, .003)]
    barrel = finish('GL40_Barrel', P)
    T = DZ + RD * 1.10; P = [box((.13, .062, .11), (.01, -.085, T + .070), ol, .008), box((.05, .10, .012), (.01, -.045, T + .012), gm, .003), tube(.026, .021, .030, (.085, -.085, T + .078), gm, 'X', 44, .002), cyl(.0212, .002, (.092, -.085, T + .078), mat('mt lens', '#2a1712', .06, .9, wear_amt=0., dirt_amt=.2, edge=.0004, patina=.1, scratch=.2, scale=15), 'X', 40, 0), box((.012, .044, .034), (-.060, -.085, T + .080), rb, .005), box((.05, .066, .008), (.095, -.085, T + .122), ol, .002)] + [cyl(.009, .012, (-.02 + i * .03, -.121, T + .06), st, 'Y', 24, .002) for i in range(2)] + [box((.075, .002, .024), (.01, -.1168, T + .098), hz, .0006), stencil('ISH', .016, (.01, -.1182, T + .098), RIGHT)]
    P += [pipe([(.10, .050, T - .002), (.10, .055, T + .06), (.07, .055, T + .085), (-.02, .055, T + .085), (-.05, .055, T + .06), (-.05, .050, T - .002)], .008, st, 14), cyl(.013, .075, (.025, .055, T + .085), rb, 'X', 28, .003), box((.18, .05, .008), (.025, .042, T + .004), gm, .002)]
    k2 = finish('GL40_Kit2', P); P = []
    for s_ in (0, 1):
        a0, a1 = (.17 * pi, .43 * pi) if s_ == 0 else (.57 * pi, .83 * pi); arc = [(.150 * math.cos(a0 + (a1 - a0) * i / 18), DZ + .150 * math.sin(a0 + (a1 - a0) * i / 18)) for i in range(19)]; arc += [(y * .95, DZ + (z - DZ) * .95) for y, z in arc[::-1]]; am = (a0 + a1) / 2; e = poly(arc, .27, [ol, gr][s_], 'YZ', (.005, 0, 0), .0015); w = box((.11, .075, .10), (0, 0, 0), None, .018, 4); w.matrix_world = Matrix.Translation((-.045, .147 * math.cos(am), DZ + .147 * math.sin(am))) @ Matrix.Rotation(am - pi / 2, 4, 'X'); cut(e, w); P += [e] + [bolt((x, .150 * math.cos(a), DZ + .150 * math.sin(a)), .0065, axis='Y' if False else 'Z') for x in (-.115, .125) for a in (a0 + .10, a1 - .10) if math.sin(a) > .85]
    P += [box((.26, .030, .014), (.005, sy * .134, DZ + .062), gm, .003) for sy in (-1, 1)]
    P += [box((.13, .18, .075), (-.205, 0, DZ + .138), gr, .007), box((.10, .15, .006), (-.205, 0, DZ + .178), ol, .002)] + [box((.004, .13, .006), (-.2715, 0, DZ + .115 + i * .012), gm, .001) for i in range(5)] + [bolt((-.205 + sx * .042, sy * .066, DZ + .181), .006) for sx in (-1, 1) for sy in (-1, 1)]
    P += [pipe([(-.30, sy * .055, DZ - .012), (-.335, sy * .120, DZ - .03), (-.400, sy * .125, DZ - .01), (-.408, sy * .122, DZ + .07), (-.36, sy * .112, DZ + .105), (-.262, sy * .080, DZ + .120)], .0062, st, 12) for sy in (-1, 1)]
    k3 = finish('GL40_Kit3', P)
    sets['gl'] = ([mount, yoke, gun, drum, barrel], (.02, 0, .70), .25, [k2, k3])

# ============================================================ railgun ============================================================
if 'rail' in WANT:
    Z = 1.25; P = [cyl(.52, .05, (0, 0, .025), gr, seg=12, bevel=.008)] + [bolt((.46 * math.cos(a), .46 * math.sin(a), .05), .022) for a in (i * pi / 6 for i in range(12))]
    P += [lathe([(0, .05), (.33, .05), (.32, .10), (.24, .20), (.22, .62), (.26, .68), (.26, .74), (0, .74)], wh, 64, bevel=.004), tube(.265, .225, .02, (0, 0, .40), gm, seg=64, bevel=.003), tube(.30, .20, .05, (0, 0, .755), gm, seg=72, bevel=.004)]
    for i in range(6): a = i * pi / 3 + pi / 6; g = poly([(.20, .05), (.44, .05), (.44, .09), (.30, .30), (.235, .52), (.20, .52)], .026, gm, 'XZ', bevel=.004); g.rotation_euler = (0, 0, a); P.append(g)
    P += [box((.02, .012, .30), (.232 * math.cos(a), .232 * math.sin(a), .34), glow, .003, rot=(0, 0, a)) for a in (i * pi / 3 for i in range(6))]
    # power cables thick enough to worry about
    for k, y in enumerate((-.12, 0, .12)): P += [pipe([(-.20, y * .8, .60), (-.36, y * 1.1, .56), (-.50, y * 1.3, .30), (-.58, y * 1.5, .07), (-.85, y * 1.9, .035)], .026, rb, 16), tube(.036, .022, .05, (-.225, y * .82, .60), cub, 'X', 28, .003)] + [tube(.0295, .022, .012, (-.60 - j * .07, y * (1.53 + j * .11), .055 - j * .006), hz, 'X', 24, .001, rot=(0, 0, 0)) for j in range(2)]
    mount = finish('Rail_Mount', P)

    P = [cyl(.27, .04, (0, 0, .80), wh, seg=64, bevel=.005)]
    for s in (-1, 1):
        c = poly([(-.20, .80), (.20, .80), (.19, .92), (.11, 1.18), (.09, 1.30), (.05, 1.34), (-.05, 1.34), (-.09, 1.30), (-.13, 1.18), (-.20, .92)], .04, wh, 'XZ', (0, s * .235, 0), .006); cut(c, poly([(-.10, .90), (.10, .90), (.05, 1.10), (-.05, 1.10)], .12, None, 'XZ', (0, s * .235, 0), 0)); P += [c, tube(.075, .04, .026, (0, s * .262, Z), gm, 'Y', 56), cyl(.04, .09, (0, s * .262, Z), st, 'Y', 48), box((.36, .09, .022), (0, s * .185, .825), gm, .004)] + [bolt((.057 * math.cos(a), s * .275, Z + .057 * math.sin(a)), .008, axis='Y', flip=s < 0) for a in (i * pi / 3 for i in range(6))]
        P += [limb((-.13, s * .205, .93), (-.30, s * .165, 1.12), .022, gm), limb((-.23, s * .195, 1.045), (-.36, s * .15, 1.17), .013, st)]
    yoke = finish('Rail_Yoke', P)

    P = []
    # breech house: ceramic armor over a dark frame, panel gaps, vents
    P += [poly([(-.62, 1.12), (.20, 1.12), (.26, 1.16), (.26, 1.35), (.20, 1.39), (-.55, 1.39), (-.62, 1.34)], .27, gm, 'XZ', bevel=.006)]
    for s in (-1, 1):
        for x0, x1 in ((-.585, -.345), (-.325, -.115), (.115, .235)): P += [poly([(x0, 1.15), (x1, 1.15), (x1, 1.345), (x1 - .02, 1.365), (x0 + .02, 1.365), (x0, 1.345)], .022, wh, 'XZ', (0, s * .142, 0), .004)] + [bolt((x, s * .153, z), .0065, axis='Y', flip=s < 0) for x in (x0 + .022, x1 - .022) for z in (1.170, 1.335)]
        P += [box((.13, .010, .007), (-.465, s * .1545, 1.205 + i * .017), gm, .0015, rot=(s * .4, 0, 0)) for i in range(6)]
        P += [box((.135, .0025, .055), (-.220, s * .1540, 1.285), hz, .0008), stencil('DO NOT\nSTAND HERE', .0205, (-.220, s * .1555, 1.285), LEFT if s > 0 else RIGHT), box((.10, .004, .012), (-.22, s * .1535, 1.205), glow, .001)]
    for s in (-1, 1): P += [lathe([(0, -.045), (.085, -.045), (.085, -.022), (.066, -.012), (.066, .036), (0, .036)], gm, 52, 'Y', (0, s * .178, Z), rot=(0, 0, 0 if s > 0 else pi)), tube(.070, .055, .008, (0, s * .2105, Z), rb, 'Y', 48, .002)] + [bolt((.076 * math.cos(a), s * .156, Z + .076 * math.sin(a)), .005, axis='Y', flip=s < 0) for a in (i * pi / 4 for i in range(8))]
    P += [poly([(-.54, 0), (.10, 0), (.06, .035), (-.50, .035)], .20, wh, 'XZ', (0, 0, 1.388), .005)] + [box((.030, .15, .008), (-.44 + i * .055, 0, 1.424), gm, .002) for i in range(8)]
    P += [box((.018, .21, .19), (-.627, 0, 1.235), wh, .005), cyl(.060, .05, (-.655, 0, 1.25), gm, 'X', 48, .005), cyl(.040, .014, (-.684, 0, 1.25), glow, 'X', 40, .002), tube(.062, .040, .016, (-.682, 0, 1.25), st, 'X', 48, .002)] + [bolt((-.636, sy * .085, 1.235 + sz * .075), .009, axis='X', flip=True) for sy in (-1, 1) for sz in (-1, 1)]
    # capacitor bank slung underneath
    for i in range(5): P += [cyl(.040, .19, (-.52 + i * .092, 0, 1.075), cub if i % 2 == 0 else gr, 'Y', 40, .005), tube(.043, .030, .012, (-.52 + i * .092, .092, 1.075), gm, 'Y', 40, .002), tube(.043, .030, .012, (-.52 + i * .092, -.092, 1.075), gm, 'Y', 40, .002)]
    P += [box((.50, .030, .020), (-.335, s * .06, 1.028), gm, .003) for s in (-1, 1)]
    # two rails with a real gap, held by ribs; the slug rides the gap
    X0, X1 = .22, 2.25
    for s in (-1, 1):
        P += [poly([(X0, -.030), (X1 - .10, -.030), (X1, -.018), (X1, .018), (X1 - .10, .030), (X0, .030)], .030, cub, 'XZ', (0, s * .033, Z), .003), poly([(X0, -.050), (X1 - .22, -.044), (X1 - .06, -.030), (X1 - .06, .030), (X1 - .22, .044), (X0, .050)], .034, gm, 'XZ', (0, s * .064, Z), .004)]
        P += [poly([(X0 + .06, -.034), (X1 - .42, -.028), (X1 - .42, .028), (X0 + .06, .034)], .012, wh, 'XZ', (0, s * .086, Z), .003)]
    for i in range(9):
        x = .33 + i * .20; h = .088 - i * .0032; rb_ = box((.034, .225 - i * .006, h * 2), (x, 0, Z), wh if i % 2 == 0 else gm, .006, 4); cut(rb_, box((.08, .036, .064), (x, 0, Z), None, .0)); P += [rb_] + [bolt((x, sy * (.085 - i * .002), Z + h), .0065) for sy in (-1, 1)]
    mz = box((.09, .20, .14), (X1 - .02, 0, Z), gm, .012, 5); cut(mz, box((.2, .034, .062), (X1 - .02, 0, Z), None, 0), box((.03, .4, .05), (X1 - .02, 0, Z), None, .0)); P += [mz, box((.004, .05, .012), (X1 + .0255, .066, Z + .045), hz, .001)]
    for s in (-1, 1): P += [pipe([(.10, s * .11, 1.375), (.30, s * .10, Z + .10), (.9, s * .095, Z + .092), (1.45, s * .085, Z + .078), (1.62, s * .075, Z + .050)], .011, rb, 12)] + [tube(.0145, .010, .016, (x, s * (.0995 - (x - .5) * .008), Z + .097 - (x - .5) * .009), cub, 'X', 24, .001) for x in (.5, .7, .9, 1.1)]
    P += [box((.16, .05, .05), (.05, 0, 1.455), gm, .005), tube(.034, .026, .14, (.10, 0, 1.485), gm, 'X', 40, .003), cyl(.0262, .003, (.166, 0, 1.485), glow, 'X', 40, 0), cyl(.0262, .003, (.034, 0, 1.485), gm, 'X', 40, 0)]
    gun = finish('Rail_Gun', P)
    P = []
    for i in range(8):
        x = .43 + i * .20; r = .052 - i * .0012
        for s in (-1, 1): P += [tube(r, r - .012, .030, (x + d, s * .066, Z), cub, 'X', 40, .002) for d in (-.036, .036)] + [tube(r + .003, r - .010, .012, (x, s * .066, Z), glow, 'X', 40, .002)]
    coils = finish('Rail_Coils', P)
    # open rack on the left: rail slugs, and only rail slugs
    P = [poly([(-.10, 0), (.10, 0), (.10, .012), (-.10, .012)], .17, gm, 'XZ', (-.0, .40, 1.12), .002)]; q = lambda k: [(r * u, z * u) for r, z in k]
    P += [box((.014, .17, .16), (x, .40, 1.20), gm, .004) for x in (-.093, .093)] + [box((.17, .010, .030), (0, .482, 1.145), wh, .003), stencil('SLUGS. EXPENSIVE.', .0145, (0, .4872, 1.145), LEFT)]
    P += [poly([(.250, 1.045), (.264, 1.045), (.34, 1.108), (.34, 1.122), (.250, 1.122)], .012, gm, 'YZ', (x, 0, 0), .002) for x in (-.085, .085)] + [box((.20, .012, .10), (0, .259, 1.09), gm, .003)] + [bolt((x, .265, 1.10), .007, axis='Y') for x in (-.05, .05)]
    P += [box((.018, .150, .018), (x, .401, 1.141), rb, .003) for x in (-.055, .012)] + [box((.186, .008, .010), (0, .482, 1.262), st, .002)]
    for i in range(4):
        for j in range(2):
            L = (-.088, .347 + i * .036, 1.165 + j * .044)
            P += [lathe(q([(0, 0), (6, 0), (6.5, 1), (6.5, 20), (5, 26), (5, 120), (4, 140), (0, 176)]), gm, 28, 'X', L)] + [box((.030, .0012, .015), (L[0] + .016, L[1] + math.cos(a) * .009, L[2] + math.sin(a) * .009), st, .0003, 1, rot=(a + pi / 2, 0, 0)) for a in (pi / 4 + k * pi / 2 for k in range(4))]
            P += [box((.062, .022, .0095), (L[0] + .066, L[1], L[2] + s * .0098), st, .001) for s in (-1, 1)] + [box((.050, .011, .003), (L[0] + .066, L[1], L[2] + s * .0158), cu, .0006) for s in (-1, 1)] + [tube(.0162, .006, .0045, (L[0] + d, L[1], L[2]), hz, 'X', 28, .0005) for d in (.038, .094)]
    rack = finish('Rail_Rack', P)
    P = []
    for s in (-1, 1):
        y = s * .232; P += [box((.33, .12, .18), (-.455, y, 1.225), wh if s > 0 else gr, .010, 4), box((.34, .13, .020), (-.455, y, 1.315), gm, .004), box((.34, .13, .020), (-.455, y, 1.135), gm, .004)] + [box((.012, .008, .13), (-.585 + i * .035, y + s * .062, 1.225), gm, .002) for i in range(5)] + [box((.10, .004, .045), (-.36, y + s * .061, 1.245), hz, .001), stencil('STAY\nGROUNDED', .0145, (-.36, y + s * .0635, 1.245), LEFT if s > 0 else RIGHT)]
        for i in range(3): x = -.56 + i * .10; P += [lathe([(0, 0), (.020, 0), (.020, .010), (.013, .014), (.013, .030), (.018, .034), (.018, .044), (0, .046)], cub, 32, 'Z', (x, y, 1.325)), pipe([(x, y, 1.365), (x + .01, y, 1.41), (x + .02, y * .72, 1.435), (x + .02, y * .48, 1.418)], .010, rb, 12)]
        P += [box((.03, .05, .05), (-.60 + i * .28, s * .160, 1.225), gm, .004) for i in range(2)]
    k2 = finish('Rail_Kit2', P); P = []
    for s in (-1, 1): P += [box((.45, .012, .11), (-.27, s * .118, 1.475), gm, .003)] + [box((.008, .085, .115), (-.48 + i * .0247, s * .080 + s * .0 + s * .010, 1.482), gt if i % 6 else hz, .0015) for i in range(18)] + [pipe([(-.50, s * .06, 1.50), (-.56, s * .06, 1.50), (-.60, s * .06, 1.46), (-.60, s * .06, 1.40)], .014, cub, 14)]
    P += [box((.47, .012, .008), (-.27, s * .055, 1.542), st, .002) for s in (-1, 1)]
    for s in (-1, 1): P += [poly([(-.17, .048), (-.10, .062), (.09, .140), (.13, .140), (.15, .118), (.15, .040), (-.17, .040)][::s] if s > 0 else [(-.17, -.048), (-.17, -.040), (.15, -.040), (.15, -.118), (.13, -.140), (.09, -.140), (-.10, -.062)], .17, wh, 'XY', (X1 - .02, s * .055, Z), .006), box((.10, .008, .05), (X1 + .07, s * .197, Z), hz, .002)] + [box((.05, .006, .012), (X1 + .02, s * .165, Z + z), glow, .001, rot=(0, 0, s * .39)) for z in (-.04, .04)]
    P += [box((.06, .22, .022), (X1 - .02, 0, Z + sz * .088), gm, .004) for sz in (-1, 1)]
    P += [limb((-.02, 0, 1.42), (-.02, 0, 1.60), .018, st), limb((-.12, 0, 1.44), (-.03, 0, 1.55), .010, st), box((.22, .11, .10), (.0, 0, 1.645), wh, .014, 5), box((.03, .12, .11), (.10, 0, 1.645), gm, .010, 4), cyl(.030, .012, (.118, -.024, 1.65), gm, 'X', 40, .003), cyl(.024, .006, (.124, -.024, 1.65), glow, 'X', 40, .001), cyl(.014, .012, (.118, .030, 1.662), gm, 'X', 28, .002), cyl(.014, .012, (.118, .030, 1.630), gm, 'X', 28, .002), limb((-.09, .03, 1.69), (-.09, .03, 1.90), .003, st, 8), stencil('IT SEES YOU', .013, (0, .0562, 1.645), LEFT)]
    k3 = finish('Rail_Kit3', P)
    sets['rail'] = ([mount, yoke, gun, coils, rack], (-.05, .16, 1.24), .42, [k2, k3])


def emissive():
    """Studio only: light up the glow surfaces. Unreal gets its own emissive mask from the glow color."""
    n = glow.node_tree.nodes; p = next(x for x in n if x.type == 'BSDF_PRINCIPLED'); p.inputs['Emission Color'].default_value = (.10, .55, 1, 1); p.inputs['Emission Strength'].default_value = 1.6


final = '--final' in sys.argv; sfx = '_baked' if final else ''; ALL = [o for v in sets.values() for o in v[0] + v[3]]; emissive()
if final:
    for o in ALL: bake(o, 4096 if o.name in ('MG762_Gun', 'Rail_Gun') else 2048 if o.name not in ('GL40_Barrel', 'Rail_Coils') else 1024); export(o)
for k, (g, foc, rad, kits) in sets.items():
    for o in ALL: o.hide_render = o not in g + kits
    render(g + kits, f'{k}_tier3{sfx}.jpg', yaw=142, pitch=16, samples=112)
    for o in ALL: o.hide_render = o not in g
    render(g, f'{k}{sfx}.jpg', yaw=38, pitch=16, samples=112)
    if not final:
        render(g, f'{k}_close.jpg', yaw=152, pitch=22, focus=foc, focus_radius=rad, samples=112)
        render(g, f'{k}_front.jpg', yaw=-55, pitch=12, samples=112)
