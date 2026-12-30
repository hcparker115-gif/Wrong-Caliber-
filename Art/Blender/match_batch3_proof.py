"""Staged readbacks. Same mounting coordinates, sun, lens and AgX transform across each comparison."""
import os,sys
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from match_common import *
from match_livery import recoat,presets
import sv16_spec as spec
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
    sc.cycles.samples=5;sc.cycles.max_bounces=2;sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=False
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
            root=dest if (dest/n).exists() and (scheme!='before' or n in ('BW_Hull','BW_Rails_4')) else old
            w.EXPORT=str(root);o=load(n,root)
            o.data.transform(o.matrix_world);io.apply_maps(o,n);data[n]=o.data
            if scheme in presets and (root/n/f'T_{n}_Paint.png').exists():
                recoat(o.data.materials[0],root/n/f'T_{n}_Paint.png',scheme)
            bpy.data.objects.remove(o,do_unlink=True)
        o=bpy.data.objects.new(n,data[n]);sc.collection.objects.link(o)
        o.location=p;o.rotation_euler=(0,b,a);return o
    dim=(1600,900);ortho=None
    if key.startswith('running'):
        put('BW_Hull');put('BW_Rails_4');put('BW_Plough_R')
        p=V((-6.35,-5.75,0));put('BW_Bogie',p)
        for s in (-1,1):
            put('BW_BigWheel',p+V((1.5*s,0,1.5)))
            put('BW_SmallWheel',p+V((0,0,1.5+s*.78)))
        for j in range(28):
            q,b=track(j*(6+tau*1.3)/28);put('BW_Link',p+q,0,b)
        q=V((-9.52,-6.4,1.97));p=q+V((-4.2,-11.8,1.29));lens=37
    elif key.startswith('cart'):
        put('Cart_Body');put('Cart_Steer',(.28,0,1.12))
        for s in (-1,1):
            for t in (-1,1):put('Cart_Wheel',(1.12*t,.76*s,.38))
        p=V((4.15,-5.62,2.81));q=V((0,0,.79));lens=48
    elif key.startswith('crane'):
        # The BW3 telescope extended 6 + 4 m. Stage on the deck datum, with the hook at the upper stop.
        for s in (-1,1):
            for i in range(6):
                for k in ('Leg','Rod'):put('BW3_Crane_'+k,(-18.5+i*5,s*7.28,0),pi if s>0 else 0)
            for i in range(28):put('BW2_Crane_Rail',(-19.5+i,7*s,4.2))
            for x in (-19.97,7.97):put('BW3_Crane_Stop',(x,s*7,4.57))
        for k,y in [('BW2_Crane_Bridge2',0),('BW3_Crane_Sleeve',-6),('BW3_Crane_Boom_Tip',-10),
                    ('BW2_Crane_Head',-16),('BW2_Crane_Hook',-16)]:
            put(k,(-3,y,4.57+(.25 if k.endswith('Hook') else 0)))
        q=V((-5,-4,2.81));p=q+V((25,-11,10.8));lens=29
        ortho=36;dim=(1920,1056)
    else:
        # In a single row, place each mount on the same horizontal bore line.
        # The reference uses its own original scale and carriage.
        sc.render.use_simplify=True;sc.cycles.texture_limit_render='1024'
        angle=.43
        def assembly(c,x):
            a=-angle
            for k in spec.items(c,spec.builds[c]):
                tips=k.startswith('End_')
                for y,z in spec.ports[c] if tips else [(0,0)]:
                    r=(16+spec.standard[c],y,z) if tips else spec.position(k)
                    t=V((x,0,.95))+Matrix.Rotation(a,3,'Z')@V((r[0],-r[1],r[2]))*.01
                    o=put('SV_'+k,t,a)
                    if tips and c[0]=='C':o.scale=(.5,)*3
            bpy.ops.mesh.primitive_cube_add(size=1,location=(x,0,.325))
            plinth=bpy.context.object;plinth.dimensions=(.475,.475,.65);plinth.data.materials.append(mat)
        if key.startswith('detail'):
            angle=0
            assembly('B1',0)
        else:
            for j,c in enumerate(spec.titles):assembly(c,1.16*j)
        for k in ([] if key.startswith('detail') else ['Mount','Yoke','Gun','Belt','Barrel']):
            put('EmpWater_'+k,(-1.62,0,0 if k in ('Mount','Yoke') else .95),-angle)
        q=V((2.095,0,.816));p=q+V((0,-5,1.11));ortho=9.17;lens=40;dim=(3584,768)
    if key.startswith('detail'):
        sc.render.use_simplify=False
        q=V((.005,.04,.987));p=V((-.24,.85,1.26));lens=44;ortho=None;dim=(1536,960)
    bpy.ops.object.camera_add(location=p);cam=bpy.context.object;cam.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens;sc.camera=cam
    if ortho:cam.data.type='ORTHO';cam.data.ortho_scale=ortho
    sc.render.resolution_x,sc.render.resolution_y=dim
    if 'draft' in args:
        sc.cycles.samples=2;sc.render.resolution_percentage=50
    sc.render.filepath=str(proof/('batch3_'+('draft_' if 'draft' in args else '')+key+'.png'))
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    for topic in ('running','guns','crane','cart','detail'):
        for suffix in ('before','after'):
            key=topic+'_'+suffix
            if topic in args or key in args or 'all' in args:render(key)
