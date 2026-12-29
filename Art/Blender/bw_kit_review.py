"""Reimport finished meshes, stage the five refits on frames 1-5, audit and photograph.
blender -b --factory-startup -P Art/Blender/bw_kit_review.py -- D [draft|detail|save]
"""
import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bw_kit import *
args=sys.argv[sys.argv.index('--')+1:];batch=args[0];draft='draft' in args
proof=art/'Renders';w.reset();sc=bpy.context.scene
sc.frame_start=1;sc.frame_end=5;sc.render.fps=1
sc.world=bpy.data.worlds.new('Overcast');sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.57,.637,.74,1)
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.75
sc.cycles.samples=3 if draft else 6;sc.cycles.max_bounces=2;sc.cycles.use_adaptive_sampling=False
sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94
sc.render.use_persistent_data=True;sc.view_settings.exposure=.47
sc.render.use_simplify=True;sc.cycles.texture_limit_render='1024' if draft else '2048'
sc.cycles.texture_limit='1024'
db={};inst=[]
def get(k):
    if k not in db:
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.fbx(filepath=str(art/'Export'/k/('SM_'+k+'.fbx')),use_image_search=False)
        o,=bpy.context.selected_objects
        o.data.transform(o.matrix_world);io.apply_maps(o,k);db[k]=o.data
        nt=o.data.materials[0].node_tree
        nt.nodes.active=next(node for node in nt.nodes if node.type=='TEX_IMAGE' and 'BaseColor' in node.image.name)
        bpy.data.objects.remove(o,do_unlink=True)
    return db[k]
def put(k,p=(0,0,0),a=0,b=0,start=1,end=5):
    if not k.startswith(('Auto_','City_','EmpWater_')):k='BW_'+k
    o=bpy.data.objects.new(k,get(k));o.location=p;o.rotation_euler=(0,b,a)
    coll.objects.link(o);inst.append((o,start,end))
    if (start,end)!=(1,5):
        for t,v in [(start-1,True),(start,False),(end,False),(end+1,True)]:
            for prop in ('hide_render','hide_viewport'):
                setattr(o,prop,v);o.keyframe_insert(data_path=prop,frame=t)
    return o
def section(name):
    global coll
    coll=bpy.data.collections.new(name);sc.collection.children.link(coll)
def track(d):
    d%=6+tau*1.3
    if d<3:return V((d-1.5,0,2.8)),0
    d-=3
    if d<pi*1.3:a=d/1.3;x=1.5
    elif d<pi*1.3+3:return V((1.5-(d-pi*1.3),0,.2)),pi
    else:a=(d-3)/1.3;x=-1.5
    return V((x+1.3*sin(a),0,1.5+1.3*cos(a))),a
def base():
    section('01  /  Hull and rigging')
    for k in ['Hull','PadArm','Intake_L','Intake_R','Intake_L_Surface','Intake_R_Surface']:put(k)
    put('City_House',(5.56,0,4.2));put('City_Depot',(-1.17,0,4.2));put('City_Pad',(-14.2,0,4.2),pi/2)
    for s in S:
        put('City_Shoe',(12,4.4*s,1.6))
        put('Station',(0,s*7.35,4.2),s*pi/2)
        for i,k in enumerate(['Base','Yoke','50','Kit2','Kit3']):put('Auto_'+k,(0,s*7.35,5.75+(.3 if i>=2 else 0)),s*pi/2)
    put('Rails_1',end=2);put('Rails_3',start=3,end=3);put('Rails_4',start=4)
    stop=3 if batch=='D' else 5
    put('Stair_1',(-12,-4.46,4.2),end=stop);put('Ramp_1',(-12,0,.92),0,-asin(.92/2.6),end=stop)
    for s in S:
        for t in S:
            section('Drive  /  '+('Starboard' if s<0 else 'Port')+(' aft' if t<0 else ' forward'))
            p=V((6.35*t,5.75*s,0));put('Bogie',p)
            for u in S:
                put('BigWheel',p+V((1.5*u,0,1.5)));put('SmallWheel',p+V((0,0,1.5+u*.78)))
            for i in range(28):
                q,a=track(i*(6+tau*1.3)/28);put('Link',p+q,0,a)
