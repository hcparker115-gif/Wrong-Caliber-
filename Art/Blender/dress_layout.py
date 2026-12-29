"""Author and audit the Depot 9 layout in Unreal centimetres. Only write a passing set."""
from pathlib import Path
import json, math, re, sys
from math import sin,cos,radians,hypot
here=Path(__file__).resolve().parent
root=here.parents[1]
file=root/'Content/Data/dressing.json'
book=json.loads((here/'dress_inventory.json').read_text())
game=root/'Source/WrongCaliber/Game'
h=(game/'WCYard.h').read_text()
yard=(game/'WCYard.cpp').read_text()
sc=(game/'WCScenery.cpp').read_text()
pile=(game/'WCPile.h').read_text()
def pos(name):
    return tuple(map(int,re.search(name+r'Pos\(\) \{ return FVector\((-?\d+), (-?\d+),',h).groups()))
# Verify the source anchors used for these conservative proxy volumes.
assert (pos('Pile'),pos('Crane'),pos('Hopper'),pos('Scrap'))==((-4260,500),(-3340,1370),(-3031,727),(-2150,-720))
assert 'Radius = 1120' in pile
for t in ['FVector(-1500, 1080 - 360 * int(R)', 'FVector(-285, 1080 - 360 * int(R)']:assert t in h
for t in ['FeedStart = -1354, FeedLength = 1000','At(-2150, 0, 0)','FVector(-2877 + 200 * i, 727','FVector(-2150, -226 - 200 * i','FVector(-2150, 600 - 200 * i','FVector(-2277, 727','From(-2033, 123 - 46.5 * r','FVector(-1880,','FVector(-1730,','FVector(-1650, B.Y - 78','FVector(-1628, B.Y - 78','FVector(-1590, B.Y - 70','FVector(-1530, B.Y - 40','FVector(-20, -72','FVector(48, -48']:assert t in yard,t
for t in ['{-1400.f, 200.f, 1400.f}','FVector(-350, Y, 76)','FVector(-96, 0, 153)','"Shed"), -950, -1960, 90','"Terminal"), -1960, -420, 200','-2650, -1700','-2650, 1750','X = -5150; X < -700; X += 640','S < 0 && X > -1700','S * 2330','-5380, Y, 90']:assert t in sc,t
items=[]
flat={'Paint','Spill','Drain','Brass','Coil','Cone','Sweep','Cans','Broken'}
def place(k,x,y,yaw=0,scale=1,z=None):
    if z is None:z={'Paint':.31,'Spill':.24,'Coil':.08}.get(k,0)
    items.append(dict(mesh=k if k in ('Barrel','Pallet') else 'Dress_'+k,x=x,y=y,z=z,yaw=yaw,scale=scale,collide=k not in flat))
