"""Read the actual Breakwater FBXs and textures. No game or other assets required.
Run -- --final for full-sized assembly. --review and --audit inspect the shipment.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from city_kit import *
from city import TABLE as CITY
from cart import TABLE as CART
from mathutils.bvhtree import BVHTree
TABLE={**CITY,**CART}
final='--final' in sys.argv
def load(k):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.fbx(filepath=os.path.join(w.EXPORT,k,'SM_'+k+'.fbx'),use_image_search=False)
    a,=bpy.context.selected_objects
    assert len(a.data.materials)==1 and len(a.data.uv_layers)==1 and a.location.length<.00001
    a.name=k
    io.apply_maps(a,k)
    return a
def review():
    for k,(_,angle,focus,radius) in TABLE.items():
        if any(a in TABLE for a in sys.argv) and k not in sys.argv:continue
        w.reset();a=load(k)
        if '--audit' in sys.argv:
            n=4096 if k=='City_Hull' else 2048
            for node in a.data.materials[0].node_tree.nodes:
                if node.type=='TEX_IMAGE':assert tuple(node.image.size)==(n,n)
            assert all(-.00001<=coord<=1.00001 for loop in a.data.uv_layers[0].data for coord in loop.uv)
            assert all(len(f.vertices)==3 for f in a.data.polygons)
            if k=='City_Hull':bay_test(a)
            if k=='City_Trunk_Surface':
                for loop in a.data.loops:
                    v=a.data.vertices[loop.vertex_index].co
                    assert abs(a.data.uv_layers[0].data[loop.index].uv.x+v.x/5)<.00001
            if k=='City_Depot':
                for x,y,z,dx,dy in [(1.6,0,.70,.55,1.3)]+[(-1.95,i*.9,.35,.4,.4) for i in range(-2,3)]:
                    for u in (-1,0,1):
                        for v in (-1,0,1):
                            hit,pos,*_=a.ray_cast((x+u*(dx-.001),y+v*(dy-.001),2.8),(0,0,-1))
                            assert hit and abs(pos.z-z)<.001,(x,y,pos)
            lo,hi=[tuple(round(f(p[i] for p in a.bound_box),5) for i in range(3)) for f in (min,max)]
            print('CHECKED',k,len(a.data.polygons),lo,hi,flush=True)
        if '--review' in sys.argv:
            if '--reverse' in sys.argv:
                angle=(angle[0]+161,angle[1]+7)
                focus=tuple((min(p[i] for p in a.bound_box)+max(p[i] for p in a.bound_box))*.5 for i in range(3))
            io.show(a,k,angle,focus,radius)
def person(l):
    # A 1.8 m yard worker in coveralls, boots and a hard hat. Proof only.
    m=group()
    for s in S:
        x=s*.067
        B((.276,.127,.112),(x+.042,.127*s,.056),'black',.032,seg=3)
        rod((x,.127*s,.074),(x+.034,.12*s,.51),.074,'slate',14,.091)
        rod((x+.034,.12*s,.50),(0,.094*s,.938),.102,'slate',14,.112)
        rod((-.004,.212*s,1.387),(-.039,.265*s,1.106),.087,'orange',14,.063)
        rod((-.039,.265*s,1.108),(.117,.269*s,.912),.072,'orange',14,.052)
        rod((.117,.269*s,.915),(.134,.268*s,.794),.056,'black')
        rod((x+.007,.124*s,.232),(x+.011,.124*s,.266),.086,'cream')
    B((.278,.386,.295),(0,0,.94),'slate',.07,seg=3)
    B((.272,.382,.518),(0,0,1.232),'orange',.069,seg=3,taper=(1.1,1.23))
    for z in (1.062,1.273):B((.301,.448,.05),(0,0,z),'cream',.022,seg=3)
    B((.294,.42,.068),(0,0,.995),'black',.023,seg=3)
    C(.082,.191,(0,0,1.525),'black')
    B((.215,.181,.226),(.033,0,1.618),'wood',.059,seg=4)
    B((.229,.195,.074),(.039,0,1.644),'black',.025,seg=3)
    C(.155,.023,(.043,0,1.706),'yellow','Z',24)
    L([(0,1.699),(.125,1.699),(.119,1.761),(.072,1.8),(0,1.8)],(.022,0,0),'yellow')
    move(m,l,(0,0,-1.27))
    for a in bpy.context.scene.objects:
        if a.as_pointer() not in m:a.data.materials.append(w.lib(a['swatch'] if a['swatch'] in w.SURFACES else {'slate':'grey','black':'rubber','cream':'concrete','yellow':'hazard'}[a['swatch']]))
def contacts():
    w.reset()
    db={k:load(k) for k in ('City_Hull','City_Track','Cart_Body','Cart_Wheel','City_Trunk','City_Trunk_Surface','City_Shoe')}
    def tree(k,l=(0,0,0),pitch=0):
        me=db[k].data
        mat=Matrix.Translation(l)@Matrix.Rotation(pitch,4,'Y')
        verts=[mat@v.co for v in me.vertices];faces=[f.vertices[:] for f in me.polygons]
        return BVHTree.FromPolygons(verts,faces,all_triangles=True),verts,faces
    def check(k,a,b):
        overlap=a[0].overlap(b[0])
        pts=[a[1][p] for i,j in overlap for p in a[2][i]]
        print('FIT',k,len(overlap),[[round(fn(v[t] for v in pts),3) for t in range(3)] for fn in (min,max)] if pts else '',flush=True)
    hull=tree('City_Hull');cart=tree('Cart_Body')
    for x in S:
        for y in S:
            check('track %d %d'%(x,y),tree('City_Track',(7.4*x,6.6*y,-.001)),hull)
            check('wheel %d %d'%(x,y),tree('Cart_Wheel',(1.12*x,.76*y,.38)),cart)
        l=(12,4.4*x,1.6)
        check('belt on hull',tree('City_Trunk_Surface',l),hull)
        check('shoe on hull',tree('City_Shoe',l),hull)
        check('lifted shoe',tree('City_Shoe',l,-radians(24)),hull)
        check('belt/frame',tree('City_Trunk_Surface',l),tree('City_Trunk',l))
def assembly():
    w.reset();s=bpy.context.scene;db={k:load(k) for k in TABLE}
    def place(k,l,yaw=0):
        a=db[k].copy();bpy.context.collection.objects.link(a);a.location=l;a.rotation_euler.z=yaw;return a
    place('City_Hull',(0,0,0));place('City_House',(9.4,0,4.2));place('City_Depot',(2.5,0,4.2))
    place('City_Bench',(-2.5,7.2,4.2),-pi/2)
    place('City_Stairs',(-12,0,4.2));place('City_Ramp',(-1,-8,.9))
    for t in S:
        for u in S:place('City_Track',(7.4*t,6.6*u,0))
        for k in ('City_Shoe','City_Trunk','City_Trunk_Surface'):place(k,(12,4.4*t,1.6))
    for x in (-8.8,-5.79,5.48,8.49):place('City_Panel',(x,-7.595,4.2),-pi/2)
    for y in (-4.97,4.97):place('City_Panel',(-11.65,y,4.2),pi)
    for x in (-8.85,5.61):place('City_Stand',(x,-6.53,4.2))
    car=V((4.5,-14.7,0));rot=2.22
    def at(q):return car+Matrix.Rotation(rot,3,'Z')@V(q)
    place('Cart_Body',car,rot);place('Cart_Steer',at((.28,0,1.12)),rot)
    for t in S:
        for u in S:place('Cart_Wheel',at((1.12*t,.76*u,.38)),rot)
    for a in db.values():bpy.data.objects.remove(a,do_unlink=True)
    person((-3.32,-3.47,4.2))
    # Low afternoon sun, blue skylight and raking warm fill on the garage.
    world=s.world=bpy.data.worlds.new('Works');world.use_nodes=True
    nt=world.node_tree;bg=nt.nodes['Background'];bg.inputs[1].default_value=.66
    sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Generated'],sep.inputs[0])
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    inv=nt.nodes.new('ShaderNodeMath');inv.operation='MULTIPLY';inv.inputs[1].default_value=-2.6
    nt.links.new(sep.outputs[2],inv.inputs[0]);nt.links.new(inv.outputs[0],ramp.inputs[0])
    ramp.color_ramp.elements[0].color=(1.15,1.10,.98,1);ramp.color_ramp.elements[1].color=(.27,.4,.64,1)
    nt.links.new(ramp.outputs[0],bg.inputs[0]);s.view_settings.exposure=.48
    # Low cloud across the horizon, generated in world space.
    vec=nt.nodes.new('ShaderNodeTexCoord').outputs['Normal']
    scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(2.5,2.5,12);nt.links.new(vec,scale.inputs[0])
    cloud=nt.nodes.new('ShaderNodeTexNoise');cloud.inputs['Scale'].default_value=1.25
    cloud.inputs['Detail'].default_value=6;nt.links.new(scale.outputs[0],cloud.inputs[0])
    tint=nt.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY'
    nt.links.new(cloud.outputs[0],tint.inputs[0]);nt.links.new(ramp.outputs[0],tint.inputs[1])
    tint.inputs[2].default_value=(.41,.54,.68,1);nt.links.new(tint.outputs[0],bg.inputs[0])
    floor=w.mat('hardstand','#645e55',.78,wear_amt=.12,wear_metal=0.,bump=.6,var=.33,edge=.024,scale=.15)
    w.box((1500,1500,.14),(0,0,-.071),floor,0)
    def light(k,loc,target,en,size,color):
        d=bpy.data.lights.new('fixture',k);d.energy=en;d.color=color
        if k=='SUN':d.angle=size
        else:d.shape='DISK';d.size=size
        a=bpy.data.objects.new('fixture',d);bpy.context.collection.objects.link(a);a.location=loc
        a.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler()
    light('SUN',(12,-8,15),(0,0,0),3.4,.13,(1,.839,.686))
    light('AREA',(-13,7,17),(1,0,2),3000,10,(.77,.85,1))
    light('AREA',(-1,-6.71,3.68),(-1,-5.5,.9),114,1.3,(1,.52,.21))
    cam=bpy.data.objects.new('proof',bpy.data.cameras.new('proof'));s.camera=cam;bpy.context.collection.objects.link(cam)
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
    s.cycles.samples=16 if final else 4;s.cycles.max_bounces=4
    def shot(name,eye,target,lens):
        cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=lens;cam.data.clip_start=.026;cam.data.clip_end=1500
        s.render.resolution_x,s.render.resolution_y=(1920,1080) if final else (896,504)
        s.render.filepath=os.path.join(w.RENDERS,'city_'+name+'.jpg');bpy.ops.render.render(write_still=True)
    shot('assembled',(32,-42,14.3),(2.62,-.90,2.54),50)
    shot('deck',(-2.661,-5.95,5.86),(4.23,-1.522,5.11),18)
    shot('seat',at((-.25,0,1.50)),at((8,0,-.43)),16)
    if '--reverse' in sys.argv or '--ship' in sys.argv or '--refresh' in sys.argv:shot('stern',(-36,29,22),(-1,0,2.13),43)
if __name__=='__main__':
    if '--refresh' in sys.argv:
        run({k:TABLE[k] for k in TABLE if k in sys.argv})
        review()
        assembly()
    elif '--ship' in sys.argv:
        run({k:TABLE[k] for k in TABLE if k in sys.argv})
        contacts()
        sys.argv[:]=[a for a in sys.argv if a not in TABLE]
        assembly()
        review()
    elif '--rebuild' in sys.argv:
        run({k:TABLE[k] for k in TABLE if k in sys.argv})
        contacts()
    elif '--audit' in sys.argv or '--review' in sys.argv:review()
    elif '--contacts' in sys.argv:contacts()
    else:assembly()
