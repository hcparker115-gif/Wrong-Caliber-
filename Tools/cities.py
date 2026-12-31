# Three towns, written down as pieces. Makes Content/Data/cities.txt for the game, and a plan of each in Saved/Shots2 to look at.
# Local centimetres: the road is on the -Y side, the gate is on that edge. Every piece is one mesh with the boxes its maker measured.
import json, math, sys
from collections import deque
KIT = {}
for c in ('C1', 'C2', 'C3', 'CX'):
    for n, x in json.load(open(f'Art/ExportCities/{c}.json', encoding='utf8')).items(): KIT[n] = x
def rot(x, y, a): a = math.radians(a); return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
class City:
    def __init__(s, key, hx, hy, gate): s.key, s.hx, s.hy, s.gate = key, hx, hy, gate; s.P = []; s.R = []; s.H = []; s.Z = []; s.S = []
    def p(s, n, x, y, yaw=0, z=0): s.P.append((n, x, y, z, yaw)); return s
    def at(s, base, n, lx, ly, dyaw=0):                                  # inside another piece
        _, x, y, z, yaw = base; a, b = rot(lx, ly, yaw); s.p(n, x + a, y + b, yaw + dyaw, z)
    def lane(s, x0, y0, x1, y1, w=450, d=5): s.R.append(((x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0) / 2 + w, abs(y1 - y0) / 2 + w, d))
    def floor(s, x, y, hx, hy, d=0): s.R.append((x, y, hx, hy, d))
    def heap(s, x, y, hx, hy, top): s.H.append((x, y, hx, hy, top))
    def sleep(s, x, y, hx, hy, n): s.Z.append((x, y, hx, hy, n))
    def store(s, x, y, yaw, find): s.S.append((x, y, yaw, find))

