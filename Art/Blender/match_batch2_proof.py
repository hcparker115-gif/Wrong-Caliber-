"""Staged readbacks. Same mounting coordinates, sun, lens and AgX transform across each comparison."""
import os,sys
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from match_common import *
from match_livery import recoat,presets
def track(d):
    d%=6+tau*1.3
    if d<3:return V((d-1.5,0,2.8)),0
    d-=3
    if d<pi*1.3:a=d/1.3;x=1.5
    elif d<pi*1.3+3:return V((1.5-(d-pi*1.3),0,.2)),pi
    else:a=(d-3)/1.3;x=-1.5
    return V((x+1.3*sin(a),0,1.5+1.3*cos(a))),a
def render(key):
    clear()
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.render.threads_mode='FIXED';sc.render.threads=3
    sc.cycles.samples=6;sc.cycles.max_bounces=2;sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=False
    sc.view_settings.view_transform='AgX';sc.view_settings.look='None'
    sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
    sc.world=bpy.data.worlds.new('Sky');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.69,.78,.9,1);bg.inputs[1].default_value=.86
    bpy.ops.object.light_add(type='SUN')
    sun=bpy.context.object;sun.data.energy=3.35;sun.data.angle=.14
    sun.rotation_euler=V((.415,.49,-.79)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=360,location=(0,0,-.008))
    ground=bpy.context.object;mat=bpy.data.materials.new('Neutral apron');mat.diffuse_color=(.146,.152,.148,1)
    ground.data.materials.append(mat)
    data={};scheme=key.split('_')[-1]
    def put(n,p=(0,0,0),a=0,b=0):
        if n not in data:
            root=dest if (dest/n).exists() and scheme!='before' else old
            w.EXPORT=str(root);o=load(n,root)
            o.data.transform(o.matrix_world);io.apply_maps(o,n);data[n]=o.data
            if scheme in presets and (root/n/f'T_{n}_Paint.png').exists():
                recoat(o.data.materials[0],root/n/f'T_{n}_Paint.png',scheme)
            bpy.data.objects.remove(o,do_unlink=True)
        o=bpy.data.objects.new(n,data[n]);sc.collection.objects.link(o)
        o.location=p;o.rotation_euler=(0,b,a);return o
    put('BW_Hull');put('BW_Rails_4')
    ladder=key.startswith('ladder')
    for name,z in [('Top',0),('Mid',-.94 if ladder else -1.37),('Low',-1.89 if ladder else -2.75)]:
        put('BW_Ladder_'+name,(0,-8,4.2+z),-pi/2)
    if not ladder:
        put('City_House',(5.56,0,4.2));put('City_Depot',(-1.17,0,4.2))
        put('City_Bench',(-2.3,3.95,4.2),-pi/2)
        for s in (-1,1):
            put('City_Shoe',(12,s*4.4,1.6))
            for tag in ['','_Surface']:put(('BW_Intake_L' if s>0 else 'BW_Intake_R')+tag)
        for x in [-5.5,-6.5,-7.5]:
            for tag in ['','_Surface']:put('BW_Belt100'+tag,(x,-2,4.2))
        put('BW_Picker',(-5.5,-2,4.2));put('BW_Picker_Head',(-5.5,-2,5.21));put('BW_Picker_Lens',(-5.5,-2,5.46))
        for tag in ['','_Surface']:put('BW_BeltLeft'+tag,(-5,-2,4.2))
        put('BW_Crate',(-6.5,.9,4.2));put('BW_PartBox',(-5.35,2.23,4.2))
    if key.startswith('side') or ladder:
        for x in (-6.35,6.35):
            p=V((x,-5.75,0));put('BW_Bogie',p)
            for s in (-1,1):
                put('BW_BigWheel',p+V((1.5*s,0,1.5)));put('BW_SmallWheel',p+V((0,0,1.5+s*.78)))
            for j in range(28):
                q,b=track(j*(6+tau*1.3)/28);put('BW_Link',p+q,0,b)
    if key.startswith('side'):
        put('BW_PadArm');put('City_Pad',(-14.2,0,4.2),pi/2)
        q=V((-.6,-8,3.66));p=q+V((-8,-23,math.sqrt(32)));lens=30
        assert abs((p-q).length-25)<1e-5
    elif ladder:
        p=V((-1.38,-10.23,4.5));q=V((.015,-8.25,3.915));lens=36
    else:
        p=V((-8.18,-8.84,8.74));q=V((.795,-.12,5.58));lens=34
    bpy.ops.object.camera_add(location=p);cam=bpy.context.object;cam.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens;sc.camera=cam
    sc.render.resolution_x,sc.render.resolution_y=(1536,864) if not ladder else (1080,1350)
    if 'draft' in args:
        sc.cycles.samples=2;sc.render.resolution_percentage=50
    sc.render.filepath=str(proof/('batch2_'+('draft_' if 'draft' in args else '')+key+'.png'))
    bpy.ops.render.render(write_still=True)
for key in ('deck_before','deck_after','side_before','side_service','side_cream','side_red','ladder_before','ladder_after'):
    if key in args or 'all' in args:render(key)
