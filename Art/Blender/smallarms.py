"""Guards' weapons: 5.56 rifle, 9mm submachine gun, 12 gauge pump shotgun. Original designs, true size.
Points along +X, bore on the X axis, origin at the top of the pistol grip. "-- --final" bakes and exports.
Magazines have a cut-out window so the player can SEE which round the gun eats; each shows only its own caliber.
Separate parts: *_Mag (reload), *_Bolt or *_Pump (slides back along -X), Rifle_Kit2 / Rifle_Kit3 etc. (upgrade tiers, add-on parts).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wckit import *
reset(); random.seed(11); pi = math.pi; u = .001
W = dict(patina=.55, scratch=.3, scale=9)
gm = mat('sa black', '#2c2f33', .5, .75, wear='#aeaba4', wear_amt=.82, dirt_amt=.45, edge=.0011, brushed=.15, rust=.35, **W)
gt = mat('sa thin', '#33363b', .46, .8, wear='#b4b0a8', wear_amt=.7, dirt_amt=.45, edge=.0005, **W)
po = mat('sa polymer', '#24262a', .68, 0., wear='#55564f', wear_metal=0., wear_rough=.8, wear_amt=.7, dirt='#574a38', dirt_amt=.7, edge=.0011, bump=.3, **W)
tn = mat('sa tan', '#8a7a5a', .66, 0., wear='#c2b594', wear_metal=0., wear_rough=.8, wear_amt=.75, dirt_amt=.8, edge=.0011, bump=.25, **W)
wd = mat('sa walnut', '#6a3f22', .46, 0., wear='#a87c50', wear_metal=0., wear_rough=.7, wear_amt=.8, dirt_amt=.7, edge=.0014, var=.3, brushed=.5, patina=.45, scratch=.6, scale=8)
st, br, cu, tg, red, rb, hz = (lib(k, e, s) for k, e, s in (('steel', .0006, 12), ('brass', .0004, 30), ('copper', .0004, 30), ('tipgreen', .0004, 30), ('shellred', .0005, 22), ('rubber', .001, 9), ('hazard', .0007, 12)))
rl = mat('sa rail', '#2f3236', .48, .75, wear='#a9a69f', wear_amt=.6, dirt_amt=.5, edge=.00028, **W)
wb = mat('sa webbing', '#6f6247', .92, 0., wear='#9a8c69', wear_metal=0., wear_rough=.95, wear_amt=.3, dirt_amt=.9, edge=.0002, bump=.5, patina=.7, scratch=.1, scale=12)
glass = mat('sa lens', '#3a1210', .06, .9, wear='#7a2a20', wear_amt=0., dirt_amt=.15, edge=.0003, patina=.1, scratch=.3, scale=20)


def R(prof, m, loc, rot, seg=24):
    return lathe([(r * u, z * u) for r, z in prof], m, seg, 'X', loc, rot)


def r556(loc, a=0): return [R([(0, 0), (4.6, 0), (4.8, .4), (4.8, 1.2), (4.1, 1.6), (4.1, 2.3), (4.8, 3.2), (4.5, 36.5), (3.2, 39.6), (3.2, 44.7), (2.9, 44.7)], br, loc, (0, a, 0)),
                            R([(2.85, 44), (2.85, 47), (2.6, 50)], cu, loc, (0, a, 0)), R([(2.6, 50), (1.9, 53.4), (.9, 56.6), (0, 57.4)], tg, loc, (0, a, 0))]
def r9(loc, a=0): return [R([(0, 0), (4.7, 0), (4.95, .4), (4.95, 1.1), (4.2, 1.5), (4.2, 2.2), (4.95, 3), (4.8, 19), (4.5, 19.1)], br, loc, (0, a, 0)), R([(4.5, 19), (4.45, 21.5), (4.0, 25), (2.9, 28), (1.4, 29.5), (0, 29.7)], cu, loc, (0, a, 0))]


def rail(x0, x1, z, w=.0212, m=rl):
    """Toothed accessory rail along the top (or bottom, with a negative step)."""
    n = int((x1 - x0) / .010); base = poly([(-w * .36, -.004), (w * .36, -.004), (w * .5, 0), (w * .36, .0025), (-w * .36, .0025), (-w * .5, 0)], x1 - x0, m, 'YZ', ((x0 + x1) / 2, 0, z), .0004, 2)
    return [base] + [poly([(-w * .5, .0), (w * .5, .0), (w * .40, .0052), (-w * .40, .0052)], .0052, m, 'YZ', (x0 + .005 + i * .010, 0, z), .0005, 2) for i in range(n)]


def strap(points, w, t, m):
    """Flat webbing through points in the XZ plane (y is taken along), with stitched edges."""
    P = [Vector(p) for p in points]; Q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(14): h = k / 14; Q.append(.5 * ((2 * b) + (c - a) * h + (2 * a - 5 * b + 4 * c - d) * h * h + (3 * b - a - 3 * c + d) * h ** 3))
    Q.append(P[-1]); bm = bmesh.new(); rings = []; L = 0
    for i, q in enumerate(Q):
        T = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized(); n = Vector((-T.z, 0, T.x)).normalized(); y = Vector((0, 1, 0)); tw = .35 * math.sin(i * .11); n, y = n * math.cos(tw) + y * math.sin(tw), y * math.cos(tw) - n * math.sin(tw)
        rings.append([bm.verts.new(q + n * w * a + y * t * b) for a, b in ((-.5, -.3), (-.46, -.5), (-.40, -.36), (.40, -.36), (.46, -.5), (.5, -.3), (.5, .3), (.46, .5), (.40, .36), (-.40, .36), (-.46, .5), (-.5, .3))])
    for a, b in zip(rings, rings[1:]):
        for i in range(12): bm.faces.new((a[i], a[(i + 1) % 12], b[(i + 1) % 12], b[i]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('strap'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('strap', me); bpy.context.collection.objects.link(o); me.materials.append(m); return o


def mag(name, path, wid, thick, window, rnd, pitch, rlen, m, base_m, lean):
    """path(t) -> (x, z, angle) down the middle. window = (from, to) in t. rnd draws one round at the back of the stack."""
    bent = abs(path(1)[2] - path(0)[2]) > .01; N = 14 if bent else 1; P = [path(i / N) for i in range(N + 1)]
    def edge(k): return [(x + math.cos(a) * k * wid / 2, z - math.sin(a) * k * wid / 2) for x, z, a in P]
    body = poly(edge(1) + edge(-1)[::-1], thick, m, 'XZ', bevel=.0025); L = sum(math.dist(p[:2], q[:2]) for p, q in zip(P, P[1:])); parts = [body]
    t0, t1 = window; Q = [path(t0 + (t1 - t0) * i / (10 if bent else 1)) for i in range(11 if bent else 2)]; kw = .40
    def slot(k): return [(x + math.cos(a) * k * wid, z - math.sin(a) * k * wid) for x, z, a in Q]
    cut(body, *[poly(slot(kw) + slot(-kw)[::-1], .010, None, 'XZ', (0, s * thick / 2, 0), 0) for s in (-1, 1)])
    n = int(L * (t1 - t0) / pitch)
    for s in (-1, 1):
        for i in range(n):
            x, z, a = path(t0 + (t1 - t0) * (i + .5) / n); a += lean; parts += rnd((x - math.cos(a) * rlen / 2, s * (thick / 2 - .0052), z + math.sin(a) * rlen / 2), a)
    # pressed ribs either side of the window, and the floor plate
    for s in (-1, 1):
        for k in (-.445, .445):
            for i in range(10): x, z, a = path(t0 + (t1 - t0) * (i + .5) / 10); parts.append(box((.0022, .0016, L * (t1 - t0) / 10 * 1.06), (x + math.cos(a) * k * wid, s * thick / 2, z - math.sin(a) * k * wid), m, .0004, 2, rot=(0, a, 0)))
    x, z, a = path(1.0); parts += [box((wid * 1.10, thick * 1.22, .009), (x, 0, z), base_m, .002, rot=(0, a, 0))]
    return finish(name, parts, 32)


def guard_loop(x0, x1, z, d, m, r=.0024): return pipe([(x0, 0, z), (x0 + .004, 0, z - d * .8), (x0 + .014, 0, z - d), (x1 - .012, 0, z - d), (x1 - .002, 0, z - d * .75), (x1, 0, z)], r, m, 10)
def trigger(x, z): return poly([(-.004, 0), (.005, 0), (.0035, -.010), (.006, -.022), (.003, -.024), (-.001, -.012)], .006, st, 'XZ', (x, 0, z), .001, 2)


def pistol_grip(m, z=-.030, tex=True):
    g = poly([(.016, 0), (.020, -.012), (.012, -.028), (.013, -.045), (.004, -.062), (.002, -.092), (-.034, -.088), (-.026, -.050), (-.022, -.016), (-.028, 0)], .029, m, 'XZ', (0, 0, z), .007, 4)
    dots = [box((.0032, .0012, .0032), (-.003 - r * .0016 + c * .0056, s * .0146, z - .030 - r * .0058), m, .0004, 1, rot=(0, .785, 0)) for s in (-1, 1) for r in range(9) for c in range(-1, 3)] if tex else []
    return [g] + dots


# ================================ 5.56 rifle ================================
P = pistol_grip(po)
lower = poly([(-.050, -.012), (-.050, -.030), (-.034, -.036), (.022, -.036), (.062, -.036), (.066, -.058), (.140, -.058), (.143, -.012)], .025, gm, 'XZ', bevel=.0025); P.append(lower)
upper = poly([(-.052, -.013), (-.052, .010), (-.044, .017), (.128, .017), (.147, .012), (.147, -.013)], .0265, gm, 'XZ', bevel=.003)
cut(upper, box((.062, .012, .017), (.082, -.0135, -.001), None, 0)); P.append(upper)
P += [guard_loop(.018, .064, -.035, .026, gm), trigger(.036, -.034), box((.060, .004, .015), (.082, -.0088, -.001), st, .001)]
P += [box((.066, .0022, .019), (.082, -.0140, -.021), gt, .0006, rot=(.55, 0, 0)), cyl(.0018, .070, (.082, -.0142, -.0115), st, 'X', 12, .0004), poly([(0, 0), (.014, 0), (0, -.012)], .006, gm, 'XZ', (.034, -.0145, .004), .001)]
P += [cyl(.0046, .012, (.028, -.0165, .0), gm, 'Y', 20, .001), box((.020, .003, .006), (.010, .0138, -.022), st, .001, rot=(0, .3, 0)), cyl(.004, .0285, (.010, 0, -.022), st, 'Y', 20, .0008)]
P += [cyl(.0032, .0275, (x, 0, z), st, 'Y', 16, .0006) for x, z in ((-.036, -.022), (.060, -.026), (.134, -.022))] + [box((.010, .004, .012), (.062, -.0135, -.040), gm, .001), tube(.0062, .0045, .0275, (.060, 0, -.040), gm, 'Y', 20, .0006)]
P += rail(-.048, .146, .0205)
# octagonal vented handguard
hg = lathe([(.0165, .147), (.0235, .147), (.0235, .425), (.0165, .425), (.0165, .147)], tn, 8, 'X', bevel=0); hg.data.transform(Matrix.Rotation(pi / 8, 4, 'X')); w = hg.modifiers.new('weld', 'WELD'); w.merge_threshold = 1e-6; b = hg.modifiers.new('bev', 'BEVEL'); b.width = .0016; b.segments = 3; b.limit_method = 'ANGLE'
sl = []
for k in range(6):
    for a in (pi / 2, -pi / 2, pi / 4, -pi / 4, 3 * pi / 4, -3 * pi / 4):
        sl.append(box((.030, .0078, .02), (.176 + k * .044, -math.sin(a) * .024, math.cos(a) * .024), None, .0035, 4, rot=(a, 0, 0)))
bm = bmesh.new(); bpy.context.view_layer.update()
for o in sl:
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().copy(); e.transform(o.matrix_world); bm.from_mesh(e)
for o in sl: bpy.data.objects.remove(o)
cm = bpy.data.meshes.new('c'); bm.to_mesh(cm); bm.free(); co = bpy.data.objects.new('c', cm); bpy.context.collection.objects.link(co); cut(hg, co)
P += [hg] + rail(.150, .422, .0245) + [tube(.0245, .014, .008, (.151, 0, 0), gm, 'X', 48, .001), tube(.0225, .010, .004, (.424, 0, 0), gm, 'X', 48, .0008)]
P += [cyl(.0048, .26, (.29, 0, .0125), st, 'X', 16, .0005)]
P += [lathe([(0, .13), (.0098, .13), (.0098, .40), (.0088, .41), (.0088, .455), (.0105, .456), (.0105, .482), (.0082, .483), (.0076, .575), (.0028, .575), (.0028, .55), (0, .55)], gm, 40, 'X')]
fh = tube(.0108, .0042, .052, (.592, 0, 0), gm, 'X', 40, .001); cut(fh, *[box((.030, .0034, .012), (.596, -math.sin(a) * .010, math.cos(a) * .010), None, 0, rot=(a, 0, 0)) for a in (i * pi / 3 for i in range(6))]); P += [fh, tube(.0118, .008, .005, (.565, 0, 0), st, 'X', 6, .0005)]
# gas block with front sight post, rear flip sight
P += [poly([(-.014, 0), (.014, 0), (.012, .018), (.004, .040), (-.004, .040), (-.010, .018)], .014, gm, 'XZ', (.469, 0, .006), .0015), box((.004, .003, .012), (.469, 0, .050), st, .0005)] + [box((.006, .0025, .018), (.469, s * .0062, .051), gm, .0006, rot=(-s * .15, 0, 0)) for s in (-1, 1)]
P += [box((.022, .024, .008), (-.030, 0, .029), gm, .0015), box((.004, .020, .026), (-.034, 0, .044), gm, .002), tube(.0062, .0022, .0045, (-.034, 0, .052), gm, 'X', 24, .0004), cyl(.005, .007, (-.030, .0145, .031), st, 'Y', 20, .0008)]
# buffer tube and stock
P += [cyl(.0145, .145, (-.122, 0, -.002), gm, 'X', 40, .001), tube(.0185, .012, .008, (-.056, 0, -.002), st, 'X', 24, .001)]
sk = poly([(-.110, .016), (-.112, -.020), (-.150, -.034), (-.205, -.098), (-.226, -.100), (-.226, .010), (-.216, .018)], .032, po, 'XZ', bevel=.005, seg=4)
cut(sk, poly([(-.160, -.026), (-.206, -.080), (-.206, -.026)], .06, None, 'XZ', bevel=.0)); P += [sk, poly([(-.225, .014), (-.225, -.103), (-.236, -.100), (-.238, .008), (-.232, .014)], .034, rb, 'XZ', bevel=.003)]
P += [box((.003, .035, .0025), (-.2365, 0, -.004 - i * .0085), rb, .0008, 2) for i in range(11)] + [box((.030, .010, .006), (-.140, 0, -.034), gm, .0015, rot=(0, -.25, 0)), box((.055, .0335, .010), (-.165, 0, .004), po, .002)]
# sling, frayed and hanging
P += [strap([(-.218, .019, -.055), (-.19, .026, -.105), (-.05, .032, -.172), (.12, .034, -.158), (.29, .029, -.082), (.402, .0205, -.028)], .024, .0022, wb), tube(.007, .005, .004, (.402, .019, -.026), st, 'Y', 20, .0005), box((.006, .0060, .034), (.205, .0315, -.124), st, .0012, rot=(0, -.42, 0)), box((.006, .0060, .034), (.232, .0310, -.112), st, .0012, rot=(0, -.42, 0)), box((.034, .0060, .004), (.212, .0315, -.103), st, .001, rot=(0, -.42, 0)), box((.034, .0060, .004), (.226, .0310, -.133), st, .001, rot=(0, -.42, 0)), tube(.007, .005, .004, (-.216, .017, -.058), st, 'Y', 20, .0005)]
rifle = finish('Rifle', P)
def pth(t): a = -.02 - .34 * t; return (.103 + .036 * t ** 1.8, -.050 - .165 * t, a)
rmag = mag('Rifle_Mag', pth, .064, .0235, (.20, .93), r556, .0112, .0574, gt, po, 0)
# tier 2: red-dot sight. tier 3: suppressor and foregrip
P = [box((.050, .030, .010), (.055, 0, .030), gm, .002), box((.060, .034, .012), (.055, 0, .040), gm, .003)]
hood = box((.040, .040, .036), (.060, 0, .061), gm, .005, 4); cut(hood, box((.08, .030, .026), (.060, 0, .062), None, .003, 3)); P += [hood, box((.0016, .031, .027), (.076, 0, .062), glass, 0), box((.0016, .031, .027), (.044, 0, .062), glass, 0), cyl(.0075, .008, (.045, -.020, .040), gm, 'Y', 28, .001), cyl(.0055, .006, (.064, -.0195, .040), st, 'Y', 24, .0006), bolt((.055, .0155, .030), .0045, axis='Y')]
kit2 = finish('Rifle_Kit2', P)
P = [lathe([(.0045, .578), (.017, .578), (.019, .581), (.019, .612), (.0182, .613), (.0182, .755), (.019, .756), (.019, .772), (.016, .776), (.0045, .776)], gm, 56, 'X')] + [tube(.0193, .017, .003, (x, 0, 0), st, 'X', 56, .0004) for x in (.620, .640, .660)] + [box((.026, .0025, .0022), (.595, -math.sin(a) * .0192, math.cos(a) * .0192), gm, .0006, 2, rot=(a, 0, 0)) for a in (i * pi / 9 for i in range(18))]
P += [box((.050, .024, .010), (.300, 0, -.028), po, .002), lathe([(0, -.112), (.013, -.112), (.0155, -.106), (.0145, -.090), (.0158, -.078), (.0145, -.066), (.0158, -.054), (.0140, -.042), (.0160, -.032), (0, -.032)], po, 36, 'Z', (.300, 0, 0)), bolt((.300, -.0125, -.028), .005, axis='Y', flip=True)]
P += [cyl(.0125, .070, (.355, -.034, .004), gm, 'X', 32, .002), cyl(.0155, .022, (.398, -.034, .004), gm, 'X', 32, .002), cyl(.0130, .002, (.4095, -.034, .004), st, 'X', 32, .0004), box((.020, .014, .016), (.350, -.0245, .004), gm, .002)]
kit3 = finish('Rifle_Kit3', P)

# ================================ 9mm submachine gun ================================
P = pistol_grip(po, -.034)
tubeR = tube(.0205, .0165, .235, (.0325, 0, 0), gm, 'X', 56, .001); cut(tubeR, box((.056, .03, .020), (.085, -.018, .004), None, 0), box((.110, .010, .0085), (-.01, .0195, .006), None, 0)); P.append(tubeR)
P += [cyl(.0150, .20, (.03, 0, 0), st, 'X', 40, .001), poly([(-.085, -.016), (-.080, -.038), (.020, -.040), (.062, -.040), (.066, -.016)], .028, gm, 'XZ', bevel=.0025), guard_loop(.018, .066, -.038, .026, gm), trigger(.036, -.037)]
P += [lathe([(0, -.106), (.016, -.106), (.0215, -.102), (.0222, -.098), (.0222, -.083), (0, -.083)], gm, 48, 'X', bevel=.0005)] + [box((.014, .0024, .0022), (-.0905, -math.sin(a) * .0222, math.cos(a) * .0222), gm, .0006, 2, rot=(a, 0, 0)) for a in (i * pi / 12 for i in range(24))]
P += [box((.044, .031, .058), (.100, 0, -.038), gm, .003), box((.050, .034, .008), (.100, 0, -.066), gm, .0025), box((.006, .014, .030), (.072, 0, -.058), st, .0015, rot=(0, .15, 0))]
# perforated barrel shroud
sh = tube(.0185, .0158, .150, (.225, 0, 0), gt, 'X', 56, .0008); bm = bmesh.new()
for i in range(6):
    for j in range(6):
        a = 2 * pi * (j + .5 * (i % 2)) / 6; c = bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=.0056, radius2=.0056, depth=.012)['verts']; M = Matrix.Translation((.166 + i * .0225, 0, 0)) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((0, 0, .017)); bmesh.ops.transform(bm, matrix=M, verts=c)
cm = bpy.data.meshes.new('c'); bm.to_mesh(cm); bm.free(); co = bpy.data.objects.new('c', cm); bpy.context.collection.objects.link(co); cut(sh, co)
P += [sh, tube(.0225, .015, .014, (.156, 0, 0), gm, 'X', 48, .0012), lathe([(0, .14), (.0085, .14), (.0085, .315), (.0052, .316), (.0052, .30), (0, .30)], st, 32, 'X'), tube(.0190, .008, .010, (.300, 0, 0), gm, 'X', 48, .001)]
P += [poly([(-.010, 0), (.008, 0), (.003, .020), (-.003, .020)], .005, gm, 'XZ', (.290, 0, .017), .0008)] + [box((.014, .0025, .024), (.290, s * .009, .028), gm, .0008, rot=(-s * .12, 0, 0)) for s in (-1, 1)]
P += [box((.030, .016, .008), (-.055, 0, .0225), gm, .0015), box((.003, .018, .018), (-.062, 0, .034), gm, .001), box((.018, .013, .003), (-.050, 0, .029), st, .0008, rot=(0, .12, 0))]
# folding wire stock, wooden foregrip block
P += [pipe([(-.085, s * .019, -.024), (-.16, s * .019, -.026), (-.26, s * .019, -.034), (-.272, s * .019, -.040)], .0036, st, 12) for s in (-1, 1)] + [pipe([(-.270, -.021, .012), (-.274, -.012, .020), (-.274, .012, .020), (-.270, .021, .012), (-.268, .021, -.060), (-.274, .012, -.072), (-.274, -.012, -.072), (-.268, -.021, -.060)], .0042, st, 12, cyclic=True)]
P += [cyl(.010, .010, (-.085, s * .019, -.026), gm, 'Y', 28, .0012) for s in (-1, 1)] + [bolt((-.085, s * .024, -.026), .005, axis='Y', flip=s < 0) for s in (-1, 1)]
P += [poly([(.150, -.017), (.152, -.034), (.170, -.040), (.262, -.036), (.276, -.028), (.276, -.017)], .034, wd, 'XZ', bevel=.006, seg=4)] + [box((.004, .035, .002), (.180 + i * .012, 0, -.0385 + i * .0004), wd, .0006, 2) for i in range(6)]
smg = finish('SMG', P)
bolt_ = finish('SMG_Bolt', [cyl(.0048, .030, (.030, .030, .006), st, 'Y', 24, .0008), lathe([(0, 0), (.006, 0), (.0085, .004), (.0075, .012), (.005, .015), (0, .015)], gm, 28, 'Y', (.030, .044, .006)), box((.018, .006, .0075), (.030, .0185, .006), st, .001)])
smag = mag('SMG_Mag', lambda t: (.100 + .004 * t, -.066 - .165 * t, -.03), .037, .0235, (.10, .94), r9, .0108, .0297, gt, gm, 0)
# tier 2: drum-free upgrades. A long second magazine taped on, and a wire guard. tier 3: compensator and laser box
m2 = mag('m2', lambda t: (.143 + .004 * t, -.092 - .165 * t, -.03), .037, .0235, (.10, .94), r9, .0108, .0297, gt, gm, 0)
smag2 = finish('SMG_Kit2_Mag', [m2] + [box((.088, .0275, .016), (.123, 0, z), wb, .003, rot=(0, .05, 0)) for z in (-.118, -.205)])
P = [box((.050, .030, .008), (.10, 0, .0245), gm, .0015)] + rail(.040, .140, .0275)
hood = tube(.0165, .0135, .046, (.090, 0, .050), gm, 'X', 48, .0012); P += [hood, box((.034, .020, .014), (.090, 0, .034), gm, .002), cyl(.0136, .0012, (.108, 0, .050), glass, 'X', 48, 0), cyl(.0136, .0012, (.072, 0, .050), glass, 'X', 48, 0), cyl(.0070, .010, (.090, 0, .070), gm, 'Z', 28, .001), cyl(.0070, .010, (.090, -.019, .050), gm, 'Y', 28, .001)]
smg2 = finish('SMG_Kit2', P)
comp = tube(.0150, .0055, .052, (.340, 0, 0), gm, 'X', 48, .0015); cut(comp, *[box((.0075, .04, .014), (.328 + i * .014, 0, .010), None, 0) for i in range(3)])
smg3 = finish('SMG_Kit3', [comp, tube(.0165, .008, .006, (.318, 0, 0), st, 'X', 6, .0006), box((.056, .018, .020), (.215, -.0285, .004), tn, .003), cyl(.0058, .006, (.245, -.0290, .006), gm, 'X', 24, .0008), cyl(.0036, .0065, (.2455, -.0290, .006), glass, 'X', 24, 0), pipe([(.187, -.030, .002), (.150, -.028, -.012), (.120, -.022, -.018), (.075, -.018, -.022)], .0020, rb, 8), box((.012, .010, .014), (.215, -.0200, .004), gm, .001)])

# ================================ 12 gauge pump ================================
P = [poly([(-.070, -.034), (-.076, -.010), (-.062, .012), (-.030, .022), (.120, .022), (.128, .014), (.128, -.036), (.040, -.040), (-.020, -.040)], .034, gm, 'XZ', bevel=.004, seg=4)]
cut(P[0], box((.074, .014, .022), (.070, -.0170, .004), None, .003, 3), box((.078, .020, .012), (.075, 0, -.040), None, 0)); P += [box((.076, .006, .021), (.070, -.0125, .004), st, .001), guard_loop(-.012, .036, -.039, .028, gm, .0030), trigger(.010, -.038), cyl(.0035, .036, (-.040, 0, -.026), st, 'Y', 18, .0006), cyl(.0035, .036, (.030, 0, -.030), st, 'Y', 18, .0006)]
P += [lathe([(0, .12), (.0135, .12), (.0135, .15), (.0118, .17), (.0112, .62), (.0118, .625), (.0118, .632), (.0095, .632), (.0095, .622), (0, .622)], gm, 48, 'X', (0, 0, .006)), lathe([(0, .12), (.0128, .12), (.0128, .50), (.0150, .502), (.0150, .530), (.0120, .538), (0, .540)], gm, 48, 'X', (0, 0, -.022)), box((.014, .020, .040), (.488, 0, -.008), gt, .003)]
P += [box((.0045, .0045, .011), (.618, 0, .0215), br, .001), cyl(.0024, .005, (.618, 0, .028), br, 'Z', 16, .0008)] + [box((.004, .0026, .0014), (-.024 + i * .008, 0, .0221), gm, .0004, 1) for i in range(14)]
# heat shield over the barrel
hs = lathe([(.0150, .150), (.0166, .150), (.0166, .400), (.0150, .400), (.0150, .150)], gt, 48, 'X', (0, 0, .006)); w = hs.modifiers.new('weld', 'WELD'); w.merge_threshold = 1e-6; bm = bmesh.new()
for i in range(8):
    for a in (-.75, 0, .75):
        c = bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=.0045, radius2=.0045, depth=.012)['verts']; M = Matrix.Translation((.172 + i * .030, 0, .006)) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((0, 0, .0158)) @ Matrix.Scale(2.1, 4, (1, 0, 0)); bmesh.ops.transform(bm, matrix=M, verts=c)
c = bmesh.ops.create_cube(bm, size=1)['verts']; bmesh.ops.transform(bm, matrix=Matrix.Translation((.275, 0, -.010)) @ Matrix.Diagonal((.3, .05, .028, 1)), verts=c)
cm = bpy.data.meshes.new('c'); bm.to_mesh(cm); bm.free(); co = bpy.data.objects.new('c', cm); bpy.context.collection.objects.link(co); cut(hs, co); P.append(hs)
# walnut stock with a wrist, recoil pad, brass repair plate
sk = poly([(-.040, .010), (-.040, -.030), (-.078, -.041), (-.110, -.046), (-.150, -.054), (-.330, -.106), (-.345, -.104), (-.340, .002), (-.330, .006), (-.150, -.004), (-.105, -.006), (-.080, .004)], .040, wd, 'XZ', bevel=.009, seg=6)
for v in sk.data.vertices: v.co.y *= .30 if v.co.x > -.05 else .76 if v.co.x > -.09 else .84 if v.co.x > -.12 else 1.
P += [sk, poly([(-.341, .001), (-.346, -.105), (-.360, -.103), (-.357, -.002)], .040, rb, 'XZ', bevel=.004)]
P += [poly([(-.250, -.030), (-.190, -.018), (-.186, -.046), (-.246, -.058)], .0425, br, 'XZ', bevel=.0008)] + [cyl(.0026, .0435, p, st, 'Y', 14, .0006) for p in ((-.243, 0, -.036), (-.194, 0, -.025), (-.191, 0, -.042), (-.240, 0, -.051))]
# side saddle: six red shells and nothing else
P += [box((.128, .004, .030), (.055, .0195, -.006), gm, .001), box((.130, .006, .008), (.055, .0230, -.012), gm, .0015)]
def shell(loc, up=True):
    f = 1 if up else -1; q = lambda pr: [(r * u, f * z * u) for r, z in pr]
    return [lathe(q([(0, 0), (11.2, 0), (11.2, 1.4), (10.5, 2), (10.5, 15.6), (10.1, 16.2)]), br, 40, 'Z', loc), lathe(q([(10.1, 15), (10.15, 62), (9.6, 65), (8.2, 66.3), (5, 65), (0, 64)]), red, 40, 'Z', loc)]
for i in range(6): x = -.002 + i * .0228; P += shell((x, .0325, -.038)) + [tube(.0118, .0100, .011, (x, .0325, -.010), gt, 'Z', 32, .0004)]
P += [bolt((x, .0220, .010), .0035, axis='Y') for x in (-.004, .114)]
pump = finish('Shotgun', P)
f = lathe([(.0135, .205), (.0200, .206), (.0225, .212), (.0235, .225)] + [(.0235 - (.0018 if i % 2 else 0), .230 + i * .0055) for i in range(20)] + [(.0235, .345), (.0215, .356), (.0135, .358)], wd, 48, 'X', (0, 0, -.022))
cut(f, cyl(.0178, .3, (.28, 0, .006), None, 'X', 40, 0))
fore = finish('Shotgun_Pump', [f] + [box((.090, .0035, .007), (.160, s * .0140, -.022), st, .0008) for s in (-1, 1)])
# tier 2: extended tube and lamp; tier 3: breaching brake
kit = finish('Shotgun_Kit2', [lathe([(.0128, .538), (.0150, .540), (.0150, .556), (.0128, .558), (.0128, .598), (.0140, .600), (.0140, .612), (0, .614)], gm, 48, 'X', (0, 0, -.022)), cyl(.0135, .085, (.470, -.026, -.016), gm, 'X', 36, .002), cyl(.0165, .024, (.520, -.026, -.016), gm, 'X', 36, .002), cyl(.0142, .002, (.5325, -.026, -.016), st, 'X', 36, .0004), box((.022, .016, .018), (.470, -.012, -.014), gm, .002)])
bk = tube(.0170, .0098, .070, (.662, 0, .006), gm, 'X', 48, .0016); cut(bk, *[box((.009, .05, .013), (.648 + i * .016, 0, .006), None, 0) for i in range(3)]); q_ = [(-.027, -.014), (-.027, .016), (-.014, .031), (.014, .031), (.027, .016), (.027, -.014), (.023, -.014), (.023, .0145), (.0125, .027), (-.0125, .027), (-.023, .0145), (-.023, -.014)]
sg = poly(q_, .15, tn, 'YZ', (.495, 0, .006), .0012); cut(sg, *[box((.022, .1, .010), (.445 + i * .034, 0, .010), None, 0) for i in range(4)])
kit_ = finish('Shotgun_Kit3', [sg] + [bolt((x, s * .027, -.002), .005, axis='Y', flip=s < 0) for x in (.43, .56) for s in (-1, 1)] + [bk, tube(.0185, .011, .007, (.632, 0, .006), st, 'X', 6, .0006)] + [box((.010, .0045, .0045), (.700, -math.sin(a) * .0145, .006 + math.cos(a) * .0145), gm, .0008, 2, rot=(a, 0, 0)) for a in (i * pi / 4 for i in range(8))])

G = {'rifle': [rifle, rmag, kit2, kit3], 'smg': [smg, bolt_, smag, smg2, smag2, smg3], 'shotgun': [pump, fore, kit, kit_]}; ALL = [o for g in G.values() for o in g]
if '--final' in sys.argv:
    for o in ALL: bake(o, 2048 if o in (rifle, smg, pump) else 1024); export(o)
sfx = '_baked' if '--final' in sys.argv else ''
only = [a for a in sys.argv if a in G] or list(G)
for k in only:
    g = G[k]
    for o in ALL: o.hide_render = o not in g or '_Kit' in o.name
    base = [o for o in g if '_Kit' not in o.name]; render(base, f'{k}{sfx}.jpg', yaw=-14, pitch=8, samples=112)
    if not sfx:
        render(base, f'{k}_close.jpg', yaw=28 if k != 'shotgun' else 160, pitch=14, focus=(.07, 0, -.02), focus_radius=.12, samples=112)
        for o in g: o.hide_render = False
        render(g, f'{k}_tier3.jpg', yaw=-24, pitch=12, samples=112)