# Unattended tea on the office side, steps between staff notices and repairs.
place('Board',-941,-1743,90)
place('Tea',-773,-1729,88)
place('Chair',-810,-1615,131)
place('Sweep',-655,-1724,117)
place('Bin',-654,-1638,116)
place('Drain',-892,-1548,90)
place('Spill',-720,-1542,3,.66)
place('Sign',-1268,-1524,91)
place('Cone',-1219,-1452,13)
place('Paint',-1001,-1409,0,.90)
# Tool return and charging station along the blind side of the shed.
place('Bench',-1385,-1784,87)
place('Chest',-1546,-1781,79)
place('Cans',-1367,-1605,79)
place('Bin',-1586,-1654,68)
place('Drain',-1320,-1681,82,.82)
place('Spill',-1500,-1620,12,.47)
place('Coil',-1450,-1678,27,.93)
place('Generator',-1722,-1789,68)
place('Barrel',-1611,-1894,56)
place('Barrel',-1676,-1939,16)
place('Crates',-1375,-1968,87)
place('Broken',-1516,-1943,98)
place('Tarp',-1851,-2004,-7)
place('Cans',-1720,-2044,96)
place('Cone',-1816,-1634,-14)
place('Spill',-1613,-1433,-27,.51)
# Receiving lane. Jack parked in front of the empty returns. Spill trail points back to scrap.
place('Jack',-1974,-1548,-8)
place('Crates',-1975,-1762,84)
place('Tarp',-2145,-1768,8)
place('Pallet',-2086,-1995,-3)
place('Broken',-2086,-1995,87,1,14.66)
place('Barrel',-2233,-1920,53)
place('Barrel',-2306,-1944,-35)
place('Barrel',-2281,-1868,32)
place('Cans',-2306,-1755,76)
place('Paint',-2117,-1377,1,.98)
place('Cone',-2110,-1572,7)
place('Cone',-2256,-1519,-7)
place('Drain',-2326,-1411,-9)
place('Spill',-2258,-1321,-28,.56)
place('Sign',-2393,-1127,123)
place('Brass',-2180,-1004,18)
place('Broken',-2392,-1001,25)
place('Sweep',-2316,-1083,72)
place('Cone',-2267,-1136,11)
place('Spill',-2060,-1119,-36,.60)
place('Drain',-2500,-920,-3)
# Container return pen west of the work zone and along the edge of the haul route.
place('Pallet',-2515,-1927,6)
place('Cans',-2515,-1927,90,1,14.66)
place('Crates',-2705,-2024,86)
place('Tarp',-2877,-2003,-6)
place('Barrel',-2534,-1729)
place('Cone',-2463,-1656,8)
place('Paint',-2657,-1353,6)
place('Spill',-2928,-1414,36,.80)
place('Drain',-2780,-1142,3)
place('Cone',-3028,-1226,12)
place('Broken',-3143,-1430,108)
place('Pallet',-3149,-1615,15)
place('Crates',-3307,-1702,93)
place('Tarp',-3459,-1700,-2)
place('Paint',-2708,-977,86,.83)
place('Spill',-2912,-775,18,.58)
# Lighter perimeter markers at the far ends of the long aisles.
place('Paint',-1644,1451,1,.89)
place('Drain',-1918,1410,-2)
place('Cone',-1920,1538,17)
place('Barrel',-2119,1680)
place('Pallet',-2214,1835,7)
place('Spill',-2050,1531,30,.55)
place('Paint',-950,1460,0,.85)
place('Cone',-982,1656,11)
place('Drain',-758,1630,-5,.82)
# Off the ramp shoulder, sheltered by the east shed wall.
place('Tarp',-524,-1970,4)
place('Crates',-378,-1961,108)
place('Barrel',-448,-1810,50)
place('Cone',-498,-1681,6)
place('Cans',-548,-1769,116)
place('Spill',-362,-1690,-35,.61)
place('Drain',-512,-2120,91)

