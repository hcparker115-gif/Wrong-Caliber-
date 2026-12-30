"""Review staged from delivered binary meshes. Locations in Blender cm, cameras in metres."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bt13_kit import *
cache={}
def put(n,p=O,a=0,b=0):
    if n not in cache:
        o=cache[n]=h.load(n)
    else:
        o=bpy.data.objects.new(n,cache[n].data)
        bpy.context.collection.objects.link(o)
    o.location=V(p)*.01;o.rotation_euler=(0,b,a)
    return o
def bridge():
    for k in ('Base','Tower','Wheelhouse','Lens'):put('BT_'+k,(1756,0,420))
    for k,z in [('Top',0),('Mid',-97),('Low',-194)]:put('BT_Ladder_'+k,(1542,-106,420+z))
    put('BT_Mast',(1756,0,1320));put('BT_Dish',(1756,0,1320),rd(-18))
    put('BT_Flag',(1615,0,1901))
    for s in S:
        for k in ('Lamp','Lamp_Lens'):put('BT_'+k,(1946,187*s,1371),s*rd(19),rd(9))
def yard():
    # Core BW3 loadout and the track path from the G12 convoy staging.
    for n in ['Hull','Rails','Nose','SidePlough_L','SidePlough_R','Flank_R','Flank_L']:put('BW3_'+n)
    put('City_Depot',(1083,0,420))
    put('BW_PadArm',(-1200,0,0));put('BW2_Pad',(-2720,0,420))
    put('BW_Ramp_4',(-2400,0,92),0,-math.asin(92/580))
    for s in S:
        put('BW3_Crawler',(0,s*1330,0))
        put('BW_Plough_'+('L' if s>0 else 'R'),(-1200,0,0))
        for t in S:
            put('BW_Tub',(2359*t,1559*s,420),math.atan2(s,t))
            put('BW_BigWheel',(1642.6964775*t,s*1330,150.3))
        for i in range(28):put('BW_SmallWheel',((i-13.5)*106.4,s*1330,72.3))
        for i in range(11):put('BW_SmallWheel',((i-5)*266,s*1330,228.3))
        for i in range(146):
            a=1642.6964775;d=i*50.6
            if d<2*a:x,z,r=d-a,280.3,0
            elif d<2*a+pi*130:r=(d-2*a)/130;x,z=a+130*sin(r),150.3+130*cos(r)
            elif d<4*a+pi*130:x,z,r=3*a+pi*130-d,20.3,pi
            else:r=(d-4*a)/130;x,z=-a+130*sin(r),150.3+130*cos(r)
            put('BW_Link',(x,s*1330,z),0,r)
        for x in (-1600,-1100,-600,-100,400,900):put('BW3_Plot',(x,s*1000,420))
        for i in range(6):
            for n in ('Leg','Rod'):put('BW3_Crane_'+n,(-1850+500*i,s*728,420),pi if s>0 else 0)
        for i in range(28):put('BW2_Crane_Rail',(-1950+100*i,s*700,840))
        for k in ('','_Surface'):
            put('BW_Intake_'+('R' if s<0 else 'L')+k,(1200,0,0))
        put('City_Shoe',(2400,s*440,160))
    put('BW2_Crane_Bridge2',(-600,0,877));put('BW3_Crane_Sleeve',(-600,0,877))
    put('BW3_Crane_Boom_Tip',(-600,0,877));put('BW2_Crane_Head',(-600,-400,877))
    put('BW2_Crane_Hook',(-600,-400,902))
    for k in ('','_Surface'):put('BW2_Intake_M'+k,(600,0,0))
    for k in ('','_Lens'):put('FK_Gunsmith'+k,(-100,-1000,424.6),-pi/2)
    put('GS_Drum',(900,-1000,424.6));put('GS_50_Yoke',(900,-1000,624.6),-.55)
    for k in ('Gun','Barrels'):put('GS_50_'+k,(900+18*cos(.55),-1000-18*sin(.55),768.6),-.55,-.12)
def environment():
    sc=bpy.context.scene
    sc.world=bpy.data.worlds.new('Overcast');sc.world.use_nodes=True
    n=sc.world.node_tree.nodes;link=sc.world.node_tree.links.new
    tex=n.new('ShaderNodeTexCoord');vec=n.new('ShaderNodeSeparateXYZ');link(tex.outputs['Normal'],vec.inputs[0])
    up=n.new('ShaderNodeMath');up.operation='MULTIPLY';up.inputs[1].default_value=-1.25
    link(vec.outputs['Z'],up.inputs[0])
    ramp=n.new('ShaderNodeValToRGB');link(up.outputs[0],ramp.inputs[0])
    ramp.color_ramp.elements[0].color=(.99,.98,.92,1)
    ramp.color_ramp.elements[1].color=(.24,.48,.72,1)
    link(ramp.outputs[0],n['Background'].inputs[0]);n['Background'].inputs[1].default_value=.69
    sun=bpy.data.lights.new('Late sun','SUN');sun.energy=2.45;sun.color=(1,.84,.65);sun.angle=.14
    o=bpy.data.objects.new('Late sun',sun);bpy.context.collection.objects.link(o)
    o.rotation_euler=V((-.53,.72,-.83)).to_track_quat('-Z','Y').to_euler()
    # Photometric stand-ins for the two emissive ceiling battens.
    for y in (-.75,.75):
        light=bpy.data.lights.new('Cabin tube','AREA');light.energy=32;light.color=(1,.77,.48)
        light.shape='RECTANGLE';light.size=1;light.size_y=.11
        tube=bpy.data.objects.new('Cabin tube',light);bpy.context.collection.objects.link(tube)
        tube.location=(17.56,y,12.506)
    sc.view_settings.exposure=.47
    sc.render.use_persistent_data=True
    bpy.ops.mesh.primitive_plane_add(size=1600,location=(0,0,-.04))
    floor=bpy.context.object
    floor.data.materials.append(w.mat('yard','#766b5c',.87,wear='#96866d',wear_metal=0,wear_rough=.9,wear_amt=.12,dirt_amt=.07,var=.27,bump=.2,scale=.025,edge=.1))
    # Sparse inland horizon, deliberately clear of the review subject and its silhouette.
    for n,p,a in [('Ruin_A',(9100,-2500,0),2.3),('Ruin_C',(8100,2900,0),-1.6),
                  ('Water_Tower',(6400,-1520,0),.75),('Ruin_B',(10400,-4200,0),.3),('Ruin_B',(11900,300,0),.75)]:
        put(n,p,a)
    cam=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
    bpy.context.collection.objects.link(cam);sc.camera=cam
    cam.data.clip_start=.025;cam.data.clip_end=1200;cam.data.sensor_fit='HORIZONTAL'
    sc.render.image_settings.file_format='JPEG'
    sc.cycles.max_bounces=3;sc.render.use_simplify=True
    sc.cycles.texture_limit_render='1024' if '--draft' in args else '2048'
def shot(k,eye,target,lens,W,H):
    sc=bpy.context.scene;cam=sc.camera;cam.location=eye;cam.data.lens=lens
    cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
    draft='--draft' in args
    sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.resolution_percentage=50 if draft else 100
    sc.cycles.samples=3 if draft else 8
    sc.render.filepath=str(Path(w.RENDERS)/('BT_'+k+('_proof' if draft else '')+'.jpg'))
    print('CAMERA',k,eye,target,lens,flush=True)
    bpy.ops.render.render(write_still=True)
def review():
    init();bridge()
    if 'bow-only' in args:
        for k in ('Hull','Rails','Nose'):put('BW3_'+k)
        for s in S:put('BW_Tub',(2359,1559*s,420),math.atan2(s,1))
    elif 'isolated' not in args:yard()
    environment()
    target=(17.56,0,12.75)
    views={'deck':((23.05,-8.25,5.85),(17.56,0,10.96),26,1400,1880),
           'whole':((46,-63,29),(-.9,-1,5.15),41,2100,1280),
           'far':(V(target)+V((.145,-1,-.125)).normalized()*80,(6.4,0,10.96),54,1900,1120),
           'gallery':((18.15,-1.99,9.05),(20.9,-1.48,8.68),21,1860,1100),
           'helm':((17.25,4.39,11.94),(17.53,0,11.30),39,1550,1000),
           'inside':((16.22,1.132,12.09),(17.90,.08,11.12),19,1520,1000),
           'aft':((9,-6.15,8.72),(17.56,0,8.4),40,1400,1120),
           'lookout':((25,-9,18.54),(17.56,0,17.67),36,1300,1180)}
    for k in args:
        if k in views:shot(k,*views[k])
if __name__=='__main__':
    if '--refresh' in args:
        from bt13_audit import audit
        for k in args:
            if k in limits:build(k)
        audit()
    review()