def rail():
    c = City('RailYard', 6600, 5200, 0); T0, T1 = -600, 344
    for i in range(10): c.p('C1_Track10', -4500 + i * 1000, T1)
    for i in range(10):
        if i > 1: c.p('C1_Track10', -4500 + i * 1000, T0)
    c.p('C1_Switch', -4000, T0); c.p('C1_Track10', -2500, T0 + 450); c.p('C1_BufferStop', -1830, T0 + 450, 180)
    for x in (-500, 500, 1500, 2500): c.p('C1_Platform10', x, T0 + 472)
    for n, x in (('C1_Boxcar', -700), ('C1_Boxcar', 820), ('C1_FlatWagon', 2335), ('C1_Locomotive', 4030)): c.p(n, x, T0, 0, 18)
    for n, x in (('C1_TankWagon', -4100), ('C1_TankWagon', -2560), ('C1_Boxcar', -1080), ('C1_FlatWagon', 420), ('C1_Boxcar', 1960), ('C1_TankWagon', 3500)): c.p(n, x, T1, 0, 18)
    c.p('C1_BufferStop', 5170, T0, 180); c.p('C1_BufferStop', 5170, T1, 180); c.p('C1_BufferStop', -5170, T1)
    c.p('C1_SignalTower', -3000, -1700); c.p('C1_WaterCrane', 3300, -1080); c.p('C1_WaterTower', -3900, -4100); c.p('C1_Derailed', 2300, -1900, 17)
    # the north side: through the shed, under the gantry, through the hill
    shed = ('C1_EngineShed', -3400, 3000, 0, 0); c.p('C1_EngineShed', -3400, 3000); c.store(-3400, 3440, 0, 0)
    c.p('C1_Gantry', -900, 3000); c.p('C1_Portal', 532.5, 3000)
    for i in range(3): c.p('C1_Underpass10', 1100 + i * 1000, 3000)
    c.p('C1_Portal', 3667.5, 3000); c.store(6000, 3000, 180, 1)
    c.p('C1_Boxcar', 4700, 4150, 8); c.p('Container', 5300, 1950, 90); c.p('Container', -600, 4450, 12); c.p('Container', 200, 4500, -4); c.p('C1_Derailed', -5400, 4300, 70)
    c.p('Container', 3200, -4100, 5); c.p('Container', 4300, -4200, -9); c.p('CarWreck', 1300, -3900, 40); c.p('CarWreck', -1500, -2300, 100); c.p('Bus_Wreck', 5300, -2300, 82); c.p('Shed', -1700, -4300, 0); c.p('LightMast', 700, -2200); c.p('LightMast', -5250, 1900)
    c.lane(0, -5200, 0, -3000); c.lane(-5900, -3000, 5900, -3000); c.lane(-5900, -3000, -5900, 3000, 420); c.lane(5950, -3000, 5950, 900, 420); c.lane(-5900, 3000, -900, 3000); c.lane(-900, 3000, 4400, 3000, 370)
    c.floor(-3400, 3000, 1270, 800); c.floor(-3000, -1700, 330, 280); c.floor(5000, 3000, 1250, 1000, 7); c.lane(-5000, T0 - 330, 5000, T0 - 330, 170, 9)
    for y in (-600, 344): c.floor(0, y, 5000, 170)
    c.floor(1000, -128, 2050, 260); c.floor(-2500, -150, 700, 170)
    # what the tunnel goes under, and what shuts the far yard in
    c.heap(2100, 3900, 1480, 900, 640); c.heap(2100, 2150, 1480, 850, 600); c.heap(5000, 4800, 1700, 420, 430); c.heap(5000, 1430, 1700, 330, 380); c.heap(6500, 3000, 330, 1900, 460)
    # after closing
    for n, x, y, w in (('CX_SandbagWall', -1050, -3750, 0), ('CX_SandbagCorner', 1050, -3650, 90), ('CX_WarningA', 780, -4500, -90), ('CX_Floodlight', -1350, -3900, 60), ('CX_Generator', -1550, -3700, 10), ('CX_Wire', -2500, -3850, 4), ('CX_FieldKitchen', -1250, -4300, -20), ('CX_Cot', 4600, 3620, 0), ('CX_Radio', 4850, 3640, -90), ('CX_Pallets', 3900, 3560, 20), ('CX_Drums', -4700, 1750, 40), ('CX_CableReel', 4000, -1950, 70), ('CX_BrokenCrates', 1500, -1250, 15), ('CX_RubbleA', 1500, -2250, 30), ('CX_Hatchback', -2600, -4300, 65), ('CX_Tarp', -4700, -2250, 5), ('CX_ClosedBags', -2150, -2250, 80), ('CX_WarningD', -450, 2450, 180), ('CX_FilingCabinet', -2450, -2150, 30), ('CX_RubbleC', 4700, -2300, 120)): c.p(n, x, y, w)
    c.sleep(0, -1900, 4500, 500, 26); c.sleep(-3300, 3000, 1000, 300, 14); c.sleep(4800, 3000, 700, 800, 16); c.sleep(0, 1300, 4500, 500, 22); return c

