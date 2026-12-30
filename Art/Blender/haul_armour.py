"""Optional Strongbox fittings. Existing Cab, Bed and stationary Hub sockets.
Use parent-space cm here. Only WheelShield repeats per axle side."""
import haul_parts as kit
from haul_parts import start,box,beam,rod,panel,cyl,nut,rim,rail,G,S,D,H,F,P,B,A,sides,rot
names=['CabMantlet','WheelShield','BedFort']
def make():
    start('CabMantlet','Cab',(100,0,79),'Wraparound armour with a protected side sight slot',6000,2048)
    # The clear central sight line spans the whole windscreen. Door sweep ends below the returns.
    for s in sides:
        y=s*86
        panel(G,[(44,149),(54,141),(149,141),(165,147),(159,155),(50,155)],y,4)
        panel(G,[(44,176),(51,170),(156,170),(169,181),(149,197),(57,197),(44,188)],y,4)
        panel(G,[(44,149),(52,144),(78,147),(88,159),(84,175),(50,186),(44,179)],y+s*.43,4)
        panel(S,[(124,152),(135,145),(166,145),(167,181),(144,188),(119,175)],y,4.8)
        panel(D,[(53,155),(67,155),(79,164),(75,179),(53,184)],s*89,2)
        for z in (160,166,172):box(P,(63,s*90.5,z),(15,2,1.9),.45)
        # Folded visor rail, seam and rub strip, trimmed away from the opening door.
        beam(D,(48,y,188),(57,y,197),6,3)
        beam(D,(57,y,197),(149,y,197),6,3)
        beam(D,(149,y,197),(168,y,181),6,3)
        box(P,(102,s*86,170),(43,6,2),.5)
        box(D,(103,s*86,154),(45,6,2),.5)
        for x in (55,82,113,145):
            for z in (147,186):nut((x,s*88.6,z),'Y',1.27,H,True)
        for x in (69,116):
            box(F,(x,s*80.5,193),(7,9.8,4),.6)
            box(S,(x,s*89,186),(8,3.2,18),.5)
            for z in (181,191):nut((x,s*91,z),'Y',1.04)
        panel(G,[(157,143),(169,143),(178,149),(169,176),(154,177)],s*77,11)
        for z in (153,163):nut((169-(z-153)*.55,82.7*s,z),'Y',1.42)
    # Deep brow and pitched chin in front of all three cabs.
    beam(G,(155,0,197),(178,0,177),169,4)
    beam(D,(177,0,178),(180,0,173),170,3)
    for s in sides:
        beam(S,(166,70*s,136),(171,70*s,146),28,4)
        box(F,(171,70*s,146),(5,28,2.5),.8)
    for y in (-75,-57,-31,0,31,57,75):
        nut((168,y,189),'Z',1.43,H,True)
        if abs(y)>56:nut((170,y,140),'X',1.31,H)
    for y in (-41,41):box(D,(166,y,190),(33,3,1.8),.5,rot('Y',41))
    start('WheelShield','Hub',(0,0,0),'One fixed wheel skirt per hub, over tyres or tracks',6000,1024)
    # Stand dead on the socket while the wheel turns independently inside.
    outline=[(-46,5),(-39,-8),(37,-8),(46,3),(46,26),(32,43),(-32,43),(-46,28)]
    panel(G,outline,23.6,3.6)
    panel(S,[(-38,5),(-30,-2),(29,-2),(38,6),(38,21),(27,33),(-28,33),(-38,23)],25.8,1.6)
    for s in sides:
        beam(F,(s*45,24,26),(s*32,24,42),5,3)
        box(F,(s*19,20.6,39),(9,3.9,4),.7)
        box(D,(s*29,27,18),(6,2,35),.6,rot('Y',s*6))
        for z in (5,26,37):nut((s*(29 if z<30 else 24),28,z),'Y',1.2,H,True)
    box(D,(0,24,42),(65,5,3),1)
    box(P,(0,24,-7),(75,4,2),.4)
    cyl(F,(0,27,10),12,2,'Y',16)
    rim(P,(0,28.5,10),11.5,9,1.4,'Y',16)
    cyl(G,(0,29,10),8.8,2.1,'Y',16)
    for x,z in ((-6,10),(0,16),(6,10),(0,4)):nut((x,30,z),'Y',1.02)
    for x in (-17,17):box('safety',(x,27.2,27),(9,1.7,2.5),.3)
    start('BedFort','Bed',(-176,0,88),'Tall folded blast walls carried by the tipping bed',6000,2048,'UE pitch 0 to +38° with bed')
    for s in sides:
        y=89*s
        panel(G,[(-185,107),(-175,96),(-60,96),(-48,108),(-48,164),(-59,180),(-174,180),(-185,167)],y,4)
        for x in (-171,-116,-61):
            box(D,(x,89*s,136),(7,8,78),1.5,bevel=.38)
            for z in (104,168):nut((x,94*s,z),'Y',1.6,H,True)
        for x in (-143.5,-88.5):
            panel(S,[(x-21,114),(x-14,105),(x+15,105),(x+21,113),(x+21,157),(x+13,170),(x-14,170),(x-21,160)],92*s,2)
            for a in sides:
                for z in (113,160):nut((x+a*13,93.7*s,z),'Y',1.26,P)
            box(D,(x,94*s,131),(29,2,5),.5)
            box(P,(x,95*s,134),(31,3,2),.4)
        for x in (-159,-76):
            box(F,(x,83.6*s,93),(10,11,6),1)
            box(D,(x,89*s,99),(9,6,13),1)
            nut((x,92*s,98),'Y',1.4)
        box(D,(-116,89*s,179),(119,6,5),1)
        box(P,(-116,89*s,181.7),(116,5,1.3),.4)
        for x in (-145,-87):rail(P,[(x-5,89*s,182),(x-5,89*s,187),(x+5,89*s,187),(x+5,89*s,182)],1.16)
    box(G,(-188,0,136),(4,175,62),1.3,bevel=.35)
    for y in (-82,-45,0,45,82):
        box(F,(-191,y,136),(3,6,62),.5)
        for z in (111,160):nut((-193,y,z),'X',1.32,H,True)
    box(D,(-188,0,167),(5,176,4),.8)
    for y in (-58,58):box('stripe',(-191.5,y,119),(1.4,40,8))