def audit():
    # Pin-to-pin error over a complete moving pitch, tested through both tangent transitions.
    pitch=(6+tau*1.3)/28;err=0
    for j in range(100):
        for i in range(28):
            p,a=track((i+j/100)*pitch);q,b=track((i+1+j/100)*pitch)
            err=max(err,(p+V((cos(a),0,-sin(a)))*.253-q+V((cos(b),0,-sin(b)))*.253).length)
    assert err<.083*.5 and abs(pitch-.506)<.0001
    print('LINK hinge deviation m',err,flush=True)
    link=next(o for o,_,_ in inst if o.name.startswith('BW_Link'))
    count=0
    for shift in steps(0,pitch,8)[:-1]:
        inv=[]
        for i in range(28):
            p,a=track(shift+i*pitch);inv.append((Matrix.Translation(p)@Matrix.Rotation(a,4,'Y')).inverted())
        for i in range(28):
            for j in range(32):
                p,a=track(shift+(i+j/32)*pitch);normal=V((sin(a),0,cos(a)))
                for y in (-.724,0,.724):
                    pt=p+normal*.32+V((0,y,0))
                    assert any(link.ray_cast(m@pt,m.to_3x3()@(-normal),distance=.5)[0] for m in (inv[i],inv[(i+1)%28])),(i,j,y)
                    count+=1
    print('LINK coverage',count,'rays',flush=True)
    for f in range(1,6):
        sc.frame_set(f);bpy.context.view_layer.update()
        pts=[]
        for s in S:
            for dy in steps(-.36,.36,5):
                pts.extend((x,s*6.145+dy) for x in steps(-9.33,9.57,190))
                pts.extend(((-9.33 if s<0 else 9.57)+dy,y) for y in steps(-6.145,6.145,124))
        hits=[];garage=[]
        if f==1:
            hull=next(o for o,lo,hi in inst if o.name=='BW_Hull')
            for x,y in pts:
                assert any(hull.ray_cast((x+dx,y,4.27),(0,0,-1),distance=.105)[0] for dx in (0,-.034,.034)),('floor',x,y)
            print('FLOOR',len(pts),'stepping samples over plate and slats',flush=True)
        stair=next(o for o,lo,hi in inst if lo<=f<=hi and o.name.startswith(('BW_Stair_1','BW_Stair_4')))
        ramp=next(o for o,lo,hi in inst if lo<=f<=hi and o.name.startswith('BW_Ramp_'))
        gap=min((ramp.matrix_world@V(p)).y for p in ramp.bound_box)-max((stair.matrix_world@V(p)).y for p in stair.bound_box)
        assert gap>.5999
        print('RAMP/STEPS',f,round(gap*100,1),'cm clear',flush=True)
        for o,lo,hi in inst:
            if not lo<=f<=hi:continue
            mat=o.matrix_world;iv=mat.inverted();corners=[mat@V(v) for v in o.bound_box]
            a,b=[[fn(p[i] for p in corners) for i in range(3)] for fn in (min,max)]
            if b[2]>4.29 and a[2]<6.22:
                up=iv.to_3x3()@Z
                for x,y in pts:
                    if a[0]<=x<=b[0] and a[1]<=y<=b[1]:
                        h,pt,*_=o.ray_cast(iv@V((x,y,4.29)),up,distance=1.93)
                        if h:hits.append((o.name,tuple(round(j,3) for j in mat@pt)))
            if a[0]<-6 and b[0]>-18 and a[1]<3 and b[1]>-3 and b[2]>.93 and a[2]<3.77 and 'Ramp_' not in o.name:
                for y in steps(-2.99,2.99,60):
                    for z in steps(.931,3.769,29):
                        hit,pt,*_=o.ray_cast(iv@V((-17.99,y,z)),iv.to_3x3()@V((1,0,0)),distance=11.98)
                        if hit:garage.append((o.name,tuple(round(j,3) for j in mat@pt)))
        print('AUDIT',f,len(pts),'walk',len(hits),hits[:2],'garage',len(garage),garage[:2],flush=True)
        if 'strict' in args:assert not hits and not garage