def port():
    c = City('Port', 6600, 5400, 0)
    for i in range(10): c.p('C2_Quay10', -4500 + i * 1000, 450)
    for n, x in (('C2_FreighterStern', -2400), ('C2_FreighterMid', 0), ('C2_FreighterBow', 2400)): c.p(n, x, 1660)
    for x in (-1500, -500, 500, 1500): c.p('C2_Quay10', x, 2890, 180)
    c.p('C2_QuaysideCrane', 2300, -500, 90); c.p('C2_Warehouse', -3500, -2700); c.store(-3500, -2260, 0, 2); c.p('C2_HarbourOffice', 2000, -3650, 90); c.p('C2_Silos', 4900, -3300, 90)
    c.p('C2_Beacon', -1400, 4350); c.store(900, 4800, -90, 3); c.p('C2_StackC', 1750, 3900, 90); c.p('C2_StackB', -1750, 3480, 4)
    for n, x, y, w in (('C2_StackC', -1500, -1250, 3), ('C2_StackB', -2500, -1300, -2), ('C2_StackC', -4700, -1250, 90), ('C2_StackA', -900, -4900, 33), ('C2_StackC', 4300, -1800, 88), ('C2_StackB', 5100, -1750, 93), ('C2_StackA', 3400, -4700, -8), ('C2_ReachStacker', -1500, -4000, 200), ('Shed', 3300, -3500, 180), ('CarWreck', 1100, -4600, 70), ('CarWreck', -4900, -4300, 15), ('Bus_Wreck', -2900, -4600, 95), ('LightMast', -700, -1900, 0), ('LightMast', 3500, -2100, 0)): c.p(n, x, y, w)
    for x in (-4000, -2000, 1300, 3400): c.p('C2_Bollards', x, 570, 0)
    for x in (-3950, 1420): c.p('C2_MooringRope', x, 380, 160)
    c.lane(0, -5400, 0, -500); c.lane(-5900, -500, 5900, -500, 400); c.lane(-5700, -2700, 5700, -2700, 380); c.lane(-5700, -2700, -5700, -500, 380); c.lane(5800, -2700, 5800, -500, 330)
    c.lane(0, -500, 0, 3900, 380); c.floor(-3500, -2700, 1270, 800); c.floor(0, 450, 5000, 235); c.floor(0, 2890, 2000, 235); c.floor(0, 3900, 1900, 950, 7); c.floor(2000, -3650, 440, 530); c.lane(2000, -3300, 2000, -2700, 200)
    # the tide came in, and it was not water
    c.heap(-3000, 1560, 2700, 800, 190); c.heap(3000, 1560, 2700, 800, 210); c.heap(-4300, 2700, 1900, 1100, 260); c.heap(4300, 2700, 1900, 1100, 280); c.heap(-2500, 4200, 420, 1300, 420); c.heap(2700, 4200, 420, 1300, 440); c.heap(0, 5330, 2900, 260, 420)
    for n, x, y, w in (('CX_WarningC', 780, -5000, -90), ('CX_SandbagWall', -800, -3300, 0), ('CX_SandbagWall', -1090, -3270, 8), ('CX_Floodlight', -900, -3500, 70), ('CX_Generator', -1150, -3520, 0), ('CX_Wire', 3000, -4300, 80), ('CX_Pallets', -1900, -2050, 15), ('CX_CableReel', 900, -1600, 30), ('CX_Drums', 700, -1150, 80), ('CX_Tarp', -3400, -1500, 5), ('CX_BrokenCrates', -5200, -1700, 50), ('CX_Hatchback', 5400, -4500, 20), ('CX_Cot', -650, 4700, 90), ('CX_Radio', 1500, 4500, 180), ('CX_FieldKitchen', 1250, 4560, -90), ('CX_ClosedBags', -650, 3350, 10), ('CX_RubbleB', 2300, -1750, 60), ('CX_WarningB', 650, 3150, -90), ('CX_FilingCabinet', 1000, -3750, 60), ('CX_Furniture', 1050, -3300, 80)): c.p(n, x, y, w)
    c.sleep(0, -1300, 5000, 500, 26); c.sleep(-3500, -2700, 1000, 300, 14); c.sleep(0, 3700, 1400, 500, 20); c.sleep(1500, -4300, 3500, 600, 18); return c

