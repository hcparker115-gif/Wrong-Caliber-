"""All rounds at true size, base on the ground, pointing up. Pass "-- --final" to bake and export."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wckit import *
reset(); u = .001


def mm(p): return [(r * u, z * u) for r, z in p]


def case(L, base_r, sh_r, sh_z, neck_z, neck_r):
    """Brass case in mm: rim, extractor groove, primer pocket, shoulder, open mouth."""
    pr = base_r * .45
    p = [(0, .35), (pr * .93, .35), (pr, 0), (base_r * .93, 0), (base_r, .35), (base_r, 1.1), (base_r * .97, 1.35), (base_r * .84, 1.6), (base_r * .84, 2.3), (base_r * .985, 3.3), (base_r, 3.8), (sh_r, sh_z)]
    if neck_r < sh_r * .97: t = sh_r - neck_r; p += [(sh_r - t * .06, sh_z + (neck_z - sh_z) * .1), (neck_r + t * .06, neck_z - (neck_z - sh_z) * .08), (neck_r, neck_z + .4)]
    return mm(p + [(neck_r, L - .3), (neck_r * .985, L), (neck_r * .93, L), (neck_r * .93, L - 2)])


def ogive(r, z0, z1, tip, n=18, k=1.75): return mm([(tip + (r - tip) * (1 - (i / n) ** k), z0 + (z1 - z0) * i / n) for i in range(n + 1)])
def primer(r): return lathe(mm([(0, .3), (r * .78, .3), (r * .92, .42), (r * .92, .9)]), lib('copper', r * .06 * u, 40), 40)


def bottleneck(name, L, OAL, br, sr, sz, nz, nr, bullet, tipkey):
    e = br * .05 * u; sc = 170 / br; cu = lib('copper', e, sc)
    tipz = (L + (OAL - L) * .50) * u; o = ogive(bullet, L + (OAL - L) * .22, OAL, bullet * .13)
    low = [(bullet * u, (L - 3) * u)] + [q for q in o if q[1] <= tipz]; top = [low[-1]] + [q for q in o if q[1] > tipz] + [(0, OAL * u)]
    ring = lathe(mm([(bullet * 1.001, L + .25), (bullet * 1.03, L + .5), (bullet * 1.03, L + 1.1), (bullet * 1.001, L + 1.4)]), lib('gunmetal', e, sc), 72)
    return finish(name, [lathe(case(L, br, sr, sz, nz, nr), lib('brass', e, sc), 72), primer(br * .45), lathe(low, cu, 72), ring, lathe(top, lib(tipkey, e, sc), 72)], 30)


bottleneck('Ammo_556', 44.7, 57.4, 4.8, 4.5, 36.5, 39.6, 3.2, 2.85, 'tipgreen')
bottleneck('Ammo_762', 51.2, 71, 6.0, 5.76, 39.6, 43.5, 4.35, 3.91, 'copper')
bottleneck('Ammo_50', 99, 138, 10.2, 9.1, 76.5, 83.5, 7.1, 6.48, 'tipblue')
nose = [(4.5 * math.sqrt(max(0, 1 - (i / 16) ** 2.3)), 20 + 9.7 * i / 16) for i in range(17)]
finish('Ammo_9mm', [lathe(case(19.15, 4.95, 4.8, 18, 19, 4.8), lib('brass', .0003, 34), 64), primer(2.2), lathe(mm([(4.5, 17)] + nose), lib('copper', .0003, 34), 64)], 30)

# 12 gauge: ribbed plastic hull, brass head, folded crimp
seg = 96; bm = bmesh.new(); rings = []
for z, k, rib in ((15.5, 1, 0), (16.2, 1, 1), (62.6, 1, 1), (63.4, 1, 0), (65, .985, 0), (66.3, .93, 0), (66.8, .84, 0)):
    rings.append([bm.verts.new(((10.1 * k + (.18 if rib and i % 3 else 0)) * u * math.cos(2 * math.pi * i / seg), (10.1 * k + (.18 if rib and i % 3 else 0)) * u * math.sin(2 * math.pi * i / seg), z * u)) for i in range(seg)])
for f, z in ((.62, 65.2), (.3, 64.2), (.05, 63.6)):
    rings.append([bm.verts.new((10.1 * f * u * math.cos(2 * math.pi * i / seg), 10.1 * f * u * math.sin(2 * math.pi * i / seg), (z + .8 * abs(math.cos(i / seg * math.pi * 6)) * (f > .1)) * u)) for i in range(seg)])
for a, b in zip(rings, rings[1:]):
    for i in range(seg): bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
bm.faces.new(rings[-1]); hull = bpy.data.objects.new('hull', bpy.data.meshes.new('hull')); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(hull.data); bm.free()
bpy.context.collection.objects.link(hull); hull.data.materials.append(lib('shellred', .0005, 20))
head = [(0, .35), (3, .35), (3.2, 0), (10.6, 0), (11.2, .4), (11.2, 1.4), (10.7, 1.9), (10.45, 2.6), (10.45, 9), (10.6, 9.4), (10.6, 10.2), (10.45, 10.6), (10.45, 15.6), (10.3, 16.2), (9.9, 16.2)]
finish('Ammo_12ga', [hull, lathe(mm(head), lib('brass', .0005, 20), 72), primer(3.3)], 28)

# 40mm: squat case, driving band, orange nose, fuze with flats
grenade = [(0, .8), (8, .8), (8.4, 0), (21.6, 0), (22, .6), (22, 2.2), (21, 2.8), (19.6, 3.2), (19.6, 4.8), (20.7, 5.6), (20.7, 44), (20.2, 46), (19.2, 46)]
finish('Ammo_40mm', [lathe(mm(grenade), lib('steel', .001, 11), 80), primer(8.3),
                     lathe(mm([(19.4, 44), (19.4, 50), (20.4, 50.6), (20.4, 54), (19.6, 54.6), (19.6, 60)]), lib('copper', .001, 11), 80),
                     lathe([(.0196, .06)] + ogive(19.4, 60.6, 84, 11.5, 14, 2.1), lib('orange', .001, 11), 80),
                     lathe(mm([(12.2, 83.4), (12.2, 88), (11.2, 89), (9.5, 91), (6, 93), (0, 93.6)]), lib('steel', .0008, 13), 12, bevel=.0004)], 30)

# junk: a crushed, bent case. The sharp elbow is how players spot it (GPT's art note)
prof = case(51.2, 6, 5.76, 39.6, 43.5, 4.35); dense = []
for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
    n = max(1, int(abs(z1 - z0) / .0012)); dense += [(r0 + (r1 - r0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
junk = lathe(dense + [prof[-1]], mat('junk', '#77736a', .6, .7, wear='#4c3a2b', wear_metal=.2, wear_rough=.85, wear_amt=.9, dirt_amt=.8, bump=.5, scale=12, edge=.0004), 64)
for v in junk.data.vertices:
    z = v.co.z / u
    if z > 14:
        if z < 40: v.co.x *= 1 - .5 * math.sin(math.pi * (z - 14) / 26); v.co.y *= 1 + .18 * math.sin(math.pi * (z - 14) / 26)
        # bend along an arc of 16 mm, then carry on straight
        t = min(16, z - 14); th = math.radians(52); A = th * t / 16; rad = 16 * u / th; ext = max(0, z - 30) * u; x = v.co.x
        v.co.x = rad * (1 - math.cos(A)) + x * math.cos(A) + ext * math.sin(A); v.co.z = 14 * u + rad * math.sin(A) - x * math.sin(A) + ext * math.cos(A)
finish('Ammo_Junk', [junk], 40)

# rail slug: tungsten dart in a split sabot with copper contact rails
fins = [box((.0012, .017, .03), (math.cos(a) * .0095, math.sin(a) * .0095, .017), lib('steel', .0003, 9), .0003, rot=(0, 0, a - math.pi / 2)) for a in (math.pi / 4 + i * math.pi / 2 for i in range(4))]
finish('Ammo_Rail', [lathe(mm([(0, 0), (6, 0), (6.5, 1), (6.5, 20), (5, 26), (5, 120), (4, 140), (0, 176)]), lib('gunmetal', .0006, 15), 48), fins,
                     [box((.010, .024, .062), (sx * .0105, 0, .066), lib('steel', .0006, 15), .0012) for sx in (-1, 1)],
                     [box((.003, .012, .05), (sx * .0165, 0, .066), lib('copper', .0004, 18), .0006) for sx in (-1, 1)],
                     [tube(.0172, .006, .0045, (0, 0, z), lib('hazard', .0005, 18), bevel=.0005) for z in (.038, .094)]], 34)

order = ['Ammo_9mm', 'Ammo_12ga', 'Ammo_556', 'Ammo_762', 'Ammo_50', 'Ammo_40mm', 'Ammo_Junk', 'Ammo_Rail']; x = 0; objs = [bpy.data.objects[n] for n in order]
for o in objs:
    lo, hi = min(v.co.x for v in o.data.vertices), max(v.co.x for v in o.data.vertices); o.location.x = x - lo; x += hi - lo + .014
if '--norender' not in sys.argv:
    render(objs, 'ammo_lineup.jpg', yaw=-10, pitch=10, samples=96)
    render(objs, 'ammo_close.jpg', yaw=-22, pitch=20, focus=(objs[2].location.x, 0, .032), focus_radius=.045, samples=96)
if '--final' in sys.argv:
    for o in objs: o.location = (0, 0, 0); bake(o, 1024); export(o)
