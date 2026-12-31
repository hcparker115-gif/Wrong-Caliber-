from match_common import *
from industry_spec import *
def show(i):
    w.EXPORT=str(stage);m=None
    sc=bpy.context.scene;sc.render.engine='CYCLES'
    sc.cycles.samples=4;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
    sc.render.resolution_x=1728;sc.render.resolution_y=1050;sc.render.resolution_percentage=100
    sc.world=bpy.data.worlds.new('Overcast');sc.world.color=(.86,.94,1.05)
    def put(name,x=0,y=0,z=0,yaw=0):
        nonlocal m
        o=load(f'C{i}_'+name,stage)
        o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
        if not m:
            tag=f'C{i}_Trim';io.apply_maps(o,tag);m=o.data.materials[0]
            nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
            em=nt.nodes.new('ShaderNodeTexImage');em.image=bpy.data.images.load(str(stage/tag/f'T_{tag}_Emissive.png'))
            bs.inputs['Emission Color'].default_value=(1,.64,.24,1)
            nt.links.new(em.outputs[0],bs.inputs['Emission Strength'])
        o.data.materials.clear();o.data.materials.append(m)
        o.location=(x,y,z);o.rotation_euler.z=math.radians(yaw)
    if i==1:
        put('EngineShed',-5,8);put('Locomotive',4,-4,.18);put('Boxcar',-12.2,-4,.18)
        put('WaterCrane',-6,-7);put('Platform10',-3,-10);put('SignalTower',-22,-11)
        put('TankWagon',5,-14,.18);put('FlatWagon',-10,-14,.18)
        for j in range(-3,3):
            for y in (-4,-14):put('Track10',j*10,y)
        put('BufferStop',15,-4,0,180);put('Gantry',-19,3);put('StoreOpen',-5,3.6)
        view=(29,-35,20);target=(-1,-.4,2.9);scale=51
    elif i==2:
        put('FreighterBow',24,0);put('FreighterMid');put('FreighterStern',-24,0)
        put('QuaysideCrane',-12,26,0,-90)
        put('StackA',-15,-15);put('StackB',-29,-16)
        put('ReachStacker',9,-15,0,146);put('Bollards',0,-20);put('MooringRope',-4,-19)
        view=(30,-66,27);target=(0,0,12);scale=84
    else:
        for j in range(3):put('Atrium',-12*j)
        put('Entrance',6,0)
        for j,k in enumerate('ABC'):put('Shop'+k,-12*j,14,0,-90)
        put('Clock',-14,24);put('Fountain',16,8);put('Trolleys',10,-7)
        put('LightMast',18,-11);put('FoodCourt',11,10)
        view=(48,-22,17);target=(0,3,6);scale=57
    bpy.ops.mesh.primitive_plane_add(size=800,location=(0,0,-.012))
    ground=bpy.data.materials.new('Apron');ground.diffuse_color=(.145,.137,.117,1);bpy.context.object.data.materials.append(ground)
    bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.data.energy=2.15;sun.data.color=(1,.87,.73);sun.data.angle=.21
    sun.rotation_euler=V((-.5,.24,-.91)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=V(target)+V(view)*2);cam=sc.camera=bpy.context.object
    cam.rotation_euler=(-V(view)).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.data.clip_end=500
    sc.render.filepath=str(art/'Concepts'/'Cities'/f'C{i}_built.png')
    bpy.ops.render.render(write_still=True)
