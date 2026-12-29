"""Render from shipped assets and live Unreal transform data. No external lighting assets."""
from pathlib import Path
import sys, json, math, bpy
from mathutils import Vector as V,Matrix
from math import sin,cos,radians as rd
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import wckit as w, scenery_io as io
book=json.loads((here/'dress_inventory.json').read_text())
args=sys.argv[sys.argv.index('--')+1:]
cache={}
def instance(name,x,y,yaw=0,z=0,scale=1):
    if name not in cache:
        bpy.ops.import_scene.fbx(filepath=str(here.parent/'Export'/name/('SM_'+name+'.fbx')),use_image_search=False,use_anim=False)
        obj,=bpy.context.selected_objects
        obj.data.transform(obj.matrix_world);obj.matrix_world=Matrix.Identity(4)
        io.apply_maps(obj,name)
        if name.startswith('Dress_'):
            record=book[name[6:]]
            assert len(obj.data.polygons)==record['tris'] and len(obj.data.uv_layers)==1
            assert all(-.0001<=c<=1.0001 for q in obj.data.uv_layers.active.data for c in q.uv)
        cache[name]=obj
    else:
        obj=cache[name].copy();bpy.context.collection.objects.link(obj)
    obj.location=(x*.01,-y*.01,z*.01);obj.rotation_euler.z=rd(-yaw);obj.scale=(scale,)*3
    return obj
def add(name,data):
    a=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(a)
    return a
def setup(sheet):
    global s,cam
    w.reset();s=bpy.context.scene
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
    s.world=bpy.data.worlds.new('sky');s.world.use_nodes=True
    bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.55,.63,.72,1);bg.inputs[1].default_value=1.02 if sheet else .73
    s.view_settings.exposure=.16 if sheet else .47
    if not sheet:
        # Clouded late-day backdrop, separate from overcast lighting.
        nt=s.world.node_tree
        def node(t):return nt.nodes.new('ShaderNode'+t)
        tex=node('TexCoord');mapping=node('VectorMath');mapping.operation='MULTIPLY'
        mapping.inputs[1].default_value=(1,1,3.3);nt.links.new(tex.outputs['Normal'],mapping.inputs[0])
        noise=node('TexNoise');noise.inputs['Scale'].default_value=3;noise.inputs['Detail'].default_value=6
        nt.links.new(mapping.outputs[0],noise.inputs['Vector'])
        ramp=node('ValToRGB');ramp.color_ramp.elements[0].position=.27;ramp.color_ramp.elements[1].position=.69
        ramp.color_ramp.elements[0].color=(.25,.30,.35,1);ramp.color_ramp.elements[1].color=(1.28,1.17,1.0,1)
        nt.links.new(noise.outputs[0],ramp.inputs[0]);lp=node('LightPath');mx=node('MixRGB')
        nt.links.new(lp.outputs[0],mx.inputs[0]);mx.inputs[1].default_value=(.55,.63,.72,1)
        nt.links.new(ramp.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],bg.inputs[0])
    sun=add('Winter sun',bpy.data.lights.new('Sun','SUN'))
    sun.data.energy=3.5 if sheet else 4.2;sun.data.angle=rd(13 if sheet else 4);sun.data.color=(1,.86,.65)
    sun.rotation_euler=V((-.9,.65,-1.15) if sheet else (-.76,.65,-.52)).to_track_quat('-Z','Y').to_euler()
    cam=add('Camera',bpy.data.cameras.new('Camera'));s.camera=cam
    cam.data.clip_start=.01
    if sheet:
        s.render.resolution_x=660;s.render.resolution_y=462;s.cycles.samples=7
        cam.data.type='ORTHO'
        bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.001))
        base=bpy.context.object
        mat=bpy.data.materials.new('Base');mat.use_nodes=True;next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0].default_value=(.22,.228,.217,1);base.data.materials.append(mat)
    else:
        s.render.resolution_x=2048;s.render.resolution_y=1152;s.cycles.samples=24
        if 'draft' in args:s.render.resolution_percentage=58;s.cycles.samples=5
def render(fname):
    s.render.filepath=str(here.parent/'Renders'/('dress_'+fname+'.jpg'))
    bpy.ops.render.render(write_still=True)