def mall():
    c = City('Mall', 5800, 5600, 3000); B = (-1800, -600, 600, 1800)
    for x in B: c.p('C3_Atrium', x, 0)
    c.p('C3_Entrance', 2600, 0); c.p('C3_Entrance', -2600, 0, 180)
    for x, n in zip(B, ('C3_ShopA', 'C3_ShopB', 'C3_ShopC', 'C3_ServiceBay')): c.p(n, x, 1400, -90)
    for x, n in zip(B, ('C3_ShopC', 'C3_ShopA', 'C3_ShopB', 'C3_ShopA')): c.p(n, x, -1400, 90)
    a, b = rot(-101, 0, -90); c.store(1800 + a, 1400 + b, -90, 4)
    for x in (0, 1200):
        for y in (-3400, -4800): c.p('C3_ParkingDeck', x, y)
    c.p('C3_ParkingRamp', -1800, -3400); c.p('C3_Escalator', -1134, -4800)
    c.p('C3_DeliveryDock', -400, 3150); c.store(2900, 3150, 180, 5)
    c.p('C3_Clock', 4800, 2100); c.p('C3_Fountain', 4300, -1000); c.p('C3_FoodCourt', 3600, 800); c.p('C3_Trolleys', 3650, -760, 25); c.p('C3_Trolleys', 3250, 760, -70); c.p('C3_Trolleys', -900, 430, 12); c.p('C3_Trolleys', 1300, -420, 80); c.p('C3_Trolleys', -3500, 800, 45)
    for x, y in ((-3200, -2300), (2350, -2350), (4500, -3800), (-3900, 1500)): c.p('C3_LightMast', x, y)
    for x, y, w in ((-2300, -2520, 88), (-700, -2560, 94), (300, -2540, 268), (1500, -2570, 91), (3900, -2700, 3), (3900, -3300, -6), (4000, -4500, 9), (-3600, -4700, 45), (-2600, -4600, 20)): c.p('CarWreck', x, y, w)
    c.p('CarWreck', 300, -4850, 90, 400); c.p('CarWreck', 1400, -3000, 10, 400); c.p('CarWreck', 1500, -4900, 86, 400); c.p('CarWreck', 500, -4100, 5); c.p('Bus_Wreck', -4900, -1300, 88); c.p('Container', 1700, 4300, 10); c.p('Container', -2200, 4200, -12); c.p('Container', -3000, 2500, 90)
    c.lane(3000, -5600, 3000, 0, 420); c.lane(-5000, 0, 5000, 0, 420); c.floor(0, 0, 2700, 1000); c.lane(-4300, -2050, 4300, -2050, 220, 9); c.lane(-4300, -3400, -4300, 3150, 400); c.lane(-4300, -3400, -3000, -3400, 330); c.lane(-4300, 3150, 2600, 3150, 240); c.floor(1900, 3150, 1000, 850, 7)
    for y in (1400, -1400): c.floor(0, y, 2480, 490)
    c.floor(600, -4100, 1180, 1380, 6); c.lane(1500, -4100, 3000, -4100, 280)
    c.heap(-400, 3950, 1100, 520, 420); c.floor(-400, 3150, 800, 715); c.heap(2000, 4650, 1300, 380, 430); c.heap(1600, 2170, 1600, 170, 330); c.heap(3450, 3150, 280, 1500, 440)
    for n, x, y, w, *z in (('CX_SandbagWall', 2200, -5100, 0), ('CX_SandbagCorner', 3700, -5050, 90), ('CX_WarningD', 3650, -4500, -90), ('CX_Floodlight', 2250, -5300, 60), ('CX_Generator', 3950, -5250, 0), ('CX_CartDown', 750, 620, 40), ('CX_CartDown', -1650, -600, 110), ('CX_Furniture', -600, 640, 80), ('CX_ClosedBags', 1900, 640, 0), ('CX_Cot', -650, -640, 0), ('CX_FieldKitchen', 500, -640, 90), ('CX_CartDown', -2900, -3900, 200), ('CX_Hatchback', 4700, -2900, 14), ('CX_Hatchback', -5100, 700, 80), ('CX_Hatchback', 300, -3000, 90, 400), ('CX_BrokenCrates', -1500, 2750, 20), ('CX_Pallets', 1300, 3700, 5), ('CX_Drums', 1700, 3750, 60), ('CX_Tarp', -5000, 2600, 80), ('CX_RubbleA', 4900, 900, 30), ('CX_Wire', -5200, -4400, 60), ('CX_WarningA', -3650, 2700, 180), ('CX_RubbleC', -3300, 2100, 0)): c.p(n, x, y, w, *z)
    c.sleep(0, 0, 2200, 400, 30); c.sleep(0, -2300, 4000, 300, 22); c.sleep(600, -4100, 900, 1100, 18); c.sleep(1900, 3150, 700, 700, 14); return c

