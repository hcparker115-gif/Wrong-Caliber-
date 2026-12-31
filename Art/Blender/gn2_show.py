"""Mounted proof using reimported GN meshes, matching texture sets and the ship's own masked crew."""
from match_common import *
from gn2_pose import *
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
    sc.cycles.samples=3 if quick else 9;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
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
            if k.endswith('_Lens'):
                b=next(o for o in o.data.materials[0].node_tree.nodes if o.type=='BSDF_PRINCIPLED')
                b.inputs['Emission Color'].default_value=(1,.52,.085,1) if i==2 else (1,.83,.55,1)
                b.inputs['Emission Strength'].default_value=2.3 if i==2 else .105
        # These three flexible lines and the winch fall are proof rig only.
        def pt(key,p):
            _,t,r=pose0[key]
            return t+r@p
        def lead(rad,points):
            cu=bpy.data.curves.new('Temporary lead','CURVE')
            cu.dimensions='3D';cu.resolution_u=8;cu.bevel_depth=rad*.01;cu.bevel_resolution=3
            sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
            for b,p in zip(sp.bezier_points,points):
                b.co=flip@np.array(p)*.01;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
            o=bpy.data.objects.new('Temporary lead',cu);sc.collection.objects.link(o);cu.materials.append(mat(dark))
        if i==0:
            lead(3.5,[pt('Yoke',(-11,57,34)),pt('Yoke',(-11,57,76)),pt('Yoke',(47,56,85)),pt('Lamp',(-72,40,-52)),pt('Lamp',(-72,40,-29))])
        if i==1:lead(4.4,[(20,-53,174.6),(20,-53,200),(36,-32,210),pt('Bar',(-46,0,24)),pt('Bar',(-30.6,0,24))])
        if i==2:lead(3,[(-58.4,49,168),(-77,47,182),(-66,18,245),(-43.4,0,254)])
        if i==4:lead(2,[pt('Foot',(141,0,129)),pt('Spoon',(188,0,-27))])
        edge=2.6 if i>=3 else 1.205
        width=[3.5,3.65,3.5,4.6,4.5,4.9][i]
        block(grey,(edge-3.35)/2,0,-.1,edge+3.35,width,.2)
        block(dark,edge+.04,0,.54,.08,width,1.08)
        block(rail,edge+.092,0,.52,.03,width-.07,.92)
        block(gold,edge+.045,0,1.075,.12,width,.05)
        for y in np.linspace(-width/2+.05,width/2-.05,6):block(dark,edge+.12,y,.52,.055,.075,1.04)
        for y in np.linspace(-width/2+.20,width/2-.20,15):block(dark,edge+.108,y,1.076,.01,.13,.051)
        block(gold,edge-.25,0,.006,.045,width,.01)
        man.location.x=[-1.55,-1.58,-1.38,-2.1,-2.25,-2.25][i];man.location.y=-width*.5+.40;man.rotation_euler.z=.19
        a=radians([-38,-56,-42,-63,-65,-33][i]);el=radians([16,18,12,11,14,11][i])
        target=V(([.69,.76,-.06,-.16,.28,-.12][i],0,[1.62,1.21,2.03,2.14,1.60,2.12][i]))
        if reverse:
            man.location.y=width*.5-.43
            a=radians([-138,-128,-146,-120,-120,-122][i]);el=radians([22,15,23,19,19,15][i])
        cam.location=target+9*V((cos(a)*cos(el),sin(a)*cos(el),sin(el)))
        cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=[7.1,7.12,7.5,7.95,7.6,8.1][i]
        sc.render.filepath=str(out/(('draft-' if quick else '')+('feed-' if reverse else 'mounted-')+g+'.png'));bpy.ops.render.render(write_still=True)
        if 'both' in args:
            a=radians([-125,-138,-129,-121,-118,-159][i]);el=radians([25,17,24,19,17,16][i])
            man.location.y=width*.5-.43
            cam.location=target+9*V((cos(a)*cos(el),sin(a)*cos(el),sin(el)))
            cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
            sc.render.filepath=str(out/(('draft-' if quick else '')+'feed-'+g+'.png'))
            bpy.ops.render.render(write_still=True)
        for o in list(set(sc.objects)-start):bpy.data.objects.remove(o,do_unlink=True)