def studio():
    section('Studio  /  cameras and apron')
    def aim(o,p,q):
        o.location=p;o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler();coll.objects.link(o);return o
    for i,(p,power,col) in enumerate([((19,-34,42),4.2,(1,.842,.665)),((-32,18,24),2.13,(.67,.81,1))]):
        l=bpy.data.lights.new('Daylight','SUN');l.energy=power;l.angle=.19;l.color=col
        aim(bpy.data.objects.new('Daylight',l),p,(0,0,0))
    l=bpy.data.lights.new('Workshop','AREA');l.energy=275;l.shape='DISK';l.size=3;l.color=(1,.75,.48)
    aim(bpy.data.objects.new('Workshop',l),(-9,0,3.68),(-9,0,.93))
    floor=w.box((600,600,.1),(0,0,-.053),None,0)
    m=bpy.data.materials.new('Warm grey sweep');m.use_nodes=True
    m.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(.228,.244,.245,1)
    floor.data.materials.append(m);floor.name='Sweep'
    views={'bow':((33,-43,24),(0,0,2.66),51),'stern':((-38,-36,19),(-1.9,0,2.59),49),'walk':((-8.9,-6.19,5.85),(2,-4.66,5.18),23),
    'drive':((10.7,-13,3.33),(6.35,-5.75,1.68),46),'intakes':((-1.2,-6.1,9.84),(3.8,-1.5,5.2),36),'garage':((-22,-5,2.84),(-11.56,0,2.6),33),
    'line':((-8.3,-2.7,6.76),(-5.57,0,4.82),42),'ship':((-10,-6.5,8.35),(-14.34,0,4.95),37),'corner':((15.7,-16.3,9.38),(10.31,-7.49,4.985),39),'under':((12,-14,2.29),(7,-8.29,2.725),47)}
    for k,(p,q,lens) in views.items():
        cam=bpy.data.cameras.new(k);cam.lens=lens;cam.display_size=.37
        cams[k]=aim(bpy.data.objects.new(k,cam),p,q)
def render(label,f,view):
    sc.frame_set(f);sc.camera=cams[view];sc.render.resolution_x,sc.render.resolution_y=(864,486) if draft else (1440,810)
    sc.render.filepath=str(proof/('BW_'+label+'.jpg'))
    bpy.ops.render.render(write_still=True)
def save():
    sc.frame_set(5);sc.camera=cams['bow'];sc.render.use_persistent_data=False
    for i,n in enumerate(['First shift','First line','Full circle','Reverse gear','Corner office'],1):sc.timeline_markers.new(n,frame=i)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.overlay.show_overlays=False;space.region_3d.view_perspective='CAMERA';space.shading.color_type='TEXTURE';space.shading.light='STUDIO'
            space.clip_end=1000;space.region_3d.view_distance=36
    bpy.context.preferences.filepaths.save_version=0
    for im in bpy.data.images:
        if im.source=='FILE' and im.filepath:
            path=bpy.path.abspath(im.filepath)
            assert os.path.isfile(path),path
            im.filepath=bpy.path.relpath(path,start=str(out))
    sc.render.filepath='//../../Renders/BW_Review_'
    sc.render.resolution_x=1600;sc.render.resolution_y=900
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'breakwater-kit.blend'),relative_remap=False,compress=True)
    sc.render.use_persistent_data=True
