"""Daylight checks of production FBXs and all four texture channels. Staging in metres."""
import os,sys
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from match_common import *
from bw_kit_g import chain
from sv16_spec import position
from match_livery import recoat,presets
draft='draft' in args
def scene(before,bench,scheme):
    clear()
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.render.threads_mode='FIXED';sc.render.threads=3
    sc.cycles.samples=3 if draft else (6 if scheme in presets or scheme=='distance' else 9)
    sc.cycles.max_bounces=2;sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=False
    sc.view_settings.view_transform='AgX';sc.view_settings.look='None'
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.world=bpy.data.worlds.new('Sky');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.69,.78,.9,1);bg.inputs[1].default_value=.86
    bpy.ops.object.light_add(type='SUN')
    sun=bpy.context.object;sun.data.energy=3.35;sun.data.angle=.14
    sun.rotation_euler=V((.47,-.36,-.81)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=360,location=(0,0,0))
    ground=bpy.context.object;mat=bpy.data.materials.new('Neutral apron');mat.diffuse_color=(.22,.23,.23,1)
    ground.data.materials.append(mat)
    data={}
    def put(n,p=(0,0,0),a=0,b=0):
        if n not in data:
            root=old if before or n not in names else dest
            w.EXPORT=str(root);o=load(n,root)
            o.data.transform(o.matrix_world);io.apply_maps(o,n);data[n]=o.data
            if scheme in presets and n in names:
                recoat(o.data.materials[0],root/n/f'T_{n}_Paint.png',scheme)
            bpy.data.objects.remove(o,do_unlink=True)
        o=bpy.data.objects.new(n,data[n]);sc.collection.objects.link(o)
        o.location=p;o.rotation_euler=(0,b,a);return o
    def cis(p,a):
        for n in gun:
            q=position(n[3:]) if n!='SV_End_Brake' else (56,0,0)
            put(n,V(p)+Matrix.Rotation(a,3,'Z')@V((q[0],-q[1],30+q[2]))*.01,a)
    def emp(p,a):
        for k in ['Mount','Yoke','Gun','Belt','Barrel']:
            put('EmpWater_'+k,V(p)+V((0,0,0 if k in ('Mount','Yoke') else .95)),a)
    if bench:
        put('BW_Tub',(0,0,0),-pi/2);emp((0,0,1.16),0)
        put('BW_Station',(.082,.93,.26));cis((.082,.93,1.81),0)
    else:
        put('BW_Hull');put('BW_Rails_1')
        put('BW_Tub',(11.59,-7.59,4.2),-pi/4);emp((11.59,-7.59,5.36),-pi/4)
        for x in [7.65,9.43]:
            put('BW_Station',(x,-6.94,4.2),-pi/2)
        cis((9.43,-6.94,5.75),-1.2)
        for k in ['Base','Yoke','762']:
            put('Auto_'+k,(7.65,-6.94,6.05 if k=='762' else 5.75),-pi/2)
        for n,x,y,a,count in [('BW_Edge100',2.5,-5,0,7),('BW_Belt100',6.5,-4,pi/2,7)]:
            for i in range(count):
                for tag in ['', '_Surface']:put(n+tag,(x+i*cos(a),y+i*sin(a),4.2),a)
        put('BW2_Lift',(9.51,-5,4.2))
        for j in range(12):
            p,b=chain(j*(2.24+tau*.24)/12)
            put('BW2_Lift_Bucket',V((9.51,-5,4.2))+p,0,b)
        put('City_Panel',(11.49,-3.98,4.2))
    return sc
views={'before':((5.95,-.84,8.45),(9.23,-5.98,5.45),32),
       'eye':((10.43,-6.96,7.01),(11.64,-7.59,6.21),23),
       'close':((.79,2.22,2.82),(.045,.31,2.02),35),
       'distance':((9-15,-6-16,5+(625-225-256)**.5),(9,-6,5),55)}
for key in ['after',*presets]:views[key]=views['before']
for v in args:
    if v not in views:continue
    sc=scene(v=='before',v=='close',v)
    p,q,lens=views[v];bpy.ops.object.camera_add(location=p);cam=bpy.context.object
    cam.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
    sc.camera=cam;sc.render.resolution_x,sc.render.resolution_y=(896,504) if draft else (1920,1080)
    sc.render.filepath=str(proof/(('draft_' if draft else '')+v+'.png'))
    bpy.ops.render.render(write_still=True)
