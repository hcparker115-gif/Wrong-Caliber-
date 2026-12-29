"""The .50 heavy gun: the player's own turret. Original design. "-- --final" bakes and exports.
Assets share one origin (ground, center of the pedestal). Pivots in meters:
  HeavyGun_Base    fixed
  HeavyGun_Yoke    yaws about Z at (0,0)
  HeavyGun_Body    pitches about Y at (0, 0, 1.16), child of Yoke
  HeavyGun_Barrel  recoils up to 0.03 along -X, child of Body
  HeavyGun_Belt    .50 cal ONLY, child of Body
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wckit import *
reset(); random.seed(7)
E = .0016; PIV = 1.16; AX = 1.215          # edge wear width, pitch pivot height, bore height
ol, gm, st, hz, rs, wd, rb, gr = (lib(k, E, s) for k, s in (('olive', 5), ('gunmetal', 6), ('steel', 6), ('hazard', 4), ('rust', 5), ('wood', 7), ('rubber', 6), ('grey', 5)))
pi = math.pi
# a gun that has been leaned on, dropped and repainted: wider, brighter wear than the stock surfaces
ol = mat('gun olive', '#4b4e36', .6, wear='#a39d90', wear_amt=.98, dirt_amt=.75, edge=.0042, scale=4, patina=.55, scratch=.35, streaks=.8, var=.2, rust=.85)
gm = mat('gun parkerized', '#30343a', .46, .8, wear='#b4b0a8', wear_amt=.86, dirt_amt=.5, edge=.0021, scale=4.5, patina=.6, scratch=.3, brushed=.2, rust=.45)
lk = mat('gun link', '#1a1b1d', .55, .8, wear='#6d6a64', wear_amt=.5, dirt_amt=.5, edge=.0004, scale=10, patina=.6, scratch=.2)
hz = mat('gun hazard', '#c9921c', .55, wear='#5a4536', wear_metal=.4, wear_rough=.7, wear_amt=.8, dirt_amt=.6, edge=.0011, scale=5, patina=.4)
olt = mat('gun olive thin', '#4b4e36', .6, wear='#a39d90', wear_amt=.9, dirt_amt=.75, edge=.0014, scale=4, patina=.55, scratch=.7, streaks=.5, var=.18)
ink = mat('stencil', '#15140f', .8, wear='#c9921c', wear_metal=0., wear_rough=.6, wear_amt=0., dirt_amt=.1, edge=.00008, scale=6, patina=.1, scratch=0.)


def stencil(text, size, loc, rot, m=None):
    c = bpy.data.curves.new('txt', 'FONT'); c.body = text; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .0003; c.offset = size * .018; c.space_line = .85; c.resolution_u = 3
    o = bpy.data.objects.new('txt', c); bpy.context.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear()
    o = bpy.data.objects.new('txt', me); bpy.context.collection.objects.link(o); me.materials.append(m or ink); o.location = loc; o.rotation_euler = rot; return o


def merged(objs):
    """One cutter out of many, so a perforated tube needs a single boolean."""
    bm = bmesh.new(); bpy.context.view_layer.update()
    for o in objs: me = o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me); bpy.data.objects.remove(o)
    me = bpy.data.meshes.new('cutter'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('cutter', me); bpy.context.collection.objects.link(o); return o


def ring_bolts(n, R, z, r, start=0, m=None): return [bolt((R * math.cos(a), R * math.sin(a), z), r, m) for a in (start + 2 * pi * i / n for i in range(n))]


def weld(points, r=.0035):
    """A lumpy bead along a line of points."""
    out = []
    for p, q in zip(points, points[1:]):
        p, q = Vector(p), Vector(q); n = max(2, int((q - p).length / (r * 1.5)))
        for i in range(n):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r * random.uniform(.85, 1.15)); me = bpy.data.meshes.new('w'); bm.to_mesh(me); bm.free()
            o = bpy.data.objects.new('w', me); bpy.context.collection.objects.link(o); me.materials.append(st); o.location = p.lerp(q, (i + .5) / n) + Vector([random.uniform(-.0006, .0006) for _ in range(3)]); out.append(o)
    return out


# ---------------- base ----------------
P = [cyl(.36, .022, (0, 0, .011), gr, seg=64, bevel=.004), ring_bolts(10, .315, .022, .017, .2)]
P += [lathe([(.0, .022), (.205, .022), (.2, .05), (.15, .16), (.118, .40), (.112, .70), (.128, .76), (.128, .80), (0, .80)], ol, 56, bevel=.003)]
for i in range(6):
    a = i * pi / 3 + .52; g = poly([(.10, .02), (.29, .02), (.29, .045), (.17, .20), (.115, .42), (.10, .42)], .014, ol, 'XZ', bevel=.003); g.rotation_euler = (0, 0, a); P.append(g)
    P.append(weld([(math.cos(a) * r + math.sin(a) * .009, math.sin(a) * r - math.cos(a) * .009, .024) for r in (.17, .285)]))
P += [tube(.134, .11, .022, (0, 0, .43), ol, seg=56, bevel=.003), ring_bolts(8, .124, .441, .0065), weld([(.121 * math.cos(a), .121 * math.sin(a), .418) for a in (2 * pi * i / 24 for i in range(25))], .0035), pipe([(-.10, .06, .66), (-.155, .09, .655), (-.17, .10, .60), (-.155, .09, .545), (-.10, .06, .54)], .008, st, 12)]
P += [tube(.165, .125, .03, (0, 0, .785), st, seg=64), ring_bolts(12, .146, .80, .008)]
gear = [box((.016, .013, .024), (.171 * math.cos(a), .171 * math.sin(a), .785), gm, .0015, 2, rot=(0, 0, a)) for a in (2 * pi * i / 60 for i in range(60))]
P += gear + [box((.13, .10, .012), (.0, -.155, .47), ol, .002), box((.12, .055, .17), (0, -.155, .56), gr, .006), box((.10, .008, .13), (0, -.186, .56), hz, .002)]
P += [bolt((sx * .04, -.19, .56 + sz * .052), .006, axis='Y', flip=True) for sx in (-1, 1) for sz in (-1, 1)]
P += [pipe([(.03, -.16, .47), (.035, -.21, .33), (.10, -.24, .14), (.20, -.26, .035), (.34, -.30, .03)], .011, rb, 12), pipe([(-.03, -.16, .47), (-.04, -.20, .30), (.03, -.26, .12), (.18, -.29, .035), (.33, -.33, .03)], .008, rb, 12), box((.13, .11, .075), (.395, -.315, .0375), gr, .006), box((.15, .13, .010), (.395, -.315, .005), st, .002)] + [bolt((.395 + sx * .065, -.315 + sy * .055, .010), .006) for sx in (-1, 1) for sy in (-1, 1)]
P += [tube(.017, .0105, .02, (.03, -.158, .465), st, seg=20), tube(.014, .0075, .02, (-.03, -.158, .465), st, seg=20)]
base = finish('HeavyGun_Base', P)

# ---------------- yoke ----------------
P = [cyl(.158, .028, (0, 0, .818), ol, seg=64), cyl(.12, .03, (0, 0, .846), gr, seg=48), ring_bolts(8, .137, .832, .009, .39)]
cheek = [(-.115, .84), (.115, .84), (.12, .90), (.075, 1.02), (.06, 1.16), (.045, 1.205), (.0, 1.225), (-.045, 1.205), (-.06, 1.16), (-.085, 1.02), (-.12, .90)]
for s in (-1, 1):
    c = poly(cheek, .02, ol, 'XZ', (0, s * .125, 0), .003)
    cut(c, cyl(.026, .06, (0, s * .125, .965), None, 'Y', bevel=0), cyl(.017, .06, (.0, s * .125, 1.055), None, 'Y', bevel=0)); P.append(c)
    P += [tube(.046, .024, .018, (0, s * .143, PIV), gr, 'Y', 48), cyl(.024, .055, (0, s * .137, PIV), st, 'Y', 40), bolt((0, s * .165, PIV), .012, axis='Y', flip=s < 0)]
    P += [bolt((.034 * math.cos(a), s * .152, PIV + .034 * math.sin(a)), .0045, axis='Y', flip=s < 0) for a in (pi / 4 + i * pi / 2 for i in range(4))]
    P += [poly([(-.10, .846), (.10, .846), (.05, .93), (-.05, .93)], .012, ol, 'XZ', (0, s * .108, 0), .002), weld([(-.112, s * .138, .846), (.112, s * .138, .846)], .004)]
# elevation arc and hand wheel
arc = [(.115 * math.cos(a), .115 * math.sin(a)) for a in (-pi * .95 + pi * .55 * i / 14 for i in range(15))]; arc += [(x * .8, z * .8) for x, z in arc[::-1]]
P += [poly(arc, .010, st, 'XZ', (0, .102, PIV), .0012), cyl(.012, .10, (-.10, .165, .985), st, 'Y'), tube(.062, .054, .010, (-.10, .212, .985), gm, 'Y', 48, .003), cyl(.014, .02, (-.10, .212, .985), gm, 'Y')]
P += [box((.112, .008, .010), (-.10, .212, .985), gm, .002, rot=(0, a, 0)) for a in (0.3, 0.3 + pi / 2)] + [cyl(.009, .045, (-.055, .235, .985), wd, 'Y', bevel=.003)]
yoke = finish('HeavyGun_Yoke', P)

# ---------------- body ----------------
W = .118; Z0, Z1 = 1.135, 1.275
P = []
recv = poly([(-.40, Z0 + .012), (-.39, Z0), (.30, Z0), (.31, Z0 + .012), (.31, Z1 - .004), (-.40, Z1 - .004)], W, gm, 'XZ', bevel=.0035)
cut(recv, box((.115, .05, .05), (.09, -W / 2, 1.232), None, 0), box((.20, .012, .012), (-.19, -W / 2, 1.215), None, 0)); P.append(recv)
P += [box((.11, .006, .046), (.09, -W / 2 + .018, 1.232), st, .001), box((.036, .02, .02), (.115, -W / 2 + .012, 1.226), st, .003)]
# side plates, ribs and rivets
for s in (-1, 1):
    P += [poly([(-.38, Z0 + .012), (-.02, Z0 + .012), (.01, Z0 + .03), (.01, Z0 + .062), (-.38, Z0 + .062)], .006, gm, 'XZ', (0, s * (W / 2 + .003), 0), .0015)]
    P += [cyl(.0048, .006, (x, s * (W / 2 + .007), z), st, 'Y', 16, .0018) for x in (-.36, -.29, -.22, -.15, -.08) for z in (Z0 + .021, Z0 + .053)]
    P += [cyl(.0055, .006, (x, s * (W / 2 + .002), Z1 - .016), st, 'Y', 16, .002) for x in (-.37, -.31, -.25)]
    P += [tube(.036, .023, .012, (0, s * (W / 2 + .010), PIV), gm, 'Y', 40), box((.05, .010, .022), (.262, s * (W / 2 + .004), 1.165), gm, .002), bolt((.262, s * (W / 2 + .009), 1.165), .007, axis='Y', flip=s < 0)]
# bearing housings that really reach the yoke, with a grease seal
for s in (-1, 1): P += [lathe([(0, -.022), (.040, -.022), (.040, -.008), (.031, -.002), (.031, .020), (0, .020)], gm, 44, 'Y', (0, s * .093, PIV), rot=(0, 0, 0 if s > 0 else pi)), tube(.034, .026, .005, (0, s * .1125, PIV), rb, 'Y', 40, .001)]
# repaired inspection hatch on the sloped rear of the cover
P += [box((.085, .066, .006), (-.150, .008, Z1 + .0275), hz, .002, rot=(0, -.11, 0)), stencil('NO USER\nSERVICEABLE PARTS', .0072, (-.150, .008, Z1 + .0313), (.11, 0, -pi / 2))] + [bolt((-.150 + sx * .036, .008 + sy * .027, Z1 + .0305 + sx * .004), .0036) for sx in (-1, 1) for sy in (-1, 1)] + [cyl(.0055, .022, (-.196, .008 + y, Z1 + .0235), st, 'Y', 20, .001) for y in (-.022, .022)]
# top cover with ribs, hinge and latch
cov = poly([(-.24, 0), (.235, 0), (.235, .018), (.20, .034), (-.10, .034), (-.21, .022), (-.24, .010)], W * .94, ol, 'XZ', (0, 0, Z1 - .002), .003); P.append(cov)
P += [box((.24, .009, .006), (.035, y, Z1 + .0345), ol, .002) for y in (-.034, 0, .034)]
P += [cyl(.0095, .030, (.246, y, Z1 + .010), st, 'Y', 24, .001) for y in (-.036, 0, .036)] + [cyl(.0045, W + .012, (.246, 0, Z1 + .010), st, 'Y', 16, .001)]
P += [box((.030, .046, .012), (-.248, 0, Z1 + .010), st, .003), box((.014, .062, .008), (-.263, 0, Z1 + .020), st, .003, rot=(0, .5, 0))]
P += [bolt((x, y, Z1 + .031), .0048) for x in (-.07, .175) for y in (-.045, .045)]
# rear block, buffer tube, spade grips, trigger
P += [box((.036, W + .012, Z1 - Z0 + .008), (-.412, 0, (Z0 + Z1) / 2), gm, .005), cyl(.027, .085, (-.462, 0, 1.222), gm, 'X', 40, .004), cyl(.021, .012, (-.508, 0, 1.222), st, 'X', 32, .003)]
P += [bolt((-.430, sy * .048, z), .0065, axis='X', flip=True) for sy in (-1, 1) for z in (Z0 + .02, Z1 - .02)]
P += [box((.022, .255, .020), (-.448, 0, z), gm, .004) for z in (1.150, 1.268)] + [box((.05, .022, .020), (-.432, s * .085, z), gm, .004) for s in (-1, 1) for z in (1.150, 1.268)]
for s in (-1, 1):
    y = s * .112; P += [lathe([(0, -.052), (.0145, -.052), (.0175, -.040), (.0185, -.012), (.0165, .015), (.0180, .038), (.0145, .052), (0, .052)], wd, 40, 'Z', (-.452, y, 1.209), bevel=.001)]
    P += [tube(.0168, .006, .005, (-.452, y, z), st, seg=32) for z in (1.1595, 1.2585)] + [bolt((-.452, y, 1.278), .0075), bolt((-.452, y, 1.140), .0075, flip=True)]
P += [poly([(-.470, 1.19), (-.455, 1.195), (-.452, 1.232), (-.474, 1.244), (-.482, 1.238), (-.474, 1.215)], .066, st, 'XZ', bevel=.003), box((.012, .10, .008), (-.462, 0, 1.183), st, .002)]
# charging handle on the right, return springs under the barrel
P += [cyl(.0068, .055, (-.12, -W / 2 - .024, 1.215), st, 'Y', 24), lathe([(0, -.02), (.0115, -.02), (.0145, -.008), (.0115, .010), (.0125, .022), (0, .026)], gm, 32, 'Y', (-.12, -W / 2 - .070, 1.215)), box((.034, .012, .020), (-.12, -W / 2 - .003, 1.215), st, .003)]
for s in (-1, 1):
    P += [cyl(.0105, .30, (.45, s * .036, 1.158), st, 'X', 28, .002), cyl(.0145, .028, (.318, s * .036, 1.158), gm, 'X', 28), cyl(.0145, .024, (.598, s * .036, 1.158), gm, 'X', 28)]
    n = 26; P.append(pipe([(.335 + .24 * i / (n * 4), s * .036 + .0135 * math.cos(i * pi / 2), 1.158 + .0135 * math.sin(i * pi / 2)) for i in range(n * 4 + 1)], .0017, gm, 8))
# perforated barrel jacket
J0, J1 = .305, .93; jk = tube(.041, .0355, J1 - J0, ((J0 + J1) / 2, 0, AX), gm, 'X', 72, .001); holes = []
for i in range(11):
    for j in range(8):
        a = 2 * pi * (j + .5 * (i % 2)) / 8; x = J0 + .055 + i * .0505
        h = cyl(.0105, .03, (0, 0, 0), None, 'Z', 18, 0); h.data.transform(Matrix.Translation((0, 0, .038))); h.rotation_euler = (a, 0, 0); h.location = (x, 0, AX); h.scale = (1.35, 1, 1); holes.append(h)
cut(jk, merged(holes)); P += [jk, tube(.050, .034, .040, (.325, 0, AX), gm, 'X', 64, .003), tube(.0475, .03, .026, (.922, 0, AX), gm, 'X', 64, .003), tube(.0455, .037, .010, (.62, 0, AX), st, 'X', 64, .002)]
P += [bolt((.325, .050 * math.sin(a), AX + .050 * math.cos(a)), .0052, axis='Z') for a in (0,)] + [box((.052, .078, .020), (.595, 0, 1.166), gm, .004)]
# sights
P += [poly([(-.02, 0), (.02, 0), (.008, .036), (-.004, .036)], .008, gm, 'XZ', (.918, 0, AX + .045), .0015), tube(.012, .0085, .006, (.920, 0, AX + .090), gm, 'X', 32, .001), cyl(.0014, .017, (.920, 0, AX + .090), gm, 'Z', 10, 0)]
P += [box((.030, .044, .010), (-.318, 0, Z1 + .001), gm, .002), box((.006, .036, .056), (-.312, 0, Z1 + .034), gm, .002), box((.010, .046, .006), (-.312, 0, Z1 + .046), st, .001), cyl(.006, .012, (-.312, .029, Z1 + .046), st, 'Y', 20)]
# feed tray (left) and spent-case chute (right)
P += [box((.170, .070, .010), (.09, W / 2 + .034, 1.219), gm, .002), box((.012, .078, .052), (.171, W / 2 + .036, 1.238), gm, .002), box((.012, .078, .052), (.009, W / 2 + .036, 1.238), gm, .002), box((.170, .016, .022), (.09, W / 2 + .006, 1.278), gm, .003)]
P += [cyl(.0065, .172, (.09, W / 2 + .067, 1.2205), st, 'X', 24, .001)]
# ammo can and its bracket
cy, cz = .285, 1.075; can = [box((.215, .125, .19), (.09, cy, cz), ol, .007), box((.222, .132, .022), (.09, cy, cz + .092), ol, .005), box((.222, .132, .010), (.09, cy, cz - .092), ol, .004)]
cut(can[0], box((.185, .10, .19), (.09, cy, cz + .03), None, 0)); cut(can[1], box((.17, .098, .05), (.09, cy, cz + .092), None, 0)); P += can
P += [box((.17, .004, .13), (.09, cy + .064, cz - .004), olt, .0012), box((.10, .003, .045), (.09, cy + .067, cz + .010), hz, .001), stencil('CAL .50\nNOTHING ELSE', .0118, (.09, cy + .0688, cz + .010), (pi / 2, 0, pi))]
P += [box((.022, .134, .006), (x, cy, cz - .095), st, .002) for x in (.02, .16)] + [box((.022, .006, .10), (x, cy - .067, cz - .05), st, .002) for x in (.02, .16)] + [box((.022, .165, .008), (x, .140, cz + .018), st, .002) for x in (.02, .16)]
P += [bolt((x, y, cz + .023), .007) for x in (.02, .16) for y in (.075, .205)] + [box((.02, .012, .05), (x, W / 2 + .010, cz + .045), st, .002) for x in (.02, .16)]
P += [pipe([(.03, cy + .070, cz + .062), (.035, cy + .092, cz + .072), (.09, cy + .097, cz + .074), (.145, cy + .092, cz + .072), (.15, cy + .070, cz + .062)], .004, st, 10)]
# shield: two battered plates with a sight gap between them
for s in (-1, 1):
    pl = poly([(s * .085, 1.03), (s * .30, 1.00), (s * .39, 1.04), (s * .40, 1.24), (s * .34, 1.335), (s * .165, 1.335), (s * .085, 1.265)][::s], .009, ol, 'YZ', (.40, 0, 0), .002, rot=(0, 0, -s * .10))
    P += [pl, poly([(s * .172, 1.285), (s * .357, 1.285), (s * .335, 1.322), (s * .172, 1.322)][::s], .003, hz, 'YZ', (.394, 0, 0), .001, rot=(0, 0, -s * .10))]
    P += [stencil('AIM AWAY' if s > 0 else 'FROM STAFF', .024, (.4175, s * .255, 1.303), (pi / 2, 0, -pi / 2 - s * .10))]
    P += [box((.014, .022, .235), (.386 + abs(y) * .09, y, 1.155), ol, .003, rot=(0, 0, -s * .10)) for y in (s * .125, s * .32)]
    P += [bolt((.378 + abs(y) * .09, y, z), .0085, axis='X', flip=True) for y in (s * .125, s * .32) for z in (1.06, 1.155, 1.25)]
    P += [box((.13, .022, .022), (.345, s * .085, 1.10 + .04), gm, .003), box((.022, .07, .03), (.392, s * .10, 1.14), gm, .003)]
body = finish('HeavyGun_Body', P)

# ---------------- barrel ----------------
B0, B1 = .29, 1.36
P = [lathe([(0, B0), (.022, B0), (.022, B0 + .05), (.0195, B0 + .08), (.0175, .95), (.0165, 1.21), (.0205, 1.215), (.0205, 1.225), (.0165, 1.23), (.0165, B1 - .02), (.0068, B1 - .02), (.0068, B1 - .12), (0, B1 - .12)], gm, 48, 'X', (0, 0, AX))]
brake = tube(.0315, .0095, .135, (1.305, 0, AX), gm, 'X', 48, .0025); slots = [box((.018, .10, .030), (x, 0, AX), None, 0) for x in (1.268, 1.302, 1.336)] + [box((.018, .018, .05), (x, 0, AX + .035), None, 0) for x in (1.285, 1.319)]
cut(brake, merged(slots)); P += [brake, tube(.034, .016, .014, (1.232, 0, AX), st, 'X', 6, .002)]
barrel = finish('HeavyGun_Barrel', P)

# ---------------- belt: .50 cal only ----------------
def fifty(loc, m_b, m_c, m_t):
    u = .001; k = [(0, 0), (9.5, 0), (10.2, .5), (10.2, 1.4), (8.6, 1.8), (8.6, 2.6), (10.1, 3.6), (9.1, 76.5), (7.2, 83), (7.1, 99), (6.5, 99)]
    j = [(6.48, 98), (6.48, 106), (6.0, 113), (5.2, 119)]; t = [(5.2, 119), (4.0, 126), (2.4, 133), (.9, 138), (0, 138)]
    return [lathe([(r * u, z * u) for r, z in q], m, 24, 'X', loc) for q, m in ((k, m_b), (j, m_c), (t, m_t))]


br, cu, tb = lib('brass', .0008, 16), lib('copper', .0008, 16), lib('tipblue', .0008, 16); path = []
for i in range(8): path.append((W / 2 - .012 + i * .0235, 1.2365))                          # across the tray
y, z = path[-1]
for a in (12, 32, 54, 74, 88, 92): y += .0235 * math.cos(math.radians(a)); z -= .0235 * math.sin(math.radians(a)); path.append((y, z))
for i in range(4): z -= .0235; path.append((y + .004 * math.sin(i * 2), z))
P = []
for i, (y, z) in enumerate(path):
    x = .018 + random.uniform(-.0012, .0012); P += fifty((x, y, z), br, cu, tb)
    P += [tube(.0112, .0098, .013, (x + d, y, z), lk, 'X', 24, .0004) for d in (.030, .058)]
    if i: py, pz = path[i - 1]; a = math.atan2(z - pz, y - py); P += [box((.026, .016, .0034), (x + .044, (y + py) / 2, (z + pz) / 2 - .002), lk, .0008, 2, rot=(a, 0, 0))]
belt = finish('HeavyGun_Belt', P)

# ---------------- upgrade kits, children of Body ----------------
def window_box(size, c, side=1):
    """Chest with a window on its +Y face."""
    b = box(size, c, ol, .007); cut(b, box((size[0] * .62, .07, size[2] * .52), (c[0], c[1] + side * size[1] / 2, c[2]), None, .004, 2)); return b


C = (.13, .305, .835); P = [window_box((.31, .18, .23), C), box((.32, .19, .022), (C[0], C[1], C[2] + .118), ol, .005), box((.32, .19, .012), (C[0], C[1], C[2] - .116), ol, .004)]
for j in range(4): P += [q for q in fifty((C[0] - .069, C[1] + .066, C[2] - .040 + j * .0265), br, cu, tb)] + [tube(.0112, .0098, .013, (C[0] - .069 + d, C[1] + .066, C[2] - .040 + j * .0265), lk, 'X', 24, .0004) for d in (.030, .058)]
P += [box((.026, .012, .16), (C[0] + sx * .12, C[1] + .093, C[2] + .02), st, .002) for sx in (-1, 1)] + [box((.024, .006, .16), (x, .285 + .068, .985), st, .002) for x in (.03, .15)] + [box((.12, .003, .034), (C[0], C[1] + .0915, C[2] + .084), hz, .001), stencil('MORE OF THE SAME', .0115, (C[0], C[1] + .0935, C[2] + .084), (pi / 2, 0, pi))]
hd = box((.075, .10, .078), (.115, 0, Z1 + .085), gm, .010, 4); cut(hd, box((.2, .078, .056), (.115, 0, Z1 + .085), None, .006, 3)); P += [hd, box((.05, .05, .016), (.115, 0, Z1 + .040), gm, .003), tube(.022, .020, .003, (.115, 0, Z1 + .085), st, 'X', 40, .0004), cyl(.0009, .054, (.115, 0, Z1 + .085), st, 'Z', 8, 0), cyl(.0009, .076, (.115, 0, Z1 + .085), st, 'Y', 8, 0)]
kit2 = finish('HeavyGun_Kit2', P); P = []
for s in (-1, 1):
    m = [ol, gr][s > 0]; P += [poly([(s * .37, 1.03), (s * .50, 1.06), (s * .53, 1.12), (s * .53, 1.27), (s * .47, 1.36), (s * .37, 1.31)][::s], .012, m, 'YZ', (.392, 0, 0), .0025, rot=(0, 0, -s * .10)), poly([(s * .10, 1.30), (s * .36, 1.32), (s * .33, 1.42), (s * .15, 1.435), (s * .10, 1.40)][::s], .012, [gr, ol][s > 0], 'YZ', (.392, 0, 0), .0025, rot=(0, 0, -s * .10))]
    P += [bolt((.3835 + abs(y) * .10, y, z), .0085, axis='X', flip=True) for y, z in ((s * .385, 1.08), (s * .385, 1.17), (s * .385, 1.26), (s * .14, 1.325), (s * .23, 1.330), (s * .31, 1.335))]
    P.append(weld([(.386 + .0 + .040, s * .405, 1.05), (.386 + .040, s * .405, 1.24)], .004))
sl = tube(.053, .0465, .25, (.765, 0, AX), hz, 'X', 64, .002); cut(sl, merged([cyl(.012, .12, (.69 + i * .05, 0, AX), None, a, 20, 0) for i in range(4) for a in ('Y', 'Z')])); P += [sl] + [tube(.057, .050, .010, (x, 0, AX), gm, 'X', 64, .002) for x in (.645, .715, .765, .815, .885)]
kit3 = finish('HeavyGun_Kit3', P)
ALL = [base, yoke, body, barrel, belt]
if '--final' in sys.argv:
    for o, s in ((base, 2048), (yoke, 2048), (body, 4096), (barrel, 1024), (belt, 2048), (kit2, 2048), (kit3, 2048)): bake(o, s); export(o)
sfx = '_baked' if '--final' in sys.argv else ''
render(ALL + [kit2, kit3], f'heavygun_tier3{sfx}.jpg', yaw=142, pitch=14, samples=128)
kit2.hide_render = kit3.hide_render = True
render(ALL, f'heavygun{sfx}.jpg', yaw=38, pitch=14, samples=128)
if not sfx:
    render(ALL, 'heavygun_close.jpg', yaw=152, pitch=24, focus=(.0, .08, 1.22), focus_radius=.30, samples=128)
    render(ALL, 'heavygun_player.jpg', yaw=90, pitch=17, focus=(.12, .03, 1.24), focus_radius=.36, samples=128)