def belts():
    from bw_kit_b import route
    section('02–03  /  Edge chain')
    def pair(k,p,a,start=2,end=5):
        put(k,p,a,start=start,end=end)
        o=put(k+'_Surface',p,a,start=start,end=end)
        mat=Matrix.Translation(p)@Matrix.Rotation(a,4,'Z')
        rows=route(k);d=o.data
        us=[v.uv.x for v in d.uv_layers.active.data]
        assert abs(max(us)-rows[-1][-1])<.00001 and abs(min(us))<.00001
        def ends(u):
            coords=[mat@d.vertices[l.vertex_index].co for l in d.loops if abs(d.uv_layers.active.data[l.index].uv.x-u)<.00001]
            return sorted({tuple(round(x,5) for x in v) for v in coords})
        return ends(0),ends(max(us))
    ring=[]
    for x,y,n,a in [(-8,5,16,0),(8.5,4.5,9,-pi/2),(8,-5,16,-pi),(-8.5,-4.5,9,pi/2)]:
        def pos(t):return (x+t*cos(a),y+t*sin(a),4.2)
        for i in range(n):ring.append(pair('Edge100',pos(i+.5),a,3))
        ring.append(pair('EdgeTurn',pos(n),a,3))
    def verify(seq):
        for a,b in zip(seq,seq[1:]):
            assert all(min((V(p)-V(q)).length for q in b[0])<.00003 for p in a[1]),(a,b)
    verify(ring+[ring[0]])
    for i in range(10):pair('Edge100',(4.5-i,-5,4.2),pi,2,2)
    for s in S:
        for k in ['Feed','Feed_Window']:put(k,(0,s*5,4.2),s*pi/2,start=2 if s<0 else 3)
    section('Player layout  /  removable example')
    seq=[pair('Belt100',(-4.5,1.5,4.2),pi),pair('BeltLeft',(-5,1.5,4.2),pi),pair('Belt50',(-5.5,.75,4.2),-pi/2),pair('Belt100',(-5.5,0,4.2),-pi/2),pair('BeltRight',(-5.5,-.5,4.2),-pi/2),pair('Belt100',(-6.5,-1,4.2),pi)]
    verify(seq)
    put('BeltEnd',(-7.25,-1,4.2),pi,start=2)
    for k,h in [('Picker',0),('Picker_Head',1.01),('Picker_Lens',1.26)]:put(k,(-5.5,0,4.2+h),-pi/2,start=2)
    put('Chute_A',(-6.25,0,4.2),pi,start=2);put('Chute_B',(-6.55,0,4.2),pi,start=2)
    rise=[pair('Belt100',(-4.5,-2.86,4.2),pi),pair('BeltUp',(-5,-2.86,4.2),pi)]
    verify(rise)
    print('BELTS: 54 ring seams, 5 sample seams, rise and all metric UV lengths passed',flush=True)
def shipments():
    section('Freight  /  three open berths')
    p=V((-14.2,-2.475,4.28))
    put('Dock',p,start=2);put('Dock_Lever',p+V((0,-.55,.96)),0,.37,start=2)
    for i in (-1,0,1):
        q=p+V((i,0,.08))
        if i==1:continue
        put('Crate',q,start=2)
        lid=put('Crate_Lid',q+V((0,.43,.7)),start=2)
        lid.rotation_euler.x=-1.84 if i!=0 else 0
    put('Board',(-15.79,1.46,4.28),start=2)
    put('PartBox',(-13.21,2.197,4.28),start=2)
def refit():
    section('04  /  Stern conversion')
    put('Stair_4',(-12,-4.46,4.2),start=4)
    put('Stair_Gate',(-12,-3.56,4.2),pi/2,start=4)
    put('Ramp_4',(-12,0,.92),0,-asin(.92/5.8),start=4)
    for s in S:
        put('Plough_L' if s==1 else 'Plough_R',start=4)
        for k in ('Reverse_Lamp','Reverse_Lamp_Lens'):put(k,(-9.48,s*7.51,4.2),start=4)
    section('05  /  Corner armour')
    for s in S:
        for t in S:
            p=V((t*11.59,s*7.59,4.2));a=atan2(s,t)
            put('Tub',p,a,start=5)
            for i,k in enumerate(['Mount','Yoke','Gun','Belt','Barrel']):
                put('EmpWater_'+k,p+Z*(1.16 if i<2 else 2.11),a,start=5)
            for k,y,z in [('Base',8,4.2),('Yoke',9.02,3.47),('Gun',9.02,2.95)]:
                put('Down_'+k,(t*7,s*y,z),s*pi/2,start=5)
def main():
    base()
    if batch>='B':belts()
    if batch>='C':shipments()
    if batch>='D':refit()
    audit();studio()
    if 'save' in args:save()
    if 'check' in args:return
    if 'detail' in args:
        for v in dict(A=['bow','garage','intakes','drive','walk'],B=['line','walk'],C=['ship','stern'],D=['corner','garage','stern','under'])[batch]:render(batch+'-detail-'+v,5,v)
    if 'detail' not in args or 'full' in args:
        for f in range(1,6):
            for v in ('bow','stern','walk'):render('%s-%02d-%s'%(batch,f,v),f,v)
cams={}
if __name__=='__main__':main()
