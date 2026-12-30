"""Read back textured FBXs. Save linked, socket-centred assemblies and proof cameras."""
from match_common import *
from haul_fit import *
from mathutils import Matrix
def show(reg,root,folder,args):
    clear();sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=5
    sc.cycles.samples=3 if 'draft' in args else 6;sc.cycles.max_bounces=4
    sc.cycles.transparent_max_bounces=8;sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=False
    sc.view_settings.view_transform='AgX';sc.view_settings.look='None';sc.view_settings.exposure=.32
    sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
    sc.world=bpy.data.worlds.new('Cloud cover');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.78,.85,.96,1);bg.inputs[1].default_value=.73
    bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.data.energy=3.4;sun.data.angle=.16
    sun.rotation_euler=V((-.46,-.56,-.81)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=350,location=(0,0,-.004))
    ground=bpy.context.object;ground.name='Quay | studio';mat=bpy.data.materials.new('Concrete')
    mat.diffuse_color=(.245,.243,.228,1);ground.data.materials.append(mat)
    cache={};groups=[];assemblies=[]
    def get(n):
        if n not in cache:
            key=n if n in guns else reg[n].name
            src=old if n in guns else root
            if 'armour' in args and n not in ('CabMantlet','WheelShield','BedFort') and n not in guns:src=dest
            w.EXPORT=str(src)
            o=load(key,src);o.data.transform(o.matrix_world);io.apply_maps(o,key)
            mat=o.data.materials[0];nt=mat.node_tree
            bs=next(node for node in nt.nodes if node.type=='BSDF_PRINCIPLED')
            if n.endswith('_Glass'):
                bs.inputs['Alpha'].default_value=.19;mat.diffuse_color=(.13,.23,.24,.2)
            if n.endswith('_Lens'):
                bs.inputs['Emission Color'].default_value=(1,.63,.21,1);bs.inputs['Emission Strength'].default_value=1.9
            for node in nt.nodes:
                if node.type=='TEX_IMAGE' and node.image.name.endswith('BaseColor.png'):node.select=True;nt.nodes.active=node
            cache[n]=o.data;bpy.data.objects.remove(o,do_unlink=True)
        return cache[n]
    labels=['01 Bare Bones','02 Deckhand','03 Strongbox','04 Cross fit | rail cage','05 Cross fit | crawlers']
    for i,label in enumerate(labels):
        group=bpy.data.collections.new(label);sc.collection.children.link(group);groups.append(group)
        base=bpy.data.objects.new(label,None);group.objects.link(base)
        base.location=(0,(i-2)*3.75,0);base.empty_display_size=.22
        byname={}
        for n,x,s in layout(i,'armour' in args):
            o=bpy.data.objects.new(n if n in guns else reg[n].name,get(n))
            group.objects.link(o);o.parent=base;o["KitPart"]=n
            p,r=pose(reg,n,x,s,angle=22 if i==4 and n in beds else 0)
            o.location=p*.01;o.rotation_euler=r.to_euler()
            if n not in guns:o['Socket']=reg[n].socket;o['Travel']=reg[n].motion
            byname[n]=o
        frame=next(k for k in byname if k in frames)
        body=byname[frame]
        sockets={}
        for name,spec in reg.items():
            if name in frames:continue
            mounts=[(x,s) for x in axles[frames.index(frame)] for s in (-1,1)] if name in shoes+guards else [(0,1)]
            for x,s in mounts:
                key=spec.socket if not x else 'Hub_'+str(x)+('_L' if s>0 else '_R')
                if key in sockets:continue
                p,r=pose(reg,name,x,s)
                marker=bpy.data.objects.new('SOCKET_'+key,None);group.objects.link(marker)
                marker.parent=body;marker.location=p*.01;marker.rotation_euler=r.to_euler()
                marker.empty_display_type='ARROWS';marker.empty_display_size=.09
                marker['socket']=key;sockets[key]=marker
        for o in list(group.objects):
            if o.type!='MESH' or o==body:continue
            name=o['KitPart']
            if name in guns:
                o.parent=byname['GunRing'];o.location=(0,0,.33 if name=='Auto_762' else .03)
                continue
            if name not in reg:continue
            key=reg[name].socket
            if name in shoes+guards:key='Hub_'+str(round(o.location.x*100))+('_L' if o.location.y>0 else '_R')
            marker=sockets[key]
            if name=='BedFort':
                o.parent=next(ob for k,ob in byname.items() if k in beds)
                o.matrix_basis=Matrix.Identity(4)
                continue
            local=marker.matrix_basis.inverted()@o.matrix_basis
            o.parent=marker;o.matrix_basis=local
        assemblies.append(byname)
    bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.clip_start=.025;cam.data.clip_end=500
    def shot(label,i,eye,target,lens=55,res=(1600,960)):
        for j,g in enumerate(groups):g.hide_render=i>=0 and j!=i
        off=V((0,0,0)) if i<0 else V((0,(i-2)*3.75,0))
        sc.view_settings.exposure=1.15 if label in ('controls','driver') else .1
        cam.location=V(eye)+off
        cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
        sc.render.resolution_x,sc.render.resolution_y=res
        if 'draft' in args:sc.render.resolution_percentage=56
        suffix='_v2' if 'armour' in args else ''
        sc.render.filepath=str(folder/(label+suffix+'.png'))
        if label in args or 'pictures' in args:bpy.ops.render.render(write_still=True)
    for i,label in enumerate(['bare','deckhand','strongbox','mixed','crawler']):
        shot(label,i,(5.85,7.9,3.15),(.05,0,1.05),53)
    bpy.ops.object.light_add(type='AREA',location=(.97,0,1.83))
    fill=bpy.context.object;fill.name='Instrument bounce';fill.data.energy=3;fill.data.shape='DISK';fill.data.size=.56
    fill.rotation_euler=V((.48,0,-.8)).to_track_quat('-Z','Y').to_euler()
    shot('driver',2,(.723,.31,1.635),(1.75,.20,1.24),17,(1560,960))
    fill.location.y=-3.75
    shot('controls',1,(.77,.31,1.56),(1.25,.14,1.15),22,(1560,960))
    fill.hide_render=True
    shot('service',3,(-4.8,-7.5,3.65),(-.15,0,1.1),53)
    shot('open_bay',0,(-2.95,4.05,2.40),(-.22,0,1.03),49)
    shot('lineup',-1,(16,9,9),(0,0,1),31,(2000,1150))
    if 'save' in args:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.object.select_all(action='DESELECT')
        for screen in bpy.data.screens:
            for a in screen.areas:
                if a.type=='VIEW_3D':
                    sp=a.spaces.active;sp.shading.type='SOLID';sp.shading.color_type='TEXTURE'
                    sp.overlay.show_overlays=False;sp.clip_start=.02
                    sp.region_3d.view_distance=12.5;sp.region_3d.view_location=(0,0,1)
                    sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        path=art/'Blender'/'Scenes'/('Truck_v2.blend' if 'armour' in args else 'Truck.blend')
        for img in bpy.data.images:
            if img.source=='FILE' and img.filepath:img.filepath=bpy.path.relpath(img.filepath,start=str(path.parent))
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
        bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
        missing=[img.filepath for img in bpy.data.images if img.source=='FILE' and img.filepath and not Path(bpy.path.abspath(img.filepath)).is_file()]
        assert not missing,missing
        found=set()
        for ob in bpy.context.scene.objects:
            if 'KitPart' not in ob:continue
            name=ob['KitPart'];found.add(name)
            if name=='BedFort':assert ob.parent['KitPart'] in beds
            elif name not in frames+guns:
                assert ob.parent.name.startswith('SOCKET_'),(name,ob.parent.name)
            if name in guns:assert ob.parent['KitPart']=='GunRing'
        assert set(reg)<=found,set(reg)-found
        print('SCENE VERIFIED',len(found),len(bpy.data.images),flush=True)

