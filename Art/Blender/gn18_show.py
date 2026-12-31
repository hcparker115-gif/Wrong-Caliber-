"""Mounted proof using reimported GN meshes, matching texture sets and the ship's own masked crew."""
from match_common import *
from gn18_pose import *
from mathutils import Vector,Matrix
def actor():
    sys.path.insert(0,str(here/'Hero'))
    import studio,clothes,faces,gloves,rig
    env=dict(studio.__dict__,clothes=clothes,faces=faces,gloves=gloves,rig=rig)
    code=(here/'Hero/build.py').read_text()
    exec(code[code.index('def material'):code.index('def export')],env)
    man=studio.actor(env['make'],'Drill Boiler Filter Hide Shift Tools Rolltop'.split(),clip='Idle',t=.27)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    v=[(o.matrix_world@v.co).z for o in man.children if not o.hide_render for v in o.evaluated_get(dg).data.vertices]
    man.scale*=1.8/(max(v)-min(v));man.location.z=-min(v)*man.scale.z
    return man
def draw(geo,root,out,args):
    clear()
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=3
    quick='draft' in args
    reverse='back' in args
    sc.cycles.samples=3 if quick else 12;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
    sc.render.resolution_percentage=100;sc.render.resolution_x=780 if quick else 1420;sc.render.resolution_y=520 if quick else 946
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.28
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.world=bpy.data.worlds.new('Window');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.85,.9,1,1);bg.inputs[1].default_value=.73
    for p,en,r,col in [((4,-4,7),900,5,(1,.86,.68)),((-2,3,6),1200,4,(1,.93,.8)),((4,5,3),560,3,(.82,.93,1))]:
        bpy.ops.object.light_add(type='AREA',location=p);a=bpy.context.object;a.data.energy=en;a.data.size=r;a.data.color=col
        a.rotation_euler=(V((1,0,1.5))-V(p)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';sc.camera=cam
    man=actor()
    mats={}
    def mat(k):
        if k not in mats:
            m=bpy.data.materials.new('Inspection / '+str(k));m.use_nodes=True;b=next(o for o in m.node_tree.nodes if o.type=='BSDF_PRINCIPLED')
            b.inputs['Base Color'].default_value=(*k,1);b.inputs['Roughness'].default_value=.67
            mats[k]=m
        return mats[k]
    grey=(.24,.233,.206);dark=(.045,.058,.056);gold=(.47,.24,.045);rail=(.13,.15,.142)
    def block(k,x,y,z,wid,dep,hei):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,-y,z));o=bpy.context.object;o.scale=(wid,dep,hei);o.data.materials.append(mat(k));return o
    block((.37,.344,.30),0,0,-.225,100,100,.05)
    cache={};flip=np.diag([1,-1,1])
    for i,g in enumerate(groups):
        if 'all' not in args and g not in args:continue
        start=set(sc.objects)
        pose0=model(i)
        for tag,(k,t,r) in pose0.items():
            if k in cache:
                o=bpy.data.objects.new(tag,cache[k]);sc.collection.objects.link(o)
            else:
                o=load('GN_'+k,root);o.data.transform(o.matrix_world)
                io.apply_maps(o,'GN_'+k);cache[k]=o.data
            o.matrix_world=Matrix.Translation(V(flip@t*.01))@Matrix((flip@r@flip).tolist()).to_4x4()
        if i==1:
            _,pos,r=pose0['Arm'];a=(pos+r@np.array((310,0,184)))*.01;b=pose0['Pod'][1]*.01
            bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.034,depth=a[2]-b[2]+.06,location=flip@((a+b)/2));bpy.context.object.data.materials.append(mat(dark))
        edge=2.95 if i==4 else 1.205
        width=[4.4,3.3,4.32,3.3,3,3.2][i]
        block(grey,(edge-3.35)/2,0,-.1,edge+3.35,width,.2)
        block(dark,edge+.04,0,.54,.08,width,1.08)
        block(rail,edge+.092,0,.52,.03,width-.07,.92)
        block(gold,edge+.045,0,1.075,.12,width,.05)
        for y in np.linspace(-width/2+.05,width/2-.05,6):block(dark,edge+.12,y,.52,.055,.075,1.04)
        for y in np.linspace(-width/2+.20,width/2-.20,15):block(dark,edge+.108,y,1.076,.01,.13,.051)
        block(gold,edge-.25,0,.006,.045,width,.01)
        man.location.x=[-1.40,-1.60,-1.4,-1.64,-2.37,-1.68][i];man.location.y=-width*.5+.40;man.rotation_euler.z=.19
        a=radians([-39,-58,-34,-53,-55,-55][i]);el=radians([19,13,21,14,16,13][i])
        target=V(([.78,1.12,1,.68,-.2,.68][i],0,[1.10,1.76,1.14,1.72,1.64,1.9][i]))
        if reverse:
            man.location.y=width*.5-.43
            a=radians([-138,-128,-146,-120,-120,-122][i]);el=radians([22,15,23,19,19,15][i])
        cam.location=target+9*V((cos(a)*cos(el),sin(a)*cos(el),sin(el)))
        cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=[7.35,6.97,7.65,6.95,7.45,7.15][i]
        sc.render.filepath=str(out/(('draft-' if quick else '')+('feed-' if reverse else 'mounted-')+g+'.png'));bpy.ops.render.render(write_still=True)
        if 'both' in args:
            a=radians([-133,-116,-144,-122,-122,-123][i]);el=radians([25,17,24,19,17,16][i])
            man.location.y=width*.5-.43
            cam.location=target+9*V((cos(a)*cos(el),sin(a)*cos(el),sin(el)))
            cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
            sc.render.filepath=str(out/(('draft-' if quick else '')+'feed-'+g+'.png'))
            bpy.ops.render.render(write_still=True)
        for o in list(set(sc.objects)-start):bpy.data.objects.remove(o,do_unlink=True)
