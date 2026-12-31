"""Studio proofs from the same FBX data used in the fit checks."""
from match_common import *
from gantry_fit import pose,world,rot
import numpy as np
def instrument(me,ids):
    # A packed, replaceable render-target stand-in. Generated as linear radiance.
    mat=bpy.data.materials.new('M_DR_Controller_Screen');mat.use_nodes=True
    nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    tex=nt.nodes.new('ShaderNodeTexImage')
    im=bpy.data.images.new('Deck telemetry | offline example',width=768,height=552,float_buffer=True)
    y,x=np.indices((552,768));x=x-384;y=y-276
    a=np.ones((552,768,4),dtype=np.float32);a[:,:,:3]=(.007,.027,.029)
    def ink(mask,level=1,c=(.19,.94,.7)):a[mask,:3]=np.array(c)*level
    radius=np.hypot(x,y);angle=np.arctan2(y,x);orange=(1,.53,.095)
    ink(((x%42<2)|(y%42<2))&(radius<203),.085)
    ink((radius<201)&((radius%50)<2),.28)
    ink((radius<212)&(radius>193)&((angle*18/pi)%1<.075),.73)
    ink((abs(x)<2)&(abs(y)<170)|(abs(y)<2)&(abs(x)<170),.33)
    ink((abs(x)<37)&(abs(y)<34)&(abs(x)+abs(y)>50)&((abs(x)>33)|(abs(y)>30)),1.3,orange)
    ink((abs(x)<(16-y)*.55)&(y>-13)&(y<16),1.62,orange)
    for i,j in [(-87,92),(59,132),(148,-38),(-132,-44)]:
        ink(np.hypot(x-i,y-j)<7,1.52,orange)
    for s in [-1,1]:
        ink((abs(x-250*s)<2)&(abs(y)<170),.48)
        ink((abs(x-267*s)<12)&(abs(y)<170)&(y%17<3),.82)
        ink((abs(x-314*s)<22)&(abs(y)<170)&(y%34<19)&(y<87*s),.59,orange if s==1 else (.16,1,.68))
        ink((abs(y-224*s)<2)&(abs(x)<346),.53)
    ink((abs(x)<162)&(abs(y-244)<7)&(x%33<16),1.3,orange)
    ink((abs(x+270)<70)&(abs(y+244)<9)&(x%16<12),.85)
    a[::3,:,:3]*=.64;im.pixels.foreach_set(a.ravel());im.pack();tex.image=im
    nt.links.new(tex.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=2
    bs.inputs['Base Color'].default_value=(.003,.009,.012,1);bs.inputs['Roughness'].default_value=.19
    me.materials.append(mat)
    for i in ids:me.polygons[i].material_index=1

def show(reg,root,folder,args):
    clear();sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=5
    sc.cycles.samples=3 if 'draft' in args else 6;sc.cycles.max_bounces=5
    sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=False
    sc.view_settings.view_transform='AgX';sc.view_settings.look='None';sc.view_settings.exposure=.07
    sc.render.resolution_percentage=52 if 'draft' in args else 100;sc.render.image_settings.file_format='PNG'
    sc.world=bpy.data.worlds.new('Cloud cover');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.96,.95,.945,1);bg.inputs[1].default_value=.59
    bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.data.energy=1.94;sun.data.angle=.38
    sun.rotation_euler=V((-.32,-.43,-.95)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.light_add(type='AREA',location=(-3,-3,5));fill=bpy.context.object;fill.data.energy=235
    fill.data.shape='DISK';fill.data.size=4.8;fill.rotation_euler=V((3,3,-5)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.light_add(type='AREA',location=(4,2,2.6));bounce=bpy.context.object;bounce.name='Apron bounce'
    bounce.data.energy=155;bounce.data.size=4.6;bounce.data.shape='DISK'
    bounce.rotation_euler=V((-4,-2,-2)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=350,location=(0,0,-.001))
    ground=bpy.context.object;ground.name='Quay | studio';mat=bpy.data.materials.new('Concrete')
    # Warm, worn poured concrete with restrained aggregate and metre-wide joints.
    mat.use_nodes=True;ground.data.materials.append(mat)
    nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.87
    def node(t):return nt.nodes.new('ShaderNode'+t)
    def connect(v,s):
        if hasattr(v,'node'):nt.links.new(v,s)
        else:s.default_value=v
    def mathnode(op,x,y=0):
        q=node('Math');q.operation=op;connect(x,q.inputs[0]);connect(y,q.inputs[1]);return q.outputs[0]
    world=node('NewGeometry').outputs['Position']
    sep=node('SeparateXYZ');connect(world,sep.inputs[0])
    def joint(i):
        p=mathnode('MULTIPLY',sep.outputs[i],pi/1.25)
        u=mathnode('ABSOLUTE',mathnode('SINE',mathnode('ADD',p,.91+i)))
        return mathnode('MAXIMUM',0,mathnode('SUBTRACT',1,mathnode('MULTIPLY',u,112)))
    seams=mathnode('MAXIMUM',joint(0),joint(1))
    def noise(scale):
        n=node('TexNoise');connect(world,n.inputs['Vector']);n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=4;n.inputs['Roughness'].default_value=.68
        return n.outputs['Fac']
    chips=noise(136);clouds=noise(4.4)
    mottling=mathnode('ADD',mathnode('MULTIPLY',chips,.68),mathnode('MULTIPLY',clouds,.32))
    height=mathnode('SUBTRACT',mottling,mathnode('MULTIPLY',seams,.28))
    ramp=node('ValToRGB');ramp.color_ramp.elements[0].position=.19;ramp.color_ramp.elements[1].position=.81
    ramp.color_ramp.elements[0].color=(.111,.088,.068,1);ramp.color_ramp.elements[1].color=(.399,.353,.30,1)
    connect(height,ramp.inputs[0]);connect(ramp.outputs[0],bs.inputs['Base Color'])
    bump=node('Bump');bump.inputs['Strength'].default_value=.36;bump.inputs['Distance'].default_value=.002
    connect(height,bump.inputs['Height']);connect(bump.outputs[0],bs.inputs['Normal'])
    # A curved sweep takes the horizon out of low inspection shots.
    points=[(-6,-.002)]+[(-6-6*sin(pi*j/48),6-6*cos(pi*j/48)-.002) for j in range(1,25)]+[(-12,22)]
    cyc=bpy.data.meshes.new('Sweep');cyc.from_pydata([(x,y,z) for x,z in points for y in (-55,55)],[],[(j,j+1,j+3,j+2) for j in range(0,2*len(points)-2,2)])
    for f in cyc.polygons:f.use_smooth=True
    cyc.materials.append(mat);sc.collection.objects.link(bpy.data.objects.new('Sweep',cyc))
    cache={};groups=[];offsets=[]
    def get(n):
        if n in cache:return cache[n]
        key=reg[n].name;w.EXPORT=str(root)
        o=load(key,root);o.data.transform(o.matrix_world)
        ids=[f.index for f in o.data.polygons if f.material_index==1]
        if n=='Crate':plate=o.data.materials[1]
        io.apply_maps(o,key)
        mat=o.data.materials[0];nt=mat.node_tree
        bs=next(node for node in nt.nodes if node.type=='BSDF_PRINCIPLED')
        if n=='Lamp':
            bs.inputs['Emission Color'].default_value=(1,.63,.24,1);bs.inputs['Emission Strength'].default_value=2.65
        if n=='FanBlur':
            bs.inputs['Alpha'].default_value=0
            bs.inputs['Alpha'].driver_add('default_value').driver.expression='min(0.31,max(0,(frame-8)*0.007562))'
        if n=='Controller':instrument(o.data,ids)
        if n=='Crate':
            assert len(ids)==4
            plate.use_nodes=True
            finish=next(q for q in plate.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
            finish.inputs['Base Color'].default_value=(.22,.20,.155,1)
            finish.inputs['Roughness'].default_value=.58;finish.inputs['Metallic'].default_value=.32
            o.data.materials.append(plate)
            for i in ids:o.data.polygons[i].material_index=1
        if n=='Display':
            o.data.materials.clear()
            o.data.materials.append(cache['Controller'].materials[1])
        for node in nt.nodes:
            if node.type=='TEX_IMAGE' and node.image.name.endswith('BaseColor.png'):node.select=True;nt.nodes.active=node
        cache[n]=o.data;bpy.data.objects.remove(o,do_unlink=True)
        return cache[n]
    setups=[
        ('01 | Crate',pose(),(0,0,0)),
        ('02 | Lift',pose('Grab',fold=76,opening=43,blur=True,tilt=4,spin=22),(0,3.42,.55)),
        ('03 | Range',pose('Survey',fold=70,blur=True,tilt=-4,pan=25,pitch=13,spin=17),(0,-3.42,.64)),
        ('04 | Long watch',pose('FuelCell',upgrade=True,tilt=1,spin=13),(-3.77,0,.08)),
        ('05 | Remote',{},(1.9,0,.09)),
        ('06 | Recovery',pose('Hook',blur=True),(-3.77,-3.42,0)),
        ('07 | Unlatched',{},(-3.77,3.42,.405)),('08 | Operator',{},(2.38,-3.42,0))]
    sc.frame_start=1;sc.frame_end=97;sc.render.fps=24
    for i,(label,parts,off) in enumerate(setups):
        group=bpy.data.collections.new(label);sc.collection.children.link(group);groups.append(group)
        base=bpy.data.objects.new(label,None);group.objects.link(base);base.location=off;offsets.append(V(off));base.empty_display_size=.16
        if i==5:
            parts['Line']=('Line',V((0,0,58)),Matrix.Diagonal((1,1,.25)), 'Root')
            parts['Tool']=('Hook',V((0,0,33)),rot('Z',0),'Root')
        if i==7:
            parts['Chair']=('Chair',V((0,0,0)),rot('Z',0),None)
            parts['Remote']=('Controller',V((42,0,84.57)),rot('Z',0),'Chair')
            for s in (1,-1):parts['Monitor'+str(s)]=('Display',V((58.7,s*17,114.35)),rot('Y',12),'Chair')
        if i==4:parts['Remote']=('Controller',V((0,0,0)),rot('Z',0),None)
        if i==3:parts['Deck']=('Pad',V((0,0,-8)),rot('Z',0),None)
        if i==6:
            parts['Box']=('Crate',V((0,0,0)),rot('Z',0),None)
            parts['Hinge']=('CrateLid',V((-43,0,-5)),rot('Y',-105),'Box')
        bykey={}
        for k,(n,p,r,parent) in parts.items():
            m=bpy.data.objects.new('SOCKET_'+k,None);group.objects.link(m);m.parent=bykey.get(parent,base)
            m.location=p*.01;m.matrix_basis=Matrix.Translation(p*.01)@r.to_4x4();m.empty_display_type='ARROWS';m.empty_display_size=.06
            o=bpy.data.objects.new('DR_'+n,get(n));group.objects.link(o);o.parent=m;o['KitPart']=n
            o['Socket']=k;o['Travel']=reg[n].motion;bykey[k]=o
            if k.startswith(('Rotor','Blur')):
                hand=1 if k[-2:] in ('FL','AR') else -1
                # Constant angular acceleration for 48 frames then cruise. Only local Z is driven.
                o.driver_add('rotation_euler',2).driver.expression=f'{hand}*6.28318530718*7.37*(min(48,max(0,frame-1))**2/2304+max(0,frame-49)/24)'
    bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.clip_start=.01;cam.data.clip_end=500
    def shot(label,i,eye,target,lens=54,res=(1500,960)):
        for j,g in enumerate(groups):g.hide_render=i>=0 and j!=i
        off=offsets[i] if i>=0 else V((0,0,0))
        cam.location=V(eye)+off
        cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
        sc.render.resolution_x,sc.render.resolution_y=res
        sc.render.filepath=str(folder/(label+'.png'))
        fill.location=V((-3,-3,5))+off
        bounce.location=V((4,2,2.6))+off
        if label in args or 'pictures' in args and i<5:bpy.ops.render.render(write_still=True)
    sc.frame_set(1)
    shot('landed',0,(5.05,2.03,1.96),(.05,0,.49),54)
    sc.frame_set(39)
    sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.19
    shot('lift',1,(3.65,3.97,1.64),(.1,0,.54),54)
    shot('range',2,(4.67,2.5,1.47),(.02,0,.53),55)
    sc.frame_set(1);sc.render.use_motion_blur=False
    shot('watch',3,(4.66,3.31,2.91),(.03,0,.45),51)
    shot('controller',4,(-.368,0,.447),(.016,0,.024),38,(1550,1024))
    shot('lid',6,(1.85,1.39,1.6),(-.08,0,.13),32)
    shot('station',7,(-2.23,2.14,1.84),(.29,0,.55),39)
    sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.29
    for step,frame in enumerate((1,25,49)):
        sc.frame_set(frame)
        shot('speed'+str(step),5,(1.75,1.52,2.02),(.80,.63,.89),49,(1040,880))
    sc.frame_set(1);sc.render.use_motion_blur=False
    shot('gallery',-1,(9.5,7,6.3),(-1,0,.56),29)
    if 'save' in args:
        path=here/'Scenes'/'Drone.blend'
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.object.select_all(action='DESELECT')
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type=='VIEW_3D':
                    sp=area.spaces.active;sp.shading.type='SOLID';sp.shading.color_type='TEXTURE'
                    sp.overlay.show_overlays=False;sp.clip_start=.008
                    sp.region_3d.view_distance=5.0;sp.region_3d.view_location=V((0,0,.5))
                    sp.region_3d.view_rotation=V((-5,-3,-2.7)).to_track_quat('-Z','Y')
        for im in bpy.data.images:
            if im.source=='FILE' and im.filepath and not im.packed_file:im.filepath=bpy.path.relpath(im.filepath,start=str(path.parent))
        sc.render.filepath='//../../../Art/Concepts/Drone/gallery.png'
        bpy.ops.wm.save_as_mainfile(filepath=str(path),relative_remap=False,compress=True)
        bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
        missing=[img.filepath for img in bpy.data.images if img.source=='FILE' and img.filepath and not img.packed_file and not Path(bpy.path.abspath(img.filepath)).is_file()]
        assert not missing,missing
        found={o['KitPart'] for o in bpy.context.scene.objects if 'KitPart' in o}
        assert set(reg)<=found,set(reg)-found
        for o in bpy.context.scene.objects:
            if o.get('KitPart')=='Crate':
                assert o.data.materials[1].name.startswith('M_DR_Crate_Label')
                assert sum(f.material_index for f in o.data.polygons)==4
        scene=bpy.context.scene
        rotors=[o for o in scene.objects if o.get('KitPart') in ('Fan','Fan_R','BigFan','BigFan_R')]
        assert len(rotors)==20
        for frame in (1,25,49):
            scene.frame_set(frame)
            for o in rotors:
                sign=-1 if o['KitPart'].endswith('_R') else 1
                target=sign*2*pi*7.37*((frame-1)**2)/2304
                assert abs(o.rotation_euler.z-target)<.0001,(o.name,frame,o.rotation_euler.z,target)
        scene.frame_set(1)
        print('ROTOR DRIVERS VERIFIED',len(rotors))
        print('SCENE VERIFIED',len(found),len(bpy.data.images),flush=True)