def rect(x0,y0,x1,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def obb(x,y,w,d,a=0):
    c=cos(radians(a));s=sin(radians(a))
    return [(x+c*i-s*j,y+s*i+c*j) for i,j in rect(-w/2,-d/2,w/2,d/2)]
def disjoint(a,b):
    for shape in (a,b):
        for (x,y),(u,v) in zip(shape,shape[1:]+shape[:1]):
            dx,dy=y-v,u-x
            p=[i*dx+j*dy for i,j in a];q=[i*dx+j*dy for i,j in b]
            if max(p)<min(q) or max(q)<min(p):return True
    return False
def segdist(p,a,b):
    x,y=p;u,v=a;dx,dy=b[0]-u,b[1]-v
    t=max(0,min(1,((x-u)*dx+(y-v)*dy)/max(dx*dx+dy*dy,1e-9)))
    return hypot(x-u-t*dx,y-v-t*dy)
def dist(a,b):
    if not disjoint(a,b):return 0
    return min(segdist(p,u,v) for A,B in [(a,b),(b,a)] for p in A for u,v in zip(B,B[1:]+B[:1]))
zones=[]
def reserve(name,shape,margin=120):zones.append((name,shape,margin))
def disc(name,x,y,r):
    # Circumscribed 64-gon
    r=r/math.cos(math.pi/64)
    reserve(name,[(x+r*cos(i*math.tau/64),y+r*sin(i*math.tau/64)) for i in range(64)])
disc('pile',-4260,500,1120*1.12)
disc('crane',-3340,1370,920)
reserve('hopper',obb(-3031,727,340,325))
reserve('feed line',rect(-2900,544,-2080,799))
reserve('sorter + reject belts',rect(-2330,-641,-1970,655))
reserve('scrap',rect(-2201,-823,-2071,-689))
reserve('start',obb(-2700,-320,80,80))
reserve('pile to start',rect(-3310,-400,-2650,50))
reserve('start to line',rect(-2750,-380,-2320,560))
reserve('scrap approach',rect(-2680,-727,-2170,-408))
reserve('sorter to bays',rect(-2130,-642,-1510,751))
reserve('full bay row, both aisles and gaps',rect(-1760,-1210,-1260,1210))
reserve('rack row and gaps',rect(-421,-1160,-36,1160))
reserve('walkway',rect(-160,-2400,20,2400))
for y in [-1400,200,1400]:reserve('ramp',rect(-545,y-61,-154,y+61))
for r in range(7):
    y=1080-360*r
    reserve('belt',rect(-1359,y-59,-348,y+59))
    reserve('bay cross-aisles',rect(-1360,y-129,-415,y+129))
    # Cubic Hermite hose control polygon plus conservative lateral envelope.
    a=123-46.5*r;points=[(-2033,a),(-1987,a),(-1880,.65*a+.35*y),(-1730,.14*a+.86*(y-78)),(-1650,y-78),(-1628,y-78),(-1590,y-70),(-1530,y-40)]
    for (i,j),(u,v) in zip(points,points[1:]):reserve('hose',rect(i-20,min(j,v)-27,u+20,max(j,v)+27))
for y in [-1700,1750]:reserve('mast',obb(-2650,y,108,209),1)
reserve('terminal',obb(-1960,-420,85,68,200),120)
reserve('shed',rect(-1268,-2140,-649,-1778),1)
reserve('stairs',rect(-1194,-1808,-1033,-1614),1)
reserve('door approach',rect(-1188,-1615,-1040,-1490),1)
for line in sc.splitlines():
    if 'for (const FVector2D& B :' in line:
        for x,y in re.findall(r'FVector2D\((-?\d+), (-?\d+)\)',line):
            x=int(x);y=int(y)
            if 'Pallet' in line:reserve('old pallet',obb(x,y,121,82,y),1)
            else:reserve('old drum',obb(x,y,60,60),1)
for x in range(-5150,-700,640):
    for d in [-1,1]:
        if d<0 and x>-1700:continue
        reserve('container',obb(x+5,d*2330,613,250),1)
for y in range(-2100,2200,640):reserve('west container',obb(-5380,y+5,250,613),1)
def transform(it):
    k=it['mesh'].removeprefix('Dress_');x,y,z,a,s=[it[v] for v in ('x','y','z','yaw','scale')]
    mn,mx={'Barrel':([-30,-30,0],[30,30,88]),'Pallet':([-60.1,-40.6,0],[60.1,40,14.66])}.get(k,book.get(k,{}).get('bounds'))
    c=cos(radians(a))*s;d=sin(radians(a))*s
    return [(x+c*i+d*j,y+d*i-c*j) for i,j in rect(*mn[:2],*mx[:2])],z+s*mn[2],z+s*mx[2]
def audit(ls):
    assert 60<=len(ls)<=120
    assert {a['mesh'] for a in ls}=={'Dress_'+k for k in book}|{'Barrel','Pallet'}
    boxes=[];errors=[];minimum=(1e5,'')
    for index,item in enumerate(ls):
        name=str(index+1)+' '+item['mesh']+str((item['x'],item['y']))
        shape,lo,hi=transform(item)
        assert all(-5480<x<0 and -2440<y<2440 for x,y in shape)
        assert lo>=-.01 and item['scale']>0
        if item['mesh'] in ('Dress_Spill','Dress_Paint'):assert .2<=lo<=hi<=.4 and not item['collide']
        if item['mesh']=='Dress_Brass':assert hypot(item['x']+2150,item['y']+720)<320
        for group,poly,margin in zones:
            gap=dist(shape,poly)
            if margin>=120:minimum=min(minimum,(gap,name+' vs '+group))
            if gap<margin:errors.append(f'{name} vs {group} gap {gap:.1f} / {margin}')
        for other,bb,z1,z2 in boxes:
            if hi<=z1+.001 or lo>=z2-.001:continue
            if not disjoint(shape,bb):errors.append(name+' vs '+other)
        if lo>1:assert any(abs(lo-z2)<.01 and 'Pallet' in other and not disjoint(shape,bb) for other,bb,z1,z2 in boxes)
        boxes.append((name,shape,lo,hi))
    print(len(ls),'placements,',len(zones),'reservations, minimum gameplay clearance',minimum)
    for err in errors:print(err)
    return not errors
if __name__=='__main__':
    if '--check' in sys.argv:
        saved=json.loads(file.read_text())['items'];assert saved==items and audit(saved)
    elif audit(items):
        file.write_text('{"items":[\n'+',\n'.join('  '+json.dumps(it,separators=(',',':')) for it in items)+'\n]}\n')
    else:sys.exit(1)

