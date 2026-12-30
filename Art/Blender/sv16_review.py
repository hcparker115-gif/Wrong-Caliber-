"""Assemble reimported FBXs only. The inspection scene packs lighter copies of the production maps."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sv16_audit import *
init16()
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU'
sc.render.threads_mode='FIXED';sc.render.threads=3
sc.cycles.samples=6;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Winter sky');sc.world.color=(.59,.69,.78)
sc.render.image_settings.file_format='PNG'
master={};sets={}
def collection(name):
    global col
    col=bpy.data.collections.new(name);sets[name]=col;sc.collection.children.link(col)
def loc(p):return V((p[0],-p[1],p[2]))*.01
def new(n,data=None,p=O,parent=None):
    o=bpy.data.objects.new(n,data);col.objects.link(o);o.parent=parent;o.location=loc(p)
    if data is None:o.empty_display_size=.053
    return o
def proto(k):
    if k not in master:
        n='SV_'+k if k in models else k
        a=h.load(n)
        a.name=n
        for ref in list(a.users_collection):ref.objects.unlink(a)
        for m in a.data.materials[0].node_tree.nodes:
            if m.type=='TEX_IMAGE' and m.image and m.image.size[0]>768:
                m.image.scale(768,768);m.image.pack()
        if k in models and slide(a).any():
            ids=np.flatnonzero(slide(a))
            a.vertex_groups.new(name='SV_Slide').add(ids.tolist(),1,'REPLACE')
            a.shape_key_add(name='Rest')
            t=a.shape_key_add(name='Sleeve' if kind(k)=='Barrel' else 'Stroke')
            for i in ids:t.data[i].co+=V((.08,0,0) if kind(k)=='Barrel' else (-.025,0,0) if kind(k)=='Action' else (0,0,.017))
            if kind(k)=='Barrel':t.slider_min=-1
        master[k]=a
    return master[k]
def put(k,p=O,parent=None,scale=1):
    o=proto(k).copy();col.objects.link(o);o.parent=parent;o.location=loc(p);o.scale=(scale,)*3;o['part']=k
    return o
def gun(c,pt):
    collection(c)
    group=new(c+'   /   '+titles[c],None,pt)
    fit=builds[c];mount=put(options['Mount'][fit[0]],O,group);frame=put('Frame',(0,0,30),mount)
    for k in items(c,fit):
        if kind(k) in ('Frame','Mount','End'):continue
        o=put(k,position(k),frame)
        if kind(k)=='Barrel':barrel=o
    for y,z in ports[c]:
        end=put(options['End'][fit[-1]],(standard[c],y,z),barrel,.5 if c[0]=='C' else 1)
        if c[0]!='C':
            dr=end.driver_add('location',0).driver
            var=dr.variables.new();var.name='stroke';ref=var.targets[0]
            ref.id_type='KEY';ref.id=barrel.data.shape_keys;ref.data_path='key_blocks["Sleeve"].value'
            dr.expression=f'{standard[c]/100} + stroke * 0.08'
    return group
def ink(n,color):
    m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=w._hex('#'+color)
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color
    return m
collection('Stage');floor=ink('Washed concrete','bcb8a8');dark=ink('Ink','133237');gold=ink('Orange','bd481d')
def block16(p,d,m):
    o=w.box(V(d)*.01,loc(p),m,0);sc.collection.objects.unlink(o);col.objects.link(o);return o
block16((0,0,-2),(6000,6000,4),floor)
cam=new('Examination',bpy.data.cameras.new('Still'));sc.camera=cam;cam.data.clip_end=200
lights=[]
for pos,power,size,tint in [((.18,.7,1.13),32,.97,(1,.9,.76)),((-.5,-.63,.72),25,.67,(.82,.88,1))]:
    light=bpy.data.lights.new('North window','AREA');light.shape='DISK';light.color=tint
    obj=new('Softbox',light);lights.append((obj,pos,power,size))
font=bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf');font.pack()
def text16(p,string,sz,m):
    data=bpy.data.curves.new(string,'FONT');data.body=string;data.font=font;data.size=sz*.01;data.resolution_u=3
    data.align_x='CENTER';data.align_y='CENTER';data.materials.append(m)
    return new(string,data,p)
def shot(name,k,p,wide,ang=25,up=19,res=(960,600),far=False):
    for n,cc in sets.items():cc.hide_render=n not in ('Stage',k)
    d=V((sin(rd(ang))*cos(rd(up)),-cos(rd(ang))*cos(rd(up)),sin(rd(up))))
    cam.location=loc(p)+d*(10 if far else wide*.023)
    cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP' if far else 'ORTHO';cam.data.ortho_scale=wide*.01;cam.data.angle=rd(75)
    for ob,offset,en,size in lights:
        q=loc(offset)*wide;ob.location=loc(p)+q;ob.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler()
        ob.data.energy=en*(wide*.01)**2;ob.data.size=size*wide*.01
    sc.render.resolution_x,sc.render.resolution_y=res
    sc.render.filepath=str(out/('SV_'+name+'.png'))
    if 'still' in args or k in args:bpy.ops.render.render(write_still=True)
def belt():
    collection('Belt')
    for x in (-100,0,100):
        for n in ('BW_Belt100','BW_Belt100_Surface'):put(n,(x,0,0))
    for x,m in zip((-46,0,46),marks):
        o=put('PacketFlag',(x,0,44.1))
        o.material_slots[0].link='OBJECT';o.material_slots[0].material=proto(m).data.materials[0]
        for j in range(8):
            for sign in (-1,1):put('Ammo_762',(x+sign*11.63,(j-3.5)*1.48,44.1))
    for o in col.objects:o.location.y-=6
    shot('belt','Belt',(0,600,54),163,12,28,(1100,510))
    sc.render.image_settings.color_mode='BW'
    shot('belt_10m','Belt',(0,600,54),190,0,19,(1920,420),True)
    sc.render.image_settings.color_mode='RGB'
def layout():
    collection('Samples')
    for j,k in enumerate([k for k in models if k not in stock+fixtures]):
        a=proto(k)
        x=(j%6-2.5)*98;y=(j//6+1)*85+135
        x-=sum(q[0] for q in a.bound_box)*12.5
        o=put(k,(x,y,-min(q[2] for q in a.bound_box)*100+82))
        block16(((j%6-2.5)*98,y,79),(94,69,6),dark)
        for s in (-1,1):block16(((j%6-2.5)*98+30*s,y,38),(4,54,76),dark)
        text16(((j%6-2.5)*98,y+26,82.1),k.replace('_','  ').upper(),4.2,floor)
    collection('Works')
    put('HandJig',(0,-360,0));put('DieHead',(0,-360,89.5))
    put('ReturnBin',(-225,-360,0));put('ReturnRack',(216,-360,0))
    for i,k in enumerate(('ToolRoll','Angle','Spool','BenchVise','SortGate','PacketFlag')):
        p=((i-2.5)*108,-515,0)
        put('TestStand',p);put(k,(p[0]-(24 if k=='SortGate' else 0),p[1],95.2))
    shot('shop','Works',(0,-360,58),244,36,19,(980,670))
def save():
    for n,cc in sets.items():cc.hide_render=False
    sc.camera.data.type='PERSP';sc.camera.data.lens=40;cam.location=(7,-11,6)
    cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.preferences.filepaths.save_version=0
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            s=area.spaces.active;s.overlay.show_overlays=False;s.region_3d.view_distance=10
            s.region_3d.view_rotation=cam.rotation_euler.to_quaternion();s.shading.color_type='TEXTURE';s.shading.show_cavity=True
    bpy.ops.object.select_all(action='DESELECT')
    bpy.data.orphans_purge(do_recursive=True)
    file=str(out/'SV_Production.blend')
    bpy.ops.wm.save_as_mainfile(filepath=file,compress=True)
    bpy.ops.wm.open_mainfile(filepath=file,load_ui=False)
    assert set(models)<={o.get('part') for o in bpy.context.scene.objects}
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.filepath)
    print('PASS packed scene',len(bpy.context.scene.objects),flush=True)
for j,c in enumerate(titles):
    if 'save' in args or 'still' in args or c in args:
        x=(j//2-1)*208;y=55 if j%2 else -80
        gun(c,(x,y,0))
        text16((x+14,y+41,.08),c+'    /    '+titles[c].upper(),6.4,dark)
        shot('build_'+c,c,(x+13,y,20),128,26 if c!='C2' else 38,20,(960,624))
if 'Belt' in args or 'save' in args or 'still' in args:belt()
if 'save' in args or 'Works' in args or 'still' in args:layout()
if 'save' in args:save()
