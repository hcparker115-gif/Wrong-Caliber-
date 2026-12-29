"""Bake the saved Zombie rigs to static FBX + signed RGB16F vertex textures.
Pivot stays at the source floor between boots, +X forward, metres in Blender.
blender -b --factory-startup -noaudio --python-exit-code 1 -P crowd.py
Append -- test to check disk assets without writing, or -- sheet to re-render.
"""
from pathlib import Path
import sys, json, struct, math
import bpy
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import wckit as kit

OUT = Path(kit.EXPORT)/'Crowd'
SRC = OUT.parent/'Zombie'
OUT.mkdir(exist_ok=True)
MODE = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'build'
assert MODE in ('build','test','sheet','draft')
AXES = np.array([1,-1,1],np.float32)
FPS = 15
CLIPS = [('Shamble',24,True),('ReachOverWall',30,True),('Fall',28,False)]
FRAMES = sum(n for _,n,_ in CLIPS)
samples = []

def read_attr(seq, name, width, dtype=np.float32):
    a = np.empty(len(seq)*width,dtype)
    seq.foreach_get(name,a)
    return a.reshape(len(seq),width)

def save_exr(path,rgb):
    # Uncompressed scanline EXR. No display transform, alpha premultiply or
    # implicit origin conversion. File row zero is Texture2D.Load's top row.
    h,w,c = rgb.shape
    assert c==3 and w<=8192 and np.isfinite(rgb).all()
    pack = struct.pack
    def attr(name,typ,data):
        return name+b'\0'+typ+b'\0'+pack('<I',len(data))+data
    channels = b''.join(bytes([k,0])+pack('<i4xii',1,1,1) for k in b'BGR')+b'\0'
    window = pack('<4i',0,0,w-1,h-1)
    hdr = (pack('<II',20000630,2)+attr(b'channels',b'chlist',channels)
           +attr(b'compression',b'compression',b'\0')
           +attr(b'dataWindow',b'box2i',window)+attr(b'displayWindow',b'box2i',window)
           +attr(b'lineOrder',b'lineOrder',b'\0')+attr(b'pixelAspectRatio',b'float',pack('<f',1))
           +attr(b'screenWindowCenter',b'v2f',bytes(8))
           +attr(b'screenWindowWidth',b'float',pack('<f',1))+b'\0')
    with path.open('wb') as f:
        f.write(hdr)
        f.write((np.arange(h,dtype='<u8')*(8+6*w)+len(hdr)+8*h).tobytes())
        for i,row in enumerate(rgb):
            f.write(pack('<ii',i,6*w))
            f.write(row[:,::-1].T.astype('<f2').tobytes())

