"""Two additive crowd rigs. Use the original rig helpers, pose fitting, VAT baker and verifier.
Blender -b ... -P Art/Blender/sv16_crowd.py -- build (or test, or sheet).
Existing Crowd images, meshes and manifest are never opened for writing.
"""
from pathlib import Path
import sys,ast,types,json,bpy,bmesh,math,numpy as np
from mathutils import Vector as V,Matrix
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import zombie as z
import scenery_io as io
# crowd.py is a script with an unconditional main(). Import its definitions only.
path=here/'crowd.py'
tree=ast.parse(path.read_text(encoding='utf-8-sig'))
assert ast.unparse(tree.body[-1])=='main()'
tree.body.pop()
crowd=types.ModuleType('crowd');crowd.__file__=str(path)
exec(compile(tree,str(path),'exec'),crowd.__dict__)
out=here.parent/'Concepts'/'Salvage'
def armour(o,lod):
    m=o.data.materials[0];z.parts=[]
    for u in o.data.uv_layers.active.data:u.uv.y*=.875
    high=lod==1
    def shell(k,rows,bone,n=10,p=.68):
        a=z.loft('Pressing',rows,n if high else max(6,n//2),m,(1,1,1,1),bone,powr=p)
        a['tile']=k
    shell(0,[(1630,32,0,95,113),(1696,51,0,133,128),(1764,49,0,125,120),(1825,40,0,71,82),(1835,40,0,33,36)],'head',16,.84)
    shell(4,[(1692,55,0,138,134),(1716,55,0,143,134)],'head',16)
    shell(2,[(1562,147,0,43,96),(1585,156,0,55,116),(1698,147,0,58,126)],'head',14,.56)
    shell(0,[(1551,149,0,45,103),(1573,149,0,55,112)],'head',12)
    shell(5,[(1659,199,0,10,95),(1674,195,0,12,100)],'head',10)
    shell(0,[(1020,0,0,129,176),(1120,0,0,152,194),(1370,5,0,167,222),(1456,8,0,136,203),(1496,6,0,97,112)],z.torso_bind,14)
    shell(1,[(1133,143,0,31,136),(1313,151,0,41,181),(1416,132,0,48,152),(1450,126,0,40,95)],z.torso_bind,12,.43)
    shell(3,[(1322,190,0,7,121),(1358,185,0,9,119)],'spine_04',8,.41)
    for s in (-1,1):
        hand=z.side(s);b=z.arm_bind(s)
        shell(1,[(1270,5,s*259,64,70),(1374,14,s*248,110,106),(1460,4,s*236,116,105),(1514,0,s*194,87,87)],b,12)
        shell(3,[(1373,14,s*248,114,109),(1412,8,s*243,119,111)],b,12)
        shell(0,[(936,59,s*296,48,43),(1109,6,s*278,68,60),(1146,4,s*278,61,57)],'lowerarm'+hand,10)
        if high:
            shell(4,[(1614,49,122*s,33,16),(1688,46,123*s,38,20)],'head',8)
            shell(0,[(1005,127,s*107,49,67),(1104,145,s*107,45,65)],'spine_01',8)
            for j in (0,1):
                shell(6,[(1150+61*j,175,s*71,16,72),(1197+61*j,177,s*71,15,71)],z.torso_bind,8)
    for a in z.parts:
        bm=bmesh.new();bm.from_mesh(a.data);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(a.data);bm.free()
        uv=a.data.uv_layers.new(name=o.data.uv_layers.active.name)
        pos=np.array([v.co[:] for v in a.data.vertices])
        uvw=(pos-pos.min(0))/np.maximum(np.ptp(pos,axis=0),1.e-6)
        for f in a.data.polygons:
            axes=[i for i in range(3) if i!=np.argmax(np.abs(f.normal))]
            for i in f.loop_indices:
                u,v=uvw[a.data.loops[i].vertex_index,axes]
                uv.data[i].uv=((a['tile']+.05+.90*u)/8,(7.05+.90*v)/8)
    z.join([o]+z.parts,o.name)
    assert len(o.data.materials)==1
def bloat(o):
    # Sculpt both LODs in the same bind space, retaining skin weights, boots and head height.
    for v in o.data.vertices:
        x,y,h=v.co
        trunk=z.g(h-1.127,.256);chest=z.g(h-1.352,.199)
        limb=z.step(abs(y),.195,.242)
        width=(.59*trunk+.27*chest)*(1-limb)+limb*(.28*trunk+.14*chest)
        face=z.g(h-1.615,.086)
        v.co.y*=1+width+.18*face
        v.co.x+=((.38*trunk+.1*chest)*x+.018*trunk)*(1-limb)+.021*trunk*limb
        v.co.z-=.043*trunk*z.step(x,0,.15)*(1-limb)
    o.data.update()
def make(src,dst):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=30;sc.unit_settings.system='METRIC'
    with bpy.data.libraries.load(str(crowd.SRC/f'Zombie_{src}.blend')) as (_,lib):
        lib.objects=['Armature',f'Zombie_{src}_LOD1',f'Zombie_{src}_LOD2']
    arm,*lods=lib.objects
    for o in lib.objects:
        sc.collection.objects.link(o);o.hide_set(False);o.hide_render=False
    arm.animation_data_clear()
    for a in bpy.data.actions:a.name='Source '+a.name;a.use_fake_user=False
    for j,o in enumerate(lods,1):
        o.name=f'Zombie_{dst}_LOD{j}'
        if dst=='E':armour(o,j)
        else:bloat(o)
        io.w.EXPORT=str(crowd.SRC)
        io.apply_maps(o,f'Zombie_{dst}_LOD0')
        assert not any(e.use_edge_sharp for e in o.data.edges)
        print('RIG',o.name,len(o.data.vertices),z.tris(o),o.dimensions[:],flush=True)
    z.settled=None
    actions=z.animate(arm,lods[0])
    arm.animation_data.action=actions[2];sc.frame_set(55)
    for o in lods:
        o.hide_set(False)
        xyz=np.array([p[:] for p in z.posed(o)])
        print('GROUND',o.name,xyz.min(0),xyz.max(0),flush=True)
    arm.animation_data.action=actions[0];sc.frame_set(1)
    lods[1].hide_set(True);lods[1].hide_render=True
    bpy.context.preferences.filepaths.save_version=0
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(crowd.SRC/f'Zombie_{dst}.blend'),compress=True)
def preview():
    sc=bpy.context.scene;sc.world=bpy.data.worlds.new('Overcast');sc.world.color=(.62,.7,.8)
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=5;sc.cycles.use_denoising=True;sc.cycles.max_bounces=2
    sc.render.threads_mode='FIXED';sc.render.threads=3;sc.view_settings.view_transform='AgX'
    sc.view_settings.exposure=.7
    def link(n,data,p):
        o=bpy.data.objects.new(n,data);sc.collection.objects.link(o);o.location=p;return o
    for j,(v,lod,frame,o) in enumerate(crowd.samples):
        if frame not in (0,1):continue
        sc.collection.objects.link(o)
        x=(0 if v=='E' else 4)+(lod-1)*2+frame
        o.location.x=(x-3.5)*1.25
        o.rotation_euler.z=math.radians(-73 if not frame else -24)
    for p,energy,c in [((-4,-4,6),680,(1,.92,.78)),((3,1,4),440,(.75,.91,1))]:
        d=bpy.data.lights.new('Softbox','AREA');d.shape='DISK';d.size=5;d.energy=energy;d.color=c
        o=link('Light',d,p);o.rotation_euler=(-V(p)).to_track_quat('-Z','Y').to_euler()
    cam=sc.camera=link('Inspection',bpy.data.cameras.new('Camera'),(0,-15,.94))
    cam.rotation_euler.x=math.pi/2;cam.data.type='ORTHO';cam.data.ortho_scale=10.5
    sc.render.resolution_x=1600;sc.render.resolution_y=350;sc.render.image_settings.file_format='PNG'
    sc.render.filepath=str(out/'SV_walkers.png');bpy.ops.render.render(write_still=True)
    cam.location.y=-40;cam.data.type='PERSP';cam.data.angle=math.radians(75)
    sc.render.resolution_x=1920;sc.render.resolution_y=240
    sc.render.filepath=str(out/'SV_walkers_40m.png');bpy.ops.render.render(write_still=True)
if crowd.MODE=='build':
    for src,dst in [('C','E'),('B','F')]:make(src,dst)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30
report=dict(meshes=[item for v in 'EF' for item in crowd.bake(v)])
manifest=crowd.OUT/'crowd_sv16.json'
if crowd.MODE=='build':manifest.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
else:assert report==json.loads(manifest.read_text())
if crowd.MODE!='test':preview()