FINDS = 6
def boxes(n): return KIT[n]['boxes'] if n in KIT else None
def write(cs):
    o = ['# made by Tools/cities.py']; used = sorted({q[0] for c in cs for q in c.P if q[0] in KIT} | {f'{k}_{n}' for k in ('C1', 'C2', 'C3') for n in ('StoreOpen', 'StoreClosed')})
    for n in used:
        o.append(f'M {n}')
        for b in boxes(n): o.append('B ' + ' '.join(f'{v:.1f}' for v in (*b['center'], *b['half'], b['pitch'], b['yaw'])))
    for k, c in enumerate(cs):
        o.append(f'C {c.key} {c.hx} {c.hy} {c.gate}')
        for n, x, y, z, w in c.P: o.append(f'P {n} {x:.1f} {y:.1f} {z:.1f} {w:.1f}')
        for x, y, w, f in c.S: o.append(f'S C{k + 1} {x:.1f} {y:.1f} {w:.1f} {f}')
        for q in c.R: o.append('R ' + ' '.join(f'{v:.0f}' for v in q))
        for q in c.H: o.append('H ' + ' '.join(f'{v:.0f}' for v in q))
        for q in c.Z: o.append('Z ' + ' '.join(f'{v:.0f}' for v in q))
    open('Content/Data/cities.txt', 'w', newline='\n').write('\n'.join(o) + '\n'); print(len(o), 'lines')

SIZE = {'Container': (310, 125, 260), 'CarWreck': (230, 100, 150), 'Bus_Wreck': (600, 140, 300), 'Shed': (300, 250, 350), 'LightMast': (40, 40, 1200)}
def solid(c):                                                          # every box in the way of something 2 m high standing on the ground
    out = []
    for n, x, y, z, w in c.P + [(f'C{CS.index(c) + 1}_StoreClosed', s[0], s[1], 0, s[2]) for s in c.S]:
        for b in boxes(n) or [dict(center=(0, 0, SIZE[n][2] / 2), half=(*SIZE[n][:2], SIZE[n][2] / 2), pitch=0, yaw=0, label=n)]:
            top, bot = z + b['center'][2] + b['half'][2], z + b['center'][2] - b['half'][2]; a, d = rot(b['center'][0], b['center'][1], w)
            if b['pitch']: continue
            out.append((x + a, y + d, b['half'][0], b['half'][1], w + b['yaw'], bot, top, n))
    return out
