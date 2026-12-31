from match_common import *
from belt_spec import *
def show(i):
    w.EXPORT=str(stage);m=None
    sc=bpy.context.scene;sc.render.engine='CYCLES'
    sc.cycles.samples=3;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
    sc.render.resolution_x=1380;sc.render.resolution_y=840;sc.render.resolution_percentage=100
    sc.world=bpy.data.worlds.new('Overcast');sc.world.color=(.86,.94,1.05)
    def put(name,x=0,y=0,z=0,yaw=0):
        nonlocal m
        o=load(f'{i}_'+name,stage)
        o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
        if not m:
            tag=f'{i}_Trim';io.apply_maps(o,tag);m=o.data.materials[0]
            nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
            em=nt.nodes.new('ShaderNodeTexImage');em.image=bpy.data.images.load(str(stage/tag/f'T_{tag}_Emissive.png'))
            bs.inputs['Emission Color'].default_value=(1,.64,.24,1)
            nt.links.new(em.outputs[0],bs.inputs['Emission Strength'])
        o.data.materials.clear();o.data.materials.append(m)
        o.location=(x,y,z);o.rotation_euler.z=math.radians(yaw)
    close='inside' in args
    if i=='CX':
        if close:
            for name,x,y,a in [('Generator',.4,-.83,0),('Radio',.04,.38,-14),('Cot',-1,1.47,90),('WarningB',-1.06,-.25,-16),('SandbagCorner',-1.67,-2,0),('Pallets',-2,.13,0),('CableReel',-2.8,1.71,0),('FieldKitchen',-.9,-2.9,0),('Drums',-3.25,-1.26,0),('RubbleA',-3.8,0,0)]:put(name,x,y,0,a)
            view=(3.18,-1.86,1.56);target=(-.24,-.04,.64);scale=32
        else:
            rows=['Wire SandbagWall SandbagCorner Boards HangingCable CeilingFall','Hatchback Furniture BrokenCrates Drums Pallets FilingCabinet','Tarp ClosedBags CableReel FieldKitchen Cot CartDown','WarningA WarningB WarningC WarningD TornBanner Floodlight','RubbleA RubbleB RubbleC Radio Generator']
            for j,row in enumerate(rows):
                for a,name in enumerate(row.split()):put(name,(j-2)*3.8,(a-2.5)*3.6,2.35 if name in ('HangingCable','CeilingFall','TornBanner') else 0,-22)
            view=(23,-7,24);target=(0,0,.3);scale=34
    else:view,target,scale=place(i,put,close)
    bpy.ops.mesh.primitive_plane_add(size=800,location=(0,0,-.014))
    ground=bpy.data.materials.new('Apron');ground.diffuse_color=(.13,.126,.116,1);bpy.context.object.data.materials.append(ground)
    bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.data.energy=2.7;sun.data.color=(1,.89,.76);sun.data.angle=.17
    sun.rotation_euler=V((-.53,.34,-.88)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add();cam=sc.camera=bpy.context.object
    cam.location=V(view) if close else V(target)+V(view)*3
    cam.rotation_euler=(V(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.clip_end=2000
    if close:cam.data.lens=scale;sc.cycles.samples=5
    else:cam.data.type='ORTHO';cam.data.ortho_scale=scale
    sc.render.filepath=str(art/'Concepts'/'Cities'/(i+('_eye' if close else '_built')+'.png'))
    bpy.ops.render.render(write_still=True)
def place(i,put,close):
    return globals()[{'C4':'air','C5':'dep','C6':'hyd','OP':'home'}[i]](put,close)

def air(put,close):
    for j,name in enumerate(['Tail','Cabin','Nose']):put('Airliner'+name,12*(j-1),0)
    for j in [-1,0,1]:put('Terminal',12*j,30)
    put('Hangar',-38,1);put('ControlTower',-30,32);put('JetBridge',15,17,0,90)
    put('Radar',21,34);put('RunwaySign',20,-13);put('BaggageTrain',13,-12,0,25);put('FuelTruck',-14,-12,0,27);put('PropPlane',29,3,0,-58)
    if close:
        put('EdgeLights',23,-6,0,90)
        return (22,-10,1.64),(10.15,0,2.26),28
    return (33,-64,34),(-8,10,18),128
def dep(put,close):
    if close:
        put('WarheadTrolley',1.45,-.87,0,8);put('IssuesOffice',-5.72,2.9,0,0)
        for j in range(3):put('Rack',-4+j*6,-4)
        put('UpgradeCrate',.35,1.82)
        bpy.ops.object.light_add(type='AREA',location=(1,1,5.3))
        q=bpy.context.object.data;q.energy=860;q.size=5
        return (5.9,2.2,1.61),(-.92,-.55,1.37),32
    put('Bunker',-10);put('BlastEntrance',3.65);put('Tunnel10',-27.15);put('BlastEntrance',-33.65,0,0,180)
    for x in (-17,-10,-3):put('Rack',x,8)
    put('GuardTower',5,13);put('Gatehouse',17,3.09);put('LoadingGantry',10,-13)
    put('ScoutWreck',16,-9,0,-24);put('IssuesOffice',14,14)
    for y in (-17,-7,12,22):put('Fence10',24,y,0,90)
    return (62,-27,30),(-2,1,5),72
def hyd(put,close):
    if close:
        for j in (-1,0,1):
            put('TurbineHall',16*j);put('Turbine',16*j,-5)
        put('HallEnd',24);put('HallEnd',-24)
        put('ControlRoom',13.5,8.8,0,180)
        put('StoreOpen',-11,10)
        bpy.ops.object.light_add(type='AREA',location=(-2,0,11.6))
        q=bpy.context.object.data;q.energy=5450;q.size=12
        bpy.ops.object.light_add(type='AREA',location=(6.5,-.5,5.9))
        q=bpy.context.object.data;q.energy=2200;q.size=5;q.color=(1,.85,.67)
        return (9.8,.25,1.67),(-.95,-2.08,3.69),25
    for x in (-40,-20,0,20,40):
        put('Wall20' if x else 'Spillway',x,0)
        put('Crest20',x,0,40)
    for j in (-1,0,1):put('TurbineHall',-18+16*j,-39);put('Turbine',-18+16*j,-44)
    put('HallEnd',6,-39);put('HallEnd',-42,-39)
    for j in [0,1,2]:
        put('Penstock10',16,-21-j*10,0,90);put('Penstock10',25,-21-j*10,0,90)
        put('Transformer',39,-23-j*12);put('Switchyard',45,-23-j*12)
    return (45,-93,48),(0,-18,18),144
def home(put,close):
    if close:
        put('ContainerHome',-3.4,0);put('SortingTable',.87,-.85);put('Vegetables',-.24,1.16)
        put('Stove',-.36,-2,0,23);put('Stall',-1,4);put('Laundry',-3,-4.3)
        bpy.ops.object.light_add(type='AREA',location=(-.1,-.5,2.75))
        q=bpy.context.object.data;q.energy=202;q.size=3;q.color=(1,.81,.6)
        bpy.ops.object.light_add(type='POINT',location=(-4,0,1.81))
        q=bpy.context.object.data;q.energy=63;q.color=(1,.65,.35)
        return (3.84,-1.79,1.59),(-.1,-.58,1.04),32
    put('ContainerHome',-4,-5);put('TowerHome',-9,4);put('BusHome',5,9,0,-38)
    put('Windmill',-10,-6);put('Vanes',-8.53,-6,10.7)
    put('RadioMast',-5,10);put('Stall',5,-5);put('BellGate',10,0)
    put('ScrapFence',10,5,0,90);put('ScrapFence',10,-5,0,90)
    put('Signboard',10.4,4);put('Laundry',2,-10);put('Vegetables',1,-5);put('Kennel',-1,7)
    put('SortingTable',-.5,2);put('Stove',-2,1)
    return (40,-16,20),(0,0,6.2),45