def deliver(reg,stage,folder,dest,publish):
    import json,struct,shutil
    from pathlib import Path
    hits=json.loads((stage/'contacts.json').read_text())
    ramp=json.loads((stage/'ramp.json').read_text())
    assert hits['probes']>116743
    assert set(hits['pairs'])<={'Auto_762 / Auto_Yoke','Auto_Base / Auto_Yoke','Auto_Base / GunRing','Cab_Deck / Cab_Deck_Glass','Cab_Plate / Cab_Plate_Glass'},hits['pairs'].keys()
    for d in ramp.values():assert min(d['260_supported']+d['580_supported'])>0
    rows={}
    for key in names:
        spec=reg[key];n=spec.name;root=stage/n
        info=json.loads((stage/(n+'.json')).read_text())
        assert info['tris']<=spec.limit and len(info['material'])==len(info['uv'])==1
        assert len(list(root.iterdir()))==6
        for t in ['BaseColor','Normal','Roughness','Metallic','Paint']:
            f=root/f'T_{n}_{t}.png'
            with open(f,'rb') as fd:header=fd.read(33)
            assert struct.unpack('>II',header[16:24])==(spec.size,spec.size) and header[24]==8
            if t=='Paint':assert header[25]==2
        x,y,z=spec.origin
        rows[n]=dict(socket=spec.socket,ue_cm=[x,-y or 0,z] if key!='WheelShield' else 'Axles',rotation=[0,0,0] if key!='WheelShield' else 'L 0, R yaw 180',motion=spec.motion,triangles=info['tris'],size=spec.size,bounds_blender_cm=info['bounds'],bytes=sum(f.stat().st_size for f in root.iterdir()))
    (folder/'armour.json').write_text(json.dumps(dict(parts=rows,contacts=hits,ramp=ramp),indent=2))
    print('ARMOUR VERIFIED',hits['probes'],sum(r['bytes'] for r in rows.values()),flush=True)
    if publish:
        assert all(not (dest/n).exists() for n in rows),'Refusing to replace an existing export.'
        for n in rows:
            shutil.copytree(stage/n,dest/n)
            for t in (stage/n).iterdir():assert t.read_bytes()==(dest/n/t.name).read_bytes()