def plan(c, k):
    from PIL import Image, ImageDraw
    S = 10; W, H = int(c.hx * 2 / S), int(c.hy * 2 / S); im = Image.new('RGB', (W, H), (96, 78, 44)); d = ImageDraw.Draw(im)
    def poly(x, y, hx, hy, w, col, o=None): d.polygon([((x + a + c.hx) / S, (c.hy + y + b) / S) for a, b in (rot(sx * hx, sy * hy, w) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)))], fill=col, outline=o)
    for x, y, hx, hy, dp in c.R: poly(x, y, hx, hy, 0, (70, 70, 66))
    for x, y, hx, hy, t in c.H: poly(x, y, hx, hy, 0, (150, 110 + t // 20, 40))
    for x, y, hx, hy, n in c.Z: poly(x, y, hx, hy, 0, None, (90, 160, 90))
    B = solid(c)
    for x, y, hx, hy, w, b0, t, n in sorted(B, key=lambda q: q[6]):
        if t < 25: poly(x, y, hx, hy, w, (90, 90, 88))
        elif b0 > 200: poly(x, y, hx, hy, w, None, (110, 130, 150))
        elif t > 55: poly(x, y, hx, hy, w, (190, 190, 200) if b0 < 200 else None, (20, 20, 20))
        else: poly(x, y, hx, hy, w, (140, 140, 130))
    # can the truck get everywhere it should? grid of 40 cm, a truck 2.2 m wide
    G = 40; NX, NY = int(c.hx * 2 / G), int(c.hy * 2 / G); bad = bytearray(NX * NY)
    for x, y, hx, hy, w, b0, t, n in B:
        if t < 56 or b0 > 210: continue
        r = math.hypot(hx, hy) + 130
        for j in range(max(0, int((y - r + c.hy) / G)), min(NY, int((y + r + c.hy) / G) + 1)):
            for i in range(max(0, int((x - r + c.hx) / G)), min(NX, int((x + r + c.hx) / G) + 1)):
                a, b = rot(i * G - c.hx - x, j * G - c.hy - y, -w)
                if abs(a) < hx + 115 and abs(b) < hy + 115: bad[j * NX + i] = 1
    for x, y, hx, hy, t in c.H:
        for j in range(max(0, int((y - hy + c.hy) / G)), min(NY, int((y + hy + c.hy) / G) + 1)):
            for i in range(max(0, int((x - hx + c.hx) / G)), min(NX, int((x + hx + c.hx) / G) + 1)): X, Y = i * G - c.hx, j * G - c.hy; bad[j * NX + i] |= t > 300 and not any(abs(X - q[0]) < q[2] and abs(Y - q[1]) < q[3] for q in c.R)
    s = (int((c.gate + c.hx) / G), 2); seen = {s}; q = deque([s])
    while q:
        i, j = q.popleft()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < NX and 0 <= b < NY and (a, b) not in seen and not bad[b * NX + a]: seen.add((a, b)); q.append((a, b))
    for i, j in seen: x, y = i * G / S, j * G / S; d.point((x, y), (120, 220, 140)); d.point((x + 1, y), (120, 220, 140))
    for x, y, w, f in c.S:
        a, b = rot(520, 0, w); g = (int((x + a + c.hx) / G), int((y + b + c.hy) / G)); near = min((abs(g[0] - i) + abs(g[1] - j) for i, j in seen), default=999) * G; d.ellipse([(x + c.hx) / S - 9, (y + c.hy) / S - 9, (x + c.hx) / S + 9, (y + c.hy) / S + 9], fill=(230, 60, 40)); print(c.key, 'store', f, 'truck gets within', near, 'cm of its door')
    # pieces standing in each other
    def cor(b, g=0): return [(b[0] + u, b[1] + v) for u, v in (rot(sx * (b[2] + g), sy * (b[3] + g), b[4]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)))]
    def hit(p, q):
        for A in (p, q):
            for i in (0, 1):
                e = (A[i + 1][0] - A[i][0], A[i + 1][1] - A[i][1]); a = [e[0] * u + e[1] * v for u, v in p]; b = [e[0] * u + e[1] * v for u, v in q]
                if max(a) <= min(b) or max(b) <= min(a): return False
        return True
    for b in B:
        if not b[7].startswith('CX_') or b[5] > 300: continue
        for q in B:
            if q[7] != b[7] and q[6] > b[5] + 12 and q[5] < b[6] - 5 and hit(cor(b), cor(q)): print('  IN', b[7], round(b[0]), round(b[1]), q[7], round(q[0]), round(q[1]))
        for q in c.R:
            if q[4] > 0 and hit(cor(b), cor((q[0], q[1], q[2] - 130, q[3] - 130, 0))): print('  LANE', b[7], round(b[0]), round(b[1]), [round(v) for v in q])
        for q in c.H:
            if abs(b[0] - q[0]) < q[2] - 60 and abs(b[1] - q[1]) < q[3] - 60 and not any(abs(b[0] - r[0]) < r[2] and abs(b[1] - r[1]) < r[3] for r in c.R): print('  BURIED', b[7], round(b[0]), round(b[1]))
    im.save(f'Saved/Shots2/plan_{k}.png'); print(c.key, len(c.P), 'pieces', len(B), 'boxes', sum(KIT[q[0]]['tris'][0] for q in c.P if q[0] in KIT), 'tris near')
CS = [rail(), port(), mall()]
if __name__ == '__main__':
    write(CS)
    for k, c in enumerate(CS): plan(c, k)