def load_exr(path,w):
    im = bpy.data.images.load(str(path),check_existing=False)
    im.colorspace_settings.name = 'Non-Color'
    assert tuple(im.size)==(w,FRAMES)
    a = np.empty(w*FRAMES*4,np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(FRAMES,w,4)[::-1,:,:3].copy()

def sample_rig(ob,arm,actions):
    me = ob.data
    assert not me.has_custom_normals and not any(e.use_edge_sharp for e in me.edges) and len(me.uv_layers)==1
    corners = read_attr(me.loops,'vertex_index',1,np.int32).reshape(-1,3)
    # Decimation can leave loose points or collapsed faces. Retain source
    # order, including distinct points at coincident positions.
    assert len(me.polygons)==len(corners)
    valid = np.all(corners!=np.roll(corners,1,axis=1),axis=1)
    # FBX readers discard duplicate faces, so remove them before serialization.
    unique = np.unique(np.sort(corners,axis=1),axis=0,return_index=True)[1]
    valid &= np.isin(np.arange(len(corners)),unique)
    # D has flat badge faces. Give each flat corner its own normal texel.
    flat = np.array([not f.use_smooth for f in me.polygons])
    face_key = np.where(flat,np.arange(len(flat))+1,0)
    pairs = np.column_stack((corners[valid].ravel(),np.repeat(face_key[valid],3)))
    keys,first,tri = np.unique(pairs,axis=0,return_index=True,return_inverse=True)
    ids = keys[:,0]
    loops = np.arange(len(me.loops)).reshape(-1,3)[valid].ravel()[first]
    tri = tri.reshape(-1,3)
    uv = read_attr(me.uv_layers[0].uv,'vector',2).reshape(-1,3,2)[valid].reshape(-1,2)
    coords,normals,boots = [],[],[]
    for clip,count,loop in CLIPS:
        act = actions[clip]
        assert tuple(act.frame_range)==(1,1+2*(count-int(not loop)))
        arm.animation_data_create().action = act
        arm.animation_data.action_slot = act.slots[0]
        for i in range(count):
            bpy.context.scene.frame_set(1+2*i)
            ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            coords.append(read_attr(ev.data.vertices,'co',3)[ids])
            normals.append(read_attr(ev.data.corner_normals,'vector',3)[loops])
            if clip=='Shamble':
                boots.append([arm.pose.bones['foot_'+side].head.x*100 for side in ('l','r')])
    # Positive retreat of the supporting ankle, switching at the stride extrema.
    # The other ankle is swinging forward. Sum both half strides including wrap.
    dx = np.array(boots)-np.roll(boots,-1,axis=0)
    travel = np.r_[0,np.cumsum(dx.max(axis=1))]
    assert np.all(np.diff(travel)>0)
    xyz = np.array(coords)
    assert abs(xyz[0,:,2].min())<.005 and xyz[-1,:,2].max()<.5
    assert abs(xyz[-1,:,2].min())<.012 and np.max(abs(xyz[-1]-xyz[-3]))<.0001
    normals = np.array(normals)
    # Back-to-back faces in the source decimation sometimes cancel to zero.
    # Rebuild those points for the whole clip on the cleaned topology so
    # they never alternate between unrelated normals on successive frames.
    ambiguous = np.flatnonzero((np.linalg.norm(normals,axis=2)<.99).any(axis=0))
    for idx in ambiguous:
        incident = tri[np.any(tri==idx,axis=1)]
        a,b,c = (xyz[:,col].astype(np.float64) for col in incident.T)
        faces = np.cross(b-a,c-a)
        direction = faces.sum(axis=1)
        areas = np.linalg.norm(faces,axis=2)
        reference = faces[:,np.argmax(np.median(areas,axis=0))]
        singular = np.linalg.norm(direction,axis=1)<1e-5*areas.sum(axis=1)
        direction[singular] = reference[singular]
        length = np.linalg.norm(direction,axis=1)
        assert length.min()>1e-14, (idx,incident)
        normals[:,idx] = direction/length[:,None]
    return xyz,normals,tri,uv,travel

def export_mesh(path,rest,tri,uv,material,rest_normals):
    me = bpy.data.meshes.new(path.stem)
    me.from_pydata(rest.tolist(),[],tri.tolist(),shade_flat=False)
    me.update()
    me.materials.append(material)
    me.normals_split_custom_set_from_vertices(rest_normals.tolist())
    me.uv_layers.new(name='UVMap').uv.foreach_set('vector',uv.flatten())
    vat = np.full((tri.size,2),.5,np.float32)
    vat[:,0] = (tri.flatten()+.5)/len(rest)
    me.uv_layers.new(name='VAT',do_init=False).uv.foreach_set('vector',vat.ravel())
    me.uv_layers.active_index = 0
    me.uv_layers[0].active_render = True
    ob = bpy.data.objects.new(path.stem,me)
    bpy.context.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(filepath=str(path),object_types={'MESH'},use_selection=True,
        axis_forward='-Y',axis_up='Z',use_mesh_modifiers=False,bake_anim=False,
        apply_scale_options='FBX_SCALE_ALL',mesh_smooth_type='FACE',path_mode='RELATIVE')
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.meshes.remove(me)

def verify(path,pfile,nfile,xyz,normals,tri,uv,mat,variant,lod):
    # Reimport rather than trusting the arrays supplied to the FBX/EXR writers.
    w = xyz.shape[1]
    pos = load_exr(pfile,w)
    nrm = load_exr(nfile,w)
    bpy.ops.import_scene.fbx(filepath=str(path),use_anim=False,use_image_search=False)
    ob, = bpy.context.selected_objects
    me = ob.data
    assert len(me.uv_layers)==2 and me.uv_layers[1].name=='VAT'
    indices = read_attr(me.loops,'vertex_index',1,np.int32).ravel()
    u = read_attr(me.uv_layers[1].uv,'vector',2)[:,0]
    texels = np.floor(u*w).astype(int)
    assert np.max(abs(u*w-texels-.5))<.002 and np.array_equal(texels,tri.ravel())
    assert np.max(abs(read_attr(me.uv_layers[0].uv,'vector',2)-uv))<1e-5
    # All wedges, including any seams, must read the right rest point.
    rest = read_attr(me.vertices,'co',3)
    matrix = np.array(ob.matrix_world,dtype=np.float32)
    rest = rest@matrix[:3,:3].T+matrix[:3,3]
    assert np.max(abs(rest[indices]-xyz[0,texels]))<1e-5
    lookup = np.full(len(rest),-1,int)
    lookup[indices] = texels
    assert np.all(lookup>=0) and np.array_equal(lookup[indices],texels)
    recon = rest[None]*100 + pos[:,lookup]*AXES
    err = np.linalg.norm(recon-xyz[:,lookup]*100,axis=2)
    ne = np.linalg.norm(nrm*AXES-normals,axis=2)
    assert np.max(abs(np.linalg.norm(nrm,axis=2)-1))<.001
    assert err.max()<.5 and ne.max()<.001 and not pos[0].any(), (err.max(),ne.max())
    if MODE!='test':
        for j,frame in enumerate((4,32,65,81)):
            m = me.copy()
            m.materials.clear()
            m.materials.append(mat)
            m.vertices.foreach_set('co',(recon[frame]*.01).flatten())
            m.update()
            m.normals_split_custom_set_from_vertices((nrm[frame,lookup]*AXES).tolist())
            samples.append((variant,lod,j,bpy.data.objects.new(path.stem+str(frame),m)))
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.meshes.remove(me)
    return dict(max_error_cm=float(err.max()),max_normal_vector_error=float(ne.max()),
                checked_vertex_frames=int(err.size),triangles=len(tri))

def bake(v):
    name = 'Zombie_'+v
    with bpy.data.libraries.load(str(SRC/(name+'.blend'))) as (_,dst):
        dst.objects = ['Armature',name+'_LOD1',name+'_LOD2']
        dst.actions = ['A_Zombie_'+c for c,_,_ in CLIPS]
    arm,*meshes = dst.objects
    for ob in dst.objects:
        bpy.context.collection.objects.link(ob)
        ob.hide_set(False)
    for lod,ob in enumerate(meshes,1):
        stem = 'Crowd_'+v+'_LOD'+str(lod)
        path = OUT/('SM_'+stem+'.fbx')
        pfile,nfile = [OUT/('T_'+stem+'_'+tag+'.exr') for tag in ('Pos','Nrm')]
        xyz,norm,tri,uv,travel = sample_rig(ob,arm,dict(zip([c for c,_,_ in CLIPS],dst.actions)))
        w = xyz.shape[1]
        assert w<=8192
        mat = ob.data.materials[0]
        offsets = (xyz-xyz[0])*100*AXES
        if MODE=='build':
            export_mesh(path,xyz[0],tri,uv,mat,norm[0])
            save_exr(pfile,offsets)
            save_exr(nfile,norm*AXES)
        qa = verify(path,pfile,nfile,xyz,norm,tri,uv,mat,v,lod)
        print(path.stem,w,qa,flush=True)
        clips = []
        first = 0
        for clip,count,loop in CLIPS:
            entry = dict(name=clip,first_frame=first,frame_count=count,fps=FPS,loop=loop)
            if first==0:
                entry.update(ground_speed_cm_s=round(travel[-1]*FPS/count,5),
                             distance_cm=travel.round(5).tolist())
            clips.append(entry)
            first += count
        yield dict(mesh=path.name,position=pfile.name,normal=nfile.name,width=w,height=FRAMES,
                   rows_per_frame=1,animations=clips,qa=qa,
                   bounds_min_cm=(xyz*AXES*100).min(axis=(0,1)).tolist(),
                   bounds_max_cm=(xyz*AXES*100).max(axis=(0,1)).tolist(),
                   max_offset_cm=float(np.linalg.norm(offsets,axis=2).max()))
    for ob in dst.objects:
        bpy.data.objects.remove(ob,do_unlink=True)

def main():
    kit.reset()
    bpy.context.scene.render.fps = 30
    report = dict(meshes=[item for v in 'ABCD' for item in bake(v)])
    manifest = OUT/'crowd.json'
    if MODE=='build':
        manifest.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    else:
        assert json.loads(manifest.read_text())==report
    if MODE!='test':
        sheet()


def sheet():
    # An orthographic contact sheet built from the imported FBXs and disk EXRs.
    scene = bpy.context.scene
    def link(name,data):
        ob = bpy.data.objects.new(name,data)
        scene.collection.objects.link(ob)
        return ob
    def ink(name,color):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        n = m.node_tree.nodes.new('ShaderNodeEmission')
        n.inputs[0].default_value = (*color,1)
        m.node_tree.links.new(n.outputs[0],m.node_tree.nodes['Material Output'].inputs[0])
        return m
    def label(x,z,text,size,mat):
        f = bpy.data.curves.new(text,'FONT')
        f.body,f.size,f.align_y = text,size,'CENTER'
        f.materials.append(mat)
        ob = link(text,f)
        ob.rotation_euler.x = math.pi/2
        ob.location = (x,-2,z)
        ob.visible_shadow = False
    def rect(x,z,w,h,mat):
        m = bpy.data.meshes.new('panel')
        m.from_pydata([(x,2,z),(x+w,2,z),(x+w,2,z+h),(x,2,z+h)],[],[(0,1,2,3)])
        m.materials.append(mat)
        link('panel',m).location.y = .15 if mat==base else 0.
    base = ink('Slate',(.013,.019,.023))
    tile = ink('Steel',(.073,.084,.092))
    pale = ink('White',(.8,.84,.83))
    amber = ink('Brass',(.96,.48,.105))
    rect(-1,-1,18,13,base)
    cols = [1.25,2.55,4.12,5.65,7.48,9.36,11.49,13.55]
    label(.23,9.64,'WRONG CALIBER    /    CROWD',.265,pale)
    label(11.5,9.64,'VERTEX ANIMATION    /    15 FPS',.153,amber)
    for j,s in enumerate(['SHAMBLE     04','REACH     32','FALL     65','GROUND     81']):
        label([.66,3.43,6.66,10.58][j],9.19,s,.156,amber)
    for i,v in enumerate('ABCD'):
        z = 6.97-i*2.15
        label(.18,z+.94,v,.3,amber)
        for x,w in [(.59,2.64),(3.33,3.09),(6.52,3.81),(10.43,4.24)]:
            rect(x,z-.06,w,1.927,tile)
        for k,x in enumerate(cols):
            label(x-.16,z-.182,'LOD '+str(k%2+1),.115,pale)
    for variant,lod,j,ob in samples:
        scene.collection.objects.link(ob)
        ob.visible_shadow = False
        z = 6.97-'ABCD'.index(variant)*2.15
        rot = Matrix.Rotation(math.radians([7,8,15,41][j]),4,'X') @ Matrix.Rotation(math.radians([-60,-27,-32,-10][j]),4,'Z')
        coords = np.array([rot@v.co for v in ob.data.vertices])
        width = np.ptp(coords[:,0])
        scale = min(1.,(1.82 if j>=2 else 1.35)/width)
        ob.matrix_world = Matrix.Translation((cols[2*j+lod-1]-(coords[:,0].max()+coords[:,0].min())*.5*scale,
                            0,z-coords[:,2].min()*scale+(.42 if j==3 else .16 if j==2 else 0))) @ rot @ Matrix.Scale(scale,4)
    scene.world = bpy.data.worlds.new('Overcast')
    scene.world.color = (.59,.64,.70)
    for pos,energy,color in [((-6,-12,14),4600,(1,.91,.78)),((17,-10,6),3300,(.76,.86,1)),((7,1,14),1300,(.83,.89,1))]:
        l = bpy.data.lights.new('softbox','AREA')
        l.shape,l.size,l.energy,l.color = 'DISK',7,energy,color
        light = link('softbox',l)
        light.location = pos
        light.rotation_euler = (Vector((5,0,4))-light.location).to_track_quat('-Z','Y').to_euler()
    cam = scene.camera = link('sheet',bpy.data.cameras.new('sheet'))
    cam.data.type,cam.data.ortho_scale = 'ORTHO',14.9
    cam.location = (7.45,-15,5.)
    cam.rotation_euler.x = math.pi/2
    scene.cycles.samples = 4 if MODE=='draft' else 12
    scene.render.resolution_x,scene.render.resolution_y = (1490,1000) if MODE=='draft' else (3576,2400)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 95
    scene.render.filepath = str(Path(kit.RENDERS)/'crowd_check.jpg')
    bpy.ops.render.render(write_still=True)

main()