def sheet():
    setup(True)
    for name in book:
        if len(args)>1 and name not in args:continue
        angle,pitch={'Bench':(-26,39),'Brass':(-18,60),'Spill':(-18,62),'Coil':(-28,50),'Paint':(-59,67),'Drain':(-23,53),'Board':(-13,10),'Sign':(-15,12),'Jack':(-65,22),'Tea':(-20,32),'Tarp':(-39,25),'Chair':(-36,24),'Bucket':(-23,16),'Broken':(-33,40)}.get(name,(-29,22))
        o=instance('Dress_'+name,0,0)
        bpy.context.view_layer.update()
        pts=[o.matrix_world@p.co for p in o.data.vertices]
        a=rd(angle);e=rd(pitch);u=V((cos(a)*cos(e),sin(a)*cos(e),sin(e)))
        rot=(-u).to_track_quat('-Z','Y');view=rot.inverted()
        vp=[view@p for p in pts];lo,hi=[V(tuple(fn(p[i] for p in vp) for i in range(3))) for fn in (min,max)]
        c=rot@((lo+hi)*.5);cam.location=c+u*6;cam.rotation_euler=rot.to_euler()
        cam.data.ortho_scale=max(hi.x-lo.x,(hi.y-lo.y)/.7)*1.13
        render('tile_'+name)
        o.hide_render=True
def yard():
    setup(False)
    a=io.mesh('yard',[(-70,-40,0),(.2,-40,0),(.2,40,0),(-70,40,0)],[(0,1,2,3)],[(-17.5,10),(.05,10),(.05,-10),(-17.5,-10)])
    io.apply_maps(a,'Ground_Yard')
    for k in ['Shed','Shed_Glass']:instance(k,-950,-1960,90)
    for k in ['LightMast','LightMast_Lens']:instance(k,-2650,-1700)
    for x,y in [(-1500,-1420),(-1440,-1480),(-3000,-1500),(-2150,-720),(-2170,-792),(-2102,-768)]:instance('Barrel',x,y,x if x in (-1500,-1440,-3000) else 0)
    for x,y in [(-1700,-1560),(-560,-1420)]:instance('Pallet',x,y,y)
    def container(x,y,yaw,z,col):
        o=instance('Container',x,y,yaw,z)
        o.material_slots[0].link='OBJECT';m=cache['Container'].data.materials[0].copy()
        o.material_slots[0].material=m;nt=m.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        mx=nt.nodes.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.85;mx.inputs[2].default_value=col
        nt.links.new(p.inputs[0].links[0].from_socket,mx.inputs[1]);nt.links.new(mx.outputs[0],p.inputs[0])
    cols=[(.34,.12,.07,1),(.12,.22,.2,1),(.42,.31,.10,1),(.17,.2,.27,1)]
    for j in range(6):
        x=-5150+j*640
        container(x,-2330,0,0,cols[(j*14+1)%4])
        if j%3==0:container(x+40,-2345,2,262,cols[((2*j+1)*5+2)%4])
    for i in range(4):
        y=-2200+400*i
        instance('Wall_T1',0,y);instance('Wall_WalkOpen' if i==2 else 'Wall_Walkway',0,y)
    for i in range(2):
        y=-1080+360*i
        instance('Bay',-1500,y);instance('ReadyRack',-285,y);instance('Lift',-215,y)
    for i in [-1,0,1]:
        o=w.box((4.123,.05 if i else 1.1,.16 if i else .08),(-3.5,14+i*.56,.82 if i else .76),w.lib('hazard' if i else 'grey'),.005,1,(0,-math.atan2(160,380),0))
    for item in json.loads((here.parents[1]/'Content/Data/dressing.json').read_text())['items']:
        if item['y']<-490:instance(item['mesh'],item['x'],item['y'],item['yaw'],item['z'],item['scale'])
    for name in ['LightMast_Lens','Shed_Glass']:
        nt=cache[name].data.materials[0].node_tree
        p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        nt.links.new(p.inputs['Base Color'].links[0].from_socket,p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value=2.1
    for label,pos,look,lens in [('office',(-10.29,12.17,1.65),(-9.35,17.55,1.55),21),('returns',(-18.22,13.42,1.65),(-14.85,17.47,1.04),24),('scrap',(-26.33,8.61,1.65),(-18.86,14.84,.68),23),('ramp',(-6.54,11.97,1.65),(-11.53,16.84,1.38),21)]:
        if any(j in args for j in ['office','returns','scrap','ramp']) and label not in args:continue
        cam.location=pos;cam.rotation_euler=(V(look)-V(pos)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
        render(label)
if 'sheet' in args:sheet()
else:yard()

