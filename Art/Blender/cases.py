"""Spent pickups. Blender -b --factory-startup -noaudio -P cases.py [-- sheet]."""
from pathlib import Path
from math import sin, cos, tau, radians
import sys, shutil
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
import wckit as kit

OUT = Path(kit.EXPORT)
# Case length, rim, shoulder radius/height, neck height/radius and primer.
sizes = {'9mm': (19.15,4.95,4.8,18,19,4.8,2.2),
         '556': (44.7,4.8,4.5,36.5,39.6,3.2,2.16),
         '762': (51.2,6,5.76,39.6,43.5,4.35,2.7),
         '12ga': (70,11.2,10.1,16.2,61,10.1,3.3),
         '50': (99,10.2,9.1,76.5,83.5,7.1,4.59),
         '40mm': (46,22,20.7,44,46,20.2,8.3)}

def scorched(key,kind,length,width):
    m=kit.mat(key,edge=.000035*width,scale=165/width,**kit.SURFACES[kind])
    nt=m.node_tree
    def node(op):return nt.nodes.new('ShaderNode'+op)
    def put(s,v):
        if isinstance(v,bpy.types.NodeSocket):nt.links.new(v,s)
        else:s.default_value=v
    co=node('TexCoord').outputs['Object']
    sep=node('SeparateXYZ');put(sep.inputs[0],co)
    noise=node('TexNoise');put(noise.inputs[0],co);put(noise.inputs['Scale'],1450/width)
    def calc(op,a,b):
        t=node('Math');t.operation=op;put(t.inputs[0],a);put(t.inputs[1],b);return t.outputs[0]
    d=calc('SUBTRACT',length*.001,sep.outputs[2])
    ash=calc('SUBTRACT',calc('MULTIPLY',noise.outputs[0],2.14),calc('MULTIPLY',d,1450/width))
    mask=node('MapRange')
    for i,v in enumerate((ash,-.08,1.13,0.,.91)):put(mask.inputs[i],v)
    p=next(k for k in nt.nodes if k.type=='BSDF_PRINCIPLED')
    for tag,socket,v in [('BC','Base Color',kit._hex('#241b14')),('R','Roughness',.81),('M','Metallic',.05)]:
        mix=node('MixRGB')
        for i,q in enumerate((mask.outputs[0],nt.nodes[tag].inputs[0].links[0].from_socket,v)):
            put(mix.inputs[i],(q,q,q,1.) if isinstance(q,float) else q)
        put(nt.nodes[tag].inputs[0],mix.outputs[0]);put(p.inputs[socket],mix.outputs[0])
    if kind=='shellred':
        phase=calc('ARCTAN2',sep.outputs[0],sep.outputs[1])
        ribs=calc('SINE',calc('MULTIPLY',phase,42),0)
        bump=node('Bump');put(bump.inputs['Height'],ribs);put(bump.inputs['Distance'],.000039)
        put(bump.inputs['Normal'],p.inputs['Normal'].links[0].from_socket);put(p.inputs['Normal'],bump.outputs[0])
    return m

def build(k):
    L,b,s,h,z,r,p=sizes[k]
    name='Case_'+k
    hull=k=='12ga'
    n=16 if hull or k in ('9mm','40mm') else 14
    # Continuous closed section from the firing pin depression to the case web.
    # Each row specifies the finish of the strip arriving at it.
    rows=[(0,p*.33,0),(.25*p,.085,0),(.89*p,.085,1),(p,0,2),(b,0,2)]
    if hull:
        rows += [(b,1.6,2),(10.45,2.3,2),(10.45,16.2,2),
                 (10.1,61,3),(10.2,L,3),(9.32,L,3),(9.13,61,4),(9.25,16,4)]
    else:
        rows += [(b,2.2 if k=='40mm' else 1.25,2),(.86*b,3.1 if k=='40mm' else 1.8,2),
                 (.86*b,4.8 if k=='40mm' else 2.5,2),((s if k=='40mm' else b),5.6 if k=='40mm' else 3.65,2)]
        if k not in ('40mm','9mm'):rows += [(s,h,2),(r,z,2)]
        wall={'40mm':1.,'50':.62,'762':.45}.get(k,.36)
        rows += [(r,L,2),(r-wall,L,2),(r-wall,z if z<L-1 else 5.8,4)]
        if k not in ('40mm','9mm'): rows.append((s-.6,4.1,4))
    rows.append((0,14 if hull else 4,4))
    me=bpy.data.meshes.new(name)
    verts=[];faces=[];indices=[];last=[]
    for j,(radius,height,finish) in enumerate(rows):
        ring=[]
        for i in range(n if radius else 1):
            a=tau*i/n
            rr,zz=radius,height
            if hull and height==L:
                rr+=.71*(-1)**i+.13*sin(3*a)
                zz-=1.28*(1-(-1)**i)+.38*(1+sin(3*a))
            ring.append(len(verts));verts.append((.001*rr*cos(a),.001*rr*sin(a),.001*zz))
        if last:
            for i in range(n):
                u=(i+1)%n
                faces.append((last if len(last)==1 else [last[i],last[u]])+
                             (ring if len(ring)==1 else [ring[u],ring[i]]))
                indices.append(finish)
        last=ring
    me.from_pydata(verts,[],faces);me.update()
    body='steel' if k=='40mm' else 'brass'
    for m in [kit.mat('pin','#371e12',.69,.32,edge=.00008,scale=38),
              kit.lib('copper',.0001,36),scorched(k,body,L,b),
              scorched('crimp','shellred',L,b) if hull else kit.lib(body),
              kit.mat('carbon','#0e0907',.99,.01,edge=.00008,scale=31,wear='#3b2d20',wear_metal=.1)]:
        me.materials.append(m)
    for f,i in zip(me.polygons,indices):f.material_index=i
    o=kit.finish(name,[kit._obj(name,me,None)],39)
    # Keep UV islands clear of their neighbours at 512.
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=radians(62),island_margin=.009)
    bpy.ops.object.mode_set(mode='OBJECT')
    kit.bake(o,512,6);kit.export(o)
    shutil.copyfile(OUT/name/('SM_'+name+'.fbx'),OUT/name/(name+'.fbx'))

def load(name):
    bpy.ops.import_scene.fbx(filepath=str(OUT/name/('SM_'+name+'.fbx')),use_image_search=False,use_anim=False)
    o,=bpy.context.selected_objects
    assert len(o.data.materials)==len(o.data.uv_layers)==1
    o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
    if name.startswith('Case_'):
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert bm.calc_volume(signed=True)>0
        bm.free()
        tris=sum(len(f.vertices)-2 for f in o.data.polygons)
        z=[v.co.z for v in o.data.vertices]
        assert tris<400 and abs(min(z))<1e-6 and abs(max(z)*1000-sizes[name[5:]][0])<.1
        print('CHECK',name,tris,max(z)*1000,flush=True)
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree
    p=next(t for t in nt.nodes if t.type=='BSDF_PRINCIPLED')
    for suf,slot in [('BaseColor','Base Color'),('Metallic','Metallic'),('Roughness','Roughness'),('Normal','Normal')]:
        t=nt.nodes.new('ShaderNodeTexImage')
        im=t.image=bpy.data.images.load(str(OUT/name/('T_'+name+'_'+suf+'.png')))
        if name.startswith('Case_'):assert tuple(im.size)==(512,512)
        im.colorspace_settings.name='sRGB' if suf=='BaseColor' else 'Non-Color'
        if suf=='Normal':
            n=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(t.outputs[0],n.inputs['Color']);t=n
        nt.links.new(t.outputs[0],p.inputs[slot])
    o.data.materials[0]=m
    return o

def sheet():
    kit.reset();scene=bpy.context.scene
    def link(name,data):
        o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);return o
    def ink(color):
        m=bpy.data.materials.new('Ink');m.use_nodes=True
        e=m.node_tree.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*color,1)
        m.node_tree.links.new(e.outputs[0],m.node_tree.nodes['Material Output'].inputs[0]);return m
    paper=ink((.72,.77,.78));gold=ink((1.,.54,.15));panel=ink((.061,.075,.082));base=ink((.015,.021,.025))
    def label(x,z,txt,sz,m):
        c=bpy.data.curves.new('Label','FONT');c.body=txt;c.size=sz;c.materials.append(m)
        o=link('Label',c);o.location=(x,-3,z);o.rotation_euler.x=tau/4;o.visible_shadow=False
    def rect(x,z,w,h,m,y):
        me=bpy.data.meshes.new('Tile');me.from_pydata([(x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h)],[],[(0,1,2,3)])
        me.materials.append(m);link('Tile',me)
    rect(-1,-1,16,12,base,20)
    label(.22,8.72,'WRONG CALIBER    /    FIRED CASES',.28,paper)
    label(8.20,8.73,'LIVE    /    EMPTY                  MOUTH    /    PRIMER',.16,gold)
    for j,(k,title) in enumerate(zip(sizes,['9 mm','5.56','7.62','12 GA','.50','40 mm'])):
        x=.18+4.49*(j%3);z=.17+4.22*(1-j//3)
        rect(x,z,4.36,4.08,panel,18)
        live,case=[load(prefix+k) for prefix in ('Ammo_','Case_')]
        scale=min(3.18/max(live.dimensions.z,case.dimensions.z),1.22/live.dimensions.x)
        for i,a in enumerate([live,case]):
            a.scale=(scale,)*3;a.rotation_euler.x=radians(17 if not i else 28)
            a.location=(x+.74+i*1.38,0,z+.38)
            a.visible_shadow=False
        for i,angle in enumerate([88,-88]):
            q=case.copy();scene.collection.objects.link(q)
            sc=1.10/(.002*sizes[k][1])
            q.scale=(sc,)*3;q.rotation_euler.x=radians(angle)
            q.location=Vector((x+3.52,0,z+(2.80 if not i else 1.14)))-q.rotation_euler.to_matrix()@Vector((0,0,sc*sizes[k][0]*.001 if not i else 0))

        label(x+.18,z+3.70,title,.24,gold)
        label(x+1.61,z+3.73,'%g mm   /   CASE'%sizes[k][0],.137,paper)
    scene.world=bpy.data.worlds.new('Studio');scene.world.color=(.46,.51,.59)
    for xyz,en,sz,col in [((-3,-5,11),1900,5,(1,.86,.68)),((16,-3,6),1250,4,(.8,.9,1)),((7,1,11),1700,4,(1,.94,.84))]:
        l=bpy.data.lights.new('Box','AREA');l.energy=en;l.size=sz;l.color=col
        o=link('Box',l);o.location=xyz;o.rotation_euler=(Vector((6,0,4))-o.location).to_track_quat('-Z','Y').to_euler()
    cam=scene.camera=link('Proof',bpy.data.cameras.new('Proof'));cam.data.type='ORTHO';cam.data.ortho_scale=13.7
    cam.location=(6.85,-25,4.57);cam.rotation_euler.x=tau/4
    scene.cycles.samples=16;scene.render.resolution_x=2466;scene.render.resolution_y=1644
    scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=96
    scene.render.filepath=str(Path(kit.RENDERS)/'parts3_cases.jpg');bpy.ops.render.render(write_still=True)

if 'sheet' not in sys.argv:
    for key in sizes:
        kit.reset();build(key)
sheet()
