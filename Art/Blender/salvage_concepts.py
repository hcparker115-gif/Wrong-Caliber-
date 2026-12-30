"""Wrong Caliber • Salvage studies. Blender 5.3 -b --factory-startup -noaudio -t 4 -P Art/Blender/salvage_concepts.py -- measure family sockets fleet
Models in cm converted to Blender metres. +X muzzle / travel, +Z up. No exports.
Each asset has a root and independent socket pivots. Only the scale reference is existing art.
"""
import bpy, bmesh, math, sys, os, random
from math import pi, sin, cos, radians as rd
from pathlib import Path
from mathutils import Vector as V, Matrix, Euler
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
sys.dont_write_bytecode=True
import wckit
out=here.parent/'Concepts'/'Salvage'
out.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
S=(-1,1)
def cm(p):return V(p)*.01
def fbx(k):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.fbx(filepath=str(here.parent/'Export'/k/('SM_'+k+'.fbx')),use_image_search=False)
    a,=bpy.context.selected_objects
    a.name=k
    return a
def limits(points):
    a=list(points)
    return tuple(tuple(round(f(v[j] for v in a)*100,3) for j in range(3)) for f in [min,max])
def measure():
    verts=[]
    for k in ['Cart_Body','Cart_Steer','Cart_Wheel','BW_Ramp_1','BW_Ramp_4','Auto_762','Auto_Base','BW_Crate','BW_PartBox','Parts_Crate']:
        o=fbx(k)
        print(k,limits(o.matrix_world@v.co for v in o.data.vertices))
        if k.startswith('Cart'):
            positions={'Cart_Body':[(0,0,0)],'Cart_Steer':[(28,0,112)],'Cart_Wheel':[(112*s,76*t,38) for s in S for t in S]}
            for p in positions[k]:verts.extend(o.matrix_world@v.co+cm(p) for v in o.data.vertices)
    print('Assembled',limits(verts))
    for k,x in zip(['BW_Hull','BW2_Hull','BW3_Hull'],[-12,-18,-24]):
        o=fbx(k)
        def probe(p,d):
            hit,q,*_=o.ray_cast(p,d)
            return tuple(round(c*100,2) for c in q) if hit else 'miss'
        for dx in [.01,1.6,3,5.7]:
            print(k,dx,[probe((x+dx,1,2),d) for d in [(0,-1,0),(0,1,0),(0,0,-1),(0,0,1),(1,0,0)]])
        print('Hatch path',[(y,probe((x+1.6,y,2),(0,0,1))) for y in [0,.6,2.74,2.9]])
if 'measure' in args:measure()

# Shared geometry library. Shapes are instanced, with bevels baked into each master.
def link(name,data,p=(0,0,0),rot=(0,0,0),parent=None):
    a=bpy.data.objects.new(name,data); col.objects.link(a)
    a.parent=parent
    a.location=cm(p)
    a.rotation_euler=rot
    if not data:a.empty_display_size=.041
    return a
def group(name):
    global col
    col=bpy.data.collections.new(name); scene.collection.children.link(col)
def part(name,p=(0,0,0),parent=None):
    global node
    node=link(name,None,p,parent=parent if parent!=None else root)
    return node
def material(k,h,metal=0,rough=.54,flat=False):
    m=bpy.data.materials.new('SV / '+k)
    c=wckit._hex('#'+h);m.diffuse_color=c;m.use_nodes=True
    n=m.node_tree.nodes; L=m.node_tree.links.new
    bs=n.get('Principled BSDF')
    if flat:
        em=n.new('ShaderNodeEmission');em.inputs[0].default_value=c
        L(em.outputs[0],n.get('Material Output').inputs[0])
    else:
        bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
        no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=28 if mode!='fleet' else 14;no.inputs['Detail'].default_value=4
        coord=n.new('ShaderNodeTexCoord');L(coord.outputs['Object'],no.inputs[0])
        rr=n.new('ShaderNodeValToRGB');L(no.outputs[0],rr.inputs[0]);r=rr.color_ramp
        r.elements[0].position=.24;r.elements[0].color=tuple(v*.23 for v in c[:3])+(1,)
        r.elements[1].position=.68;r.elements[1].color=tuple(min(v*1.35,1) for v in c[:3])+(1,)
        if k in ['teal','ochre','oxide','olive','ivory','blue','orange']:
            r.elements.new(.365).color=c;r.elements.new(.34).color=wckit._hex('#643823')
        L(rr.outputs[0],bs.inputs['Base Color'])
        bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.00065
        L(no.outputs[0],bump.inputs['Height']);L(bump.outputs[0],bs.inputs['Normal'])
    if k=='floor':
        for socket in ['Base Color','Normal']:
            for wire in list(bs.inputs[socket].links):m.node_tree.links.remove(wire)
        bs.inputs['Base Color'].default_value=c
    mats[k]=m
def master(k,d,b=0,n=0):
    key=(k,tuple(d),b,n)
    if key in cache:return cache[key]
    mesh=bpy.data.meshes.new(('Turned ' if n else 'Pressed ')+k)
    bm=bmesh.new()
    if n:
        bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=n,radius1=d[0]*.01,radius2=d[1]*.01,depth=d[2]*.01)
        if n>=16:
            for f in bm.faces:f.smooth=len(f.verts)==4
    else:
        bmesh.ops.create_cube(bm,size=1)
        bmesh.ops.scale(bm,vec=cm(d),verts=bm.verts[:])
    if b:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(b,min(d)*.44)*.01,segments=2,affect='EDGES',clamp_overlap=True,harden_normals=True)
    bm.normal_update();bm.to_mesh(mesh);bm.free()
    mesh.materials.append(mats[k]);cache[key]=mesh
    return mesh
def box(k,p,d,b=.25,r=(0,0,0)):
    return link(k,master(k,d,b),p,r,node)
def cyl(k,p,r,l,axis='Y',n=24,b=.1,r2=None):
    return link(k+' / '+axis,master(k,(r,r2 if r2!=None else r,l),b,n),p,{'Z':(0,0,0),'X':(0,pi/2,0),'Y':(-pi/2,0,0)}[axis],node)
def rod(k,a,b,r,n=12):
    a,b=V(a),V(b);o=cyl(k,(a+b)/2,r,(a-b).length,'Z',n,0)
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def pipe(k,points,r):
    c=bpy.data.curves.new('Bent tube','CURVE');c.dimensions='3D';c.bevel_depth=r*.01;c.bevel_resolution=2;c.resolution_u=5
    s=c.splines.new('BEZIER');s.bezier_points.add(len(points)-1)
    for h,p in zip(s.bezier_points,points):h.co=cm(p);h.handle_left_type=h.handle_right_type='AUTO'
    c.materials.append(mats[k]);return link(k,c,parent=node)
def screw(p,axis='Y',r=.65,k='steel'):
    cyl(k,p,r,r*.65,axis,6,.045)
def plate(k,p,w,h,txt,sz=2):
    x,y,z=p;box(k,p,(w,.42,h),.12)
    label(txt,(x,y-.24,z),sz,'ivory' if k!='ivory' else 'black',False)
def label(txt,p,sz,k='ink',sheet=True,align='CENTER',bold=True):
    c=bpy.data.curves.new(txt,'FONT');c.body=txt;c.font=fonts[int(bold)];c.size=sz*.01
    c.align_x=align;c.align_y='CENTER';c.materials.append(mats[k]);c.resolution_u=5
    a=link(txt,c,p,(0,0,0) if sheet else (pi/2,0,0),art if sheet else node)
    if sheet:a.visible_shadow=False;a.visible_diffuse=False;a.visible_glossy=False
    return a
def rule(x,y,w,h,k):
    o=link('Rule',master(k,(w,h,.025)),(x,y,-.1),parent=art)
    o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False
def at(x,y,z=0):
    a=right*x+depth*((y-z*cos(el))/sin(el));a.z=z;return a
def setup(which,W,H,angle,elev):
    global mode,scene,col,root,node,art,cache,mats,fonts,right,depth,el,cam
    mode=which;cache={};mats={};bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.name='Breakwater / '+which
    scene.unit_settings.system='METRIC';scene.render.engine='CYCLES';scene.cycles.device='CPU'
    scene.cycles.samples=5 if 'proof' in args else 10;scene.cycles.use_denoising=True
    scene.cycles.max_bounces=3;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
    scene.render.threads_mode='FIXED';scene.render.threads=4
    scene.render.resolution_x=1800;scene.render.resolution_y=round(1800*H/W);scene.render.resolution_percentage=58 if 'proof' in args else 100
    scene.render.image_settings.file_format='PNG';scene.render.filepath=str(out/('SV_'+which+'.png'))
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    scene.world=bpy.data.worlds.new('Overcast');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.79,.87,1,1);bg.inputs[1].default_value=.72
    fonts=[bpy.data.fonts.load('C:/Windows/Fonts/'+p) for p in ['consolab.ttf','arialbd.ttf']]
    for f in fonts:f.pack()
    for k,h,m in [('rubber','232324',.02),('black','242b30',.5),('iron','41484a',.66),('steel','9ca3a1',.73),('bare','ccd0c6',.67),('copper','b96432',.62),('brass','f3ba57',.55),('glass','226071',.43),('teal','206762',.23),('oxide','ac482a',.24),('orange','db6629',.22),('ochre','e8a12b',.24),('olive','74765a',.21),('ivory','e6dbb9',.18),('blue','8dc6e1',.2),('floor','b7b5ac',0)]:
        material(k,h,m,.28 if k in ['glass','bare'] else .54)
    for k,h in [('ink','142e30'),('rust','a43e18'),('chalk','fbf5df'),('line','78796d'),('signal','ffa82a'),('lamp','ffdc8b'),('ion','78f0e6')]:material(k,h,flat=True)
    group('00  /  Photo stage & removable lettering');root=link('Stage',None);node=root
    el=rd(elev);a=rd(angle);right=V((cos(a),sin(a),0));depth=V((-sin(a),cos(a),0))
    eye=-depth*cos(el)+V((0,0,sin(el)))
    cam=link('Orthographic catalogue',bpy.data.cameras.new('Catalogue'),eye*W*2.8,(-eye).to_track_quat('-Z','Y').to_euler())
    cam.data.type='ORTHO';cam.data.ortho_scale=W*.01;cam.data.clip_end=200;scene.camera=cam
    art=link('Type • hide to inspect',None,(0,0,-W*.85),parent=cam)
    box('floor',(0,0,-2),(W*9,W*9,4),0)
    for pos,power,size,tint in [((.25,-.66,1.15),20,.72,(1,.89,.73)),((-.5,.64,.8),16,.52,(.89,.96,1))]:
        light=bpy.data.lights.new('Window','AREA');light.energy=power*(W*.01)**2;light.shape='DISK';light.size=size*W*.01;light.color=tint
        link('Softbox',light,V(pos)*W,(-V(pos)).to_track_quat('-Z','Y').to_euler())
    rule(0,H/2-.036*W,W,.072*W,'ink')
    rule(-.477*W,H/2-.036*W,.008*W,.038*W,'signal')
    label({'family':'7.62   /   Three lines of work','sockets':'7.62   /   The common frame','fleet':'Stern garage   /   Yard trials'}[which],(-W*.457,H/2-.035*W,0),W*.033,'chalk',True,'LEFT')
    label('BREAKWATER   /   WORKS     '+{'family':'01','sockets':'02','fleet':'03'}[which],(W*.473,H/2-.036*W,0),W*.0165,'signal',True,'RIGHT',False)
def finish():
    bpy.context.view_layer.update()
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            s=area.spaces.active;s.overlay.show_overlays=False;s.region_3d.view_perspective='CAMERA';s.region_3d.view_camera_zoom=6
            s.shading.color_type='MATERIAL';s.shading.show_cavity=True;s.shading.cavity_type='BOTH'
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    # Discard unused FBX material records from this new scene before saving.
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/('SV_'+mode+'.blend')),compress=True)
    if 'norender' not in args:bpy.ops.render.render(write_still=True)


names=[['Survey','Witness','Long Division'],['Cistern','Water Board','Closed Circuit'],['Handbill','Print Run','Late Edition']]
roles=[['straight pull','gas return','field guide'],['water jacket','chain drive','phase loop'],['twin index','rotary bank','induction rotor']]
def foot(style):
    box('black',(0,0,1.8),(46,46,3.6),1.4)
    for s in S:
        for t in S:
            box('olive',(16*s,16*t,4.5),(10.5,10.5,3.4),.7)
            cyl('iron',(16*s,16*t,6.5),2.4,.7,'Z')
            screw((16*s,16*t,7.2),'Z',1.6,'bare')
        box('iron',(0,s*20,5),(18,4,3),.4)
        box('ochre',(0,s*20,6.7),(9,4,.65),.13)
    for z,r,h,k in [(5,15,3,'iron'),(7.6,13,2.2,'steel'),(10,12,3,'black'),(11,12.35,1,'ochre'),(13.2,13.7,3.1,'iron')]:
        cyl(k,(0,0,z),r,h,'Z',40,.22)
    for i in range(16):
        a=i*pi/8;box('black',(12.2*cos(a),12.2*sin(a),11),(.85,1.1,1.45),.08,(0,0,a))
    for s in S:
        y=s*10.5
        box(['olive','teal','oxide'][style],(0,y,20.6),(12,4.5,12),.65)
        for t in S:rod('iron',(t*6,y,15),(t*2.7,y,29),2.1)
        for yy,r,d,k in [(10.5,6.3,5,'iron'),(13,5.25,1.5,'ochre'),(14,3.9,1,'black'),(14.85,2.65,1.1,'steel')]:cyl(k,(0,s*yy,30),r,d)
        screw((0,s*15.66,30),'Y',1.75,'black')
        for x in [-4,4]:screw((x,s*12.95,18))
    if style==1:
        for y in [-1.5,1.5]:rod('steel',(-10,y,14),(-4,y,20),1.25)
    if style==2:box('oxide',(0,0,15.7),(9,18,1.9))
def frame():
    box('black',(0,0,-7.5),(22,14.6,3),.42)
    for s in S:
        box('iron',(0,s*7.5,-1.6),(11,1,10),.35)
        cyl('steel',(0,s*8,0),3.35,1)
    for x in [-8,8]:
        box('steel',(x,0,-6.6),(2.8,15,1))
def action(i,j,paint):
    box('iron',(-3,0,-1.4),(38,14,9.2),.85)
    box(paint,(-3,0,4.3),(37,13.6,3.4),.56)
    box('black',(-20.8,0,0),(2.4,14.4,11.8),.5)
    box('steel',(14,0,0),(3.8,14.2,12),.5)
    box('black',(15.5,0,0),(1,13.8,11),.16)
    for s in S:
        box('black',(9,s*7.1,0),(8,.48,8),.3)
        plate('blue',(9,-7.45,.1),7,3.35,'7.62',2.3) if s<0 else None
        for x in [-20,5.8,12.3]:
            for z in [-3,3]:screw((x,s*7.51,z),r=.47)
        for x in range(-17,-8,2):box('black',(x,s*6.8,4.6),(1,.55,2.1),.1,(0,.2,0))
    if i==0:
        cyl('steel',(-10,0,2),3.1,22,'X')
        if j==0:
            rod('steel',(-10,-4,4.5),(-8,-8.5,10.5),1.08);cyl('black',(-8,-9.5,10.5),1.75,3)
        if j:box('olive',(-11,0,6.65),(15,8,1.3))
        if j==1:
            for y in [-3,3]:pipe('olive',[(-17,y,7),(-14,y,12),(-9,y,12),(-8,y,7)],1)
        if j==2:
            box('ivory',(-13,0,8.2),(12,9,2.7),.72)
            for x in [-17,-14,-11]:
                box('black',(x,0,10.1),(1.8,8,1.8))
                box('ion',(x,-4.1,10.1),(1,.4,1))
            for s in S:rod('copper',(-17,3*s,9),(-10,3*s,14),.64)
            box('ivory',(-10,0,14),(4,9,1.8))
    elif i==1:
        for x in [-17,-10]:
            cyl('teal',(x,0,6),3.3,11,'Y');cyl('brass',(x,0,9.8),1.6,1.6,'Z',8)
        box('teal',(-11,0,1),(19,14.2,6),.65)
        if j==1:
            for x in [-15,-9]:
                cyl('iron',(x,0,11),3.7,5,'Y',18);cyl('steel',(x,-2.7,11),2.5,1)
                screw((x,-3.5,11),r=1,k='brass')
            for z in [7.6,14.4]:box('black',(-12,0,z),(7,5.5,1))
        if j==2:pipe('copper',[(-18,4,6),(-16,4,12),(-9,4,12),(-8,4,6)],.8)
    else:
        for x in [7,10,13]:
            cyl('iron',(x,0,0),7.8,2.5,'X',16)
        for y in [-3.6,3.6]:cyl('black',(-13,y,6.6),2.2,15,'X')
        for x in [-17,-10]:box(paint,(x,0,7),(1.5,12.5,4),.35)
    if i==2 and j==1:
        box('iron',(-13,0,10),(12,10,3.5),.7)
        for x in [-17,-14,-11,-8]:box('steel',(x,0,11.9),(1.3,9,1.7))
    if i==2 and j==2:
        for x in [-17,-12,-7]:
            cyl('copper',(x,0,8.8),2.45,10,'Y',18)
            cyl('black',(x,-5,8.8),2.3,1.4)
            cyl('ion',(x,-5.8,8.8),1.75,.38)
    if j==2:
        for t in S:
            box('ivory',(-18,t*5,1),(5,5,10),.75)
            box('ion',(-18,t*7.6,0),(1.4,.22,6),.1)
def trigger(j):
    box(['olive','oxide','ivory'][j],(-3,0,0),(6,11,8.5),.6)
    if j==0:
        rod('iron',(-5,-3,1),(-10,-3,4),1);cyl('black',(-10,-3,4),1.8,4)
    elif j==1:
        cyl('iron',(-4,0,0),4,13)
        for s in S:
            cyl('steel',(-4,6.7*s,0),3,.75);screw((-4,7.3*s,0),r=1.5)
    else:
        for x in [-2,-4,-6]:box('black',(x,0,0),(1,12,9))
        cyl('ion',(-6.5,0,0),2,1,'X')
def optic(i):
    box('black',(0,0,.75),(10,6,1.5))
    if i==0:
        for x in [-3,3]:box('iron',(x,0,3.6),(1.8,5,5))
        for x,r,l,k in [(0,2.35,19,'black'),(-9,3.3,5,'iron'),(8,3.5,6,'olive'),(11,3.6,1,'bare'),(11.55,2.9,.35,'glass')]:
            cyl(k,(x,0,6),r,l,'X')
        cyl('steel',(0,0,8.7),1.4,1.9,'Z',12)
    else:
        box('ivory' if i==2 else 'olive',(0,0,4.5),(9,8,6.5),.8)
        box('iron',(0,0,8.1),(11,10,.75))
        for s in S:
            cyl('black',(4.65,2*s,5),1.7,1,'X');cyl('glass' if i==1 else 'ion',(5.24,2*s,5),1.25,.35,'X')
        if i==2:box('ion',(0,-4.1,5),(5,.35,1))
def feed(i):
    # Mount to the port face. Only 7.62 geometry is visible.
    box('black',(0,-1.75,0),(10,3.5,7))
    if i==0:
        box('olive',(0,-5.7,2),(9,5,17),.6,(0,-.14,0))
        box('iron',(-1.1,-5.7,10),(10,5.75,1.9))
        for z in [-3,0,3,6]:box('black',(-z*.14,-8.25,z),(6,.5,.65),.05)
        box('ochre',(.85,-5.7,-5.8),(10,5.35,1.4))
    if i==1:
        for y,r,d,k in [(-6,9.25,7,'teal'),(-9.5,9.55,1.4,'iron'),(-10.5,8.35,1,'teal'),(-11,5.9,1,'black'),(-12,3,1.3,'steel')]:cyl(k,(0,y,0),r,d,'Y',32,.27)
        for n in range(8):
            a=n*pi/4;screw((7.1*cos(a),-11.1,7.1*sin(a)),r=.61,k='brass')
        screw((0,-12.9,0),r=1.65,k='black')
    if i==2:
        box('oxide',(0,-7,1),(12,8,15),.7)
        box('black',(0,-11,1),(9,1,11.8))
        for z in [-3,-1,1,3,5]:
            cyl('brass',(-1,-11.7,z),.67,5.1,'X',12)
            cyl('copper',(2.6,-11.7,z),.54,2.15,'X',12,.04,.1)
        for z in [-6,8]:box('iron',(0,-7,z),(13,9,2))
def cooler(i):
    box('iron',(0,1.8,0),(10,3.6,7))
    if i==0:
        for x in range(-4,5,2):box('steel',(x,4,0),(.75,4,8))
    if i==1:
        cyl('teal',(0,6,0),5,17,'X')
        for x in [-8,8]:cyl('brass',(x,6,0),5.3,1.4,'X')
        pipe('rubber',[(6,6,3),(7,7,9),(-7,7,9),(-7,6,3)],.85)
    if i==2:
        box('ivory',(0,5,0),(13,6,10),.9)
        for x in [-4,0,4]:box('copper',(x,5,0),(1,7,11),.3)
def tube(i,j,L):
    cyl('black',(1.65,0,0),6,3.3,'X',20)
    if i==0:
        cyl('iron',((L+2)/2,0,0),2.2,L-2,'X',24,.16,1.48)
        for x in [3,6,9,12,15]:cyl('steel',(x,0,0),3.3,1.7,'X',20)
        if j>=1:
            rod('black',(1,0,-3.8),(L*.66,0,-3.8),.93)
            box('olive',(L*.66,0,-1.8),(3,5,6.9))
        if j==2:
            for s in S:
                box('ivory',(L*.54,s*3.4,1),(L*.74,2,5.25),.5)
                box('ion',(L*.54,s*4.45,1),(L*.68,.3,.72))
            for x in [L*.19,L*.45,L*.87]:cyl('black',(x,0,0),5.5,1.75,'X',8)
    if i==1:
        cyl('teal',(L*.45,0,0),6.6,L*.84,'X',32,.55)
        for x in [3,L*.34,L*.76,L*.86]:cyl('iron',(x,0,0),7.25,1.85,'X',28)
        cyl('steel',(L*.9,0,0),2.75,L*.2,'X')
        cyl('brass',(8,0,7),1.9,2,'Z',8)
        if j==0:pipe('copper',[(8,0,8),(8,0,10),(14,0,10),(14,0,6)],.65)
        if j==1:
            pipe('copper',[(8,0,8),(8,-5,10),(L*.72,-5,10),(L*.72,0,6)],.83)
            for x in range(6,round(L*.72),3):box('black',(x,-6,0),(1.5,2,4))
        if j==2:
            for x in [6,14,22,30]:
                cyl('ivory',(x,0,0),7.8,4.8,'X',12,.4)
                cyl('ion',(x,0,0),7.9,.76,'X',12)
    if i==2:
        count=[2,5,7][j];radius=[3.1,4.05,4.5][j]
        for n in range(count):
            a=n*2*pi/count+pi/2
            y,z=radius*cos(a),radius*sin(a)
            cyl('iron',(L*.5,y,z),1.48,L,'X',16)
            cyl('steel',(L-1,y,z),1.6,2,'X',16)
        for x in [4,L*.65,L-5]:
            cyl('black',(x,0,0),radius+2.1,3,'X',16)
            cyl('ochre' if j<2 else 'ion',(x,0,0),radius+2.2,1,'X',16)
        if j==2:
            for x in [10,15,20]:cyl('copper',(x,0,0),7.3,2.3,'X',20)
def muzzle(i,j):
    if i==2:
        count=[2,5,7][j];radius=[3.1,4.05,4.5][j]
        for n in range(count):
            a=n*2*pi/count+pi/2;y,z=radius*cos(a),radius*sin(a)
            cyl('black',(2.25,y,z),1.58,4.5,'X',16)
            cyl('steel',(4.2,y,z),1.6,.6,'X',16)
            cyl('rubber',(4.56,y,z),1.15,.2,'X')
    else:
        r=[2.6,3.4,4.2][j];l=[6,10,8][j]
        cyl('iron',(l*.5,0,0),r,l,'X',24,.23)
        cyl('steel',(.6,0,0),r+.25,1.2,'X')
        for x in [l*.37,l*.59,l*.81]:
            if j==1:box('black',(x,0,0),(1,2*r+.2,2.7))
            if j==2:cyl('copper',(x,0,0),r+.4,.86,'X')
        cyl('black',(l,0,0),r*.77,.35,'X')
        cyl('rubber',(l+.2,0,0),r*.46,.15,'X')


def gun(x,y,i,j,exploded=False,custom=None):
    global root,node
    nm=names[i][j];group(('EX  /  ' if exploded else '')+nm)
    lengths=[[49,42,56],[35,40,43],[27,35,41]]
    L=lengths[i][j]
    optic_id,feed_id,cool_id,trip_id,mount_id,tip_id=custom or (i,i,i,j,i,j)
    root=link('SV_762  /  '+nm,None,at(x-(16+L+7-31)*.45,y-30 if exploded else y))
    pivot=link('Pitch • Y',None,(0,0,30),parent=root)
    def sock(name,p,offset=(0,0),on=None):
        pos=V(p)
        if exploded:
            # Show the disassembly in one vertical plane, away from the floor.
            pos+=right*offset[0]+V((0,0,(offset[1]+30)/cos(el)))
        return part(name,pos,on or pivot)
    sock('01  /  Mount',(0,0,0),(0,-30),root);foot(mount_id)
    sock('02  /  Frame',(0,0,0),(26,-13));frame()
    sock('03  /  Action',(0,0,0));action(i,j,['olive','teal','oxide'][i])
    sock('04  /  Trip',(-22,0,0),(-31,0));trigger(trip_id)
    sock('05  /  Sight',(6,0,6),(6,11));optic(optic_id)
    sock('06  /  Feed',(-17,-7,0),(-32,-18));feed(feed_id)
    sock('07  /  Cooling',(-17,7,0),(-34,10));cooler(cool_id)
    sock('08  /  Barrel',(16,0,0),(22,0));tube(i,j,L)
    sock('09  /  Muzzle',(16+L,0,0),(38,0));muzzle(i,tip_id if i!=2 else j)
    return root
def family():
    setup('family',420,292,21,16)
    for i in range(3):
        x=(i-1)*138
        for j in range(3):
            y=49-j*84
            gun(x,y,i,j)
            label('ABC'[i]+str(j+1)+'   '+names[i][j].upper(),(x,y-13,0),7.2)
            label(roles[i][j].upper(),(x,y-20,0),5.9,'rust',True,'CENTER',False)
    for y in [19,-65]:rule(0,y,396,.32,'line')
    finish()
def sockets():
    setup('sockets',400,258,22,19)
    r=gun(-72,36,1,1,True)
    def note(s,x,y):
        label(s,(x,y,0),5.8,'ink',True,'CENTER',False)
    for a,x,y in [('01  MOUNT',-83,-8),('02  FRAME',-41,32),('03  ACTION',-56,76),('04  TRIP',-164,60),('05  SIGHT',-51,89),('06  FEED',-142,29),('07  COOLER',-169,86),('08  BARREL',-15,82),('09  MUZZLE',18,48)]:note(a,x,y)
    rule(44,49,.4,83,'line')
    for n,s in enumerate(['B2   /   WATER BOARD','One 7.62 action','Nine service parts','Three other fits below']):
        label(s,(56,80-n*12,0),7 if not n else 5.8,'rust' if not n else 'ink',True,'LEFT',n==0)
    for n,s in enumerate(['Pins stay on the frame.','Return all empty fittings.']):
        label(s,(56,24-n*7,0),5,'ink',True,'LEFT',False)
    rule(0,-14,376,.38,'line')
    for n,(x,i,j,fit,title,sub) in enumerate([(-131,0,1,(2,0,0,1,2,0),'ROOF WATCH','scanner  /  stick  /  snap'),(0,1,0,(0,2,1,0,0,1),'LOCK KEEPER','scope  /  box  /  steady'),(131,2,1,(1,1,2,2,1,1),'LAST SERVICE','twin eye  /  drum  /  brake')]):
        gun(x,-87,i,j,False,fit)
        label(title,(x,-105,0),7.5);label(sub.upper(),(x,-114,0),5.45,'rust',True,'CENTER',False)
    finish()
if 'family' in args:family()
if 'sockets' in args:sockets()


# Chassis table • stations from ground centre, all dimensions centimetres
bases=[(95,49,25,68,55,33,104,92,154),(150,75,33,105,73,55,138,132,205),(216,98,42,155,90,92,164,178,245)]
def roadwheel(radius,w,s,small=False):
    r=radius
    cyl('rubber',(0,0,0),r*.94,w,'Y',40,1.8)
    if not small:
        for n in range(28):
            a=n*pi/14
            box('rubber',((r*.955)*sin(a),0,(r*.955)*cos(a)),(.17*r,w*.95,r*.09),.42,(0,a,0))
    for ratio,off,length,k in [(.69,.47,.12,'black'),(.55,.52,.09,'steel'),(.47,.57,.07,'ochre' if not small else 'teal'),(.25,.62,.11,'iron'),(.15,.69,.06,'steel')]:
        cyl(k,(0,s*w*off,0),r*ratio,w*length,'Y',28,.48)
    for j in range(8):
        a=j*pi/4;screw((.37*r*sin(a),s*w*.63,.37*r*cos(a)),r=.04*r,k='bare')
def crawler(s):
    for n in range(4):
        x=-63+n*42
        cyl('rubber',(x,0,-8),19.9,27,'Y',28,.7)
        for r,y,k in [(16,13,'iron'),(13,14,'teal'),(7,15,'steel'),(4,16,'iron')]:cyl(k,(x,s*y,-8),r,3)
        for j in range(6):screw((x+10*cos(j*pi/3),17*s,-8+10*sin(j*pi/3)),r=1)
    box('black',(0,0,7),(210,14,18),1.5)
    for side in S:
        for j in range(21):
            x=-100+j*10
            box('rubber',(x,0,side*30),(10.1,31,4),.4)
            box('iron',(x,0,side*32),(8,34,2),.3)
            cyl('steel',(x,16*s,side*30),1.4,2,'Y',8)
        for j in range(10):
            a=side*(j+.5)*pi/10
            box('rubber',(side*105+30*sin(a),0,30*cos(a)),(10,31,4),.44,(0,a,0))
            box('iron',(side*105+32*sin(a),0,32*cos(a)),(8,34,1.6),.33,(0,a,0))
        for r,y,k in [(27.8,0,'black'),(22,12,'iron'),(16,13,'ochre'),(10,14,'iron')]:cyl(k,(side*105,s*y,0),r,24 if not y else 3)
def cabin(i,l,w,h,k):
    # Half-door, inclined front posts and an open driver's view
    f=l/2-5;u=w/2-4
    box('iron',(0,0,1.5),(l,w,3),1)
    for s in S:
        y=s*u
        for a,b in [((-f,y,1),(-f+3,y,h-4)),((f,y,1),(f-17,y,h-4)),((-f+3,y,h-4),(f-17,y,h-4))]:
            rod(k,a,b,3.1+i*.45)
        rod('black',(f-3,y,h*.21),(f-9,y,h*.5),3.5+i*.45)
        box(k,(-f+10,y,18),(20,6,33),1.1)
        box(k,(f-9,y,18),(18,6,33),1.1)
        if i:
            box(k,(-3,y,19),(l-37,6,34),1.4)
            box('iron',(-3,y,36),(l-38,7,3))
            box('black',(-f+30,y+s*3.6,28),(15,2,3))
            for x in [-f+20,f-20]:
                for z in [8,32]:screw((x,y+s*3.3,z),r=1.25)
        else:rod('iron',(-f+12,y,12),(f-12,y,12),2)
        if s==-1 and i:plate('ivory',(-2,y-3.4,18),49,13,['','DRAINS','LIFT  03'][i],8)
    for x in [-f+3,f-17]:rod(k,(x,-u,h-4),(x,u,h-4),3.1)
    box(k,(-f+2,0,h*.27),(5,w-6,h*.54),1.5)
    box('iron',(f-6,0,22),(13,w-9,41),2)
    box('black',(f-11,0,41),(18,w-10,8),1.8)
    for y in [-16,0,16]:
        cyl('steel',(f-21,y,41),5,2,'X')
    box('iron',(-16,0,12),(42,46,17),2)
    box('rubber',(-16,0,24),(42,48,10),4)
    box('rubber',(-35,0,43),(9,48,49),3,(0,-.12,0))
    for z in [31,39,47,55]:box('black',(-30-(z-43)*.12,0,z),(3,40,3),1)
    rod('black',(f-8,0,33),(f-32,0,52),2.7)
    for j in range(12):
        def point(a):return(f-32+8*cos(a),14*sin(a),52+11*cos(a))
        rod('rubber',point(j*pi/6),point((j+1)*pi/6),1.7)
        if j%4==0:rod('iron',(f-32,0,52),point(j*pi/6),1.2)
    if i:
        # Split windscreen, lower seal and wiper on the empty driver's side.
        rod('iron',(f-5,0,40),(f-17,0,h-4),2.15)
        rod('steel',(f-5,-u,43),(f-5,u,43),1.6)
        rod('black',(f-5,-u*.74,44),(f-9,-u*.31,74),1.05)
        rod('black',(f-7,-u*.22,54),(f-12,-u*.42,91),1.45)
        for s in S:
            for z in [9,23]:box('steel',(f-23,s*(u+3),z),(8,2,4),.48)
            rod('steel',(-f+21,s*(u+4),27),(-f+34,s*(u+4),27),1.3)
        box('ochre' if i==1 else 'ivory',(-7,0,h-3),(l-7,w+7,6),2)
        box('iron',(-7,0,h+.4),(l*.53,w*.54,1.4),.62)
        for j in range(-3,4):box('black',(-7+j*7,0,h+1.4),(3,w*.46,1))
        for s in S:
            box('iron',(f-12,s*(u-12),h-10),(9,17,9),1)
            box('lamp',(f-7,s*(u-12),h-10),(1.7,13,6),.8)
            rod('black',(f-16,s*u,h-10),(f-10,s*(u+10),h-24),1.35)
            box('iron',(f-10,s*(u+10),h-24),(5,9,18),1.35)
    else:
        for y in [-18,18]:rod('ochre',(-f+3,y,h-4),(f-17,y,h-4),2)
def nose(i,w,k):
    # Tool plane x=0. Drawbar, winch and a folding pilot.
    if i==0:
        box('iron',(7,0,0),(14,56,10),1.2)
        box('ochre',(14,0,0),(6,69,15),1.25)
        for y in [-24,-12,0,12,24]:box('black',(17.1,y,0),(.5,5,13),.1,(.36,0,0))
    if i==1:
        box('iron',(8,0,0),(16,80,9),1)
        cyl('black',(10,0,10),9,58)
        for y in range(-24,25,3):cyl('steel',(10,y,10),9.65,1.7)
        for s in S:box('ochre',(10,31*s,8),(21,6,26),1.5)
        box('black',(20,0,6),(5,20,12))
        cyl('brass',(23,0,5),5,4,'X',8)
    if i==2:
        for s in S:
            rod('iron',(0,s*48,2),(22,s*70,3),5)
            rod('steel',(0,s*48,18),(22,s*70,9),2.4)
        box('ochre',(24,0,0),(9,205,38),1.65,(0,-.13,0))
        box('iron',(28,0,-16),(6,206,8),.55)
        for y in range(-91,92,14):
            screw((31,y,-15),'X',1.8)
            if abs(y)>55:box('black',(29,y,4),(1.2,7,25),.18,(.4,-.13,0))
def bed(i,l,w,k):
    box('iron',(0,0,3),(l,w,6),1)
    for j in range(8):box('steel',(0,(j-3.5)*w/8,6),(l-5,w/8-1,2))
    for s in S:
        y=s*(w*.5-2)
        if i!=2:
            box(k,(0,y,23),(l,4,36),.85)
            box('iron',(0,y,42),(l+2,6,4),.7)
            for x in [-l*.45,0,l*.45]:
                box('ochre',(x,y+s*2,24),(4,4,40))
                for z in [10,37]:screw((x,y+s*4.5,z),r=1)
            box(k,(s*(l/2-2),0,23),(4,w-4,36))
        else:
            box('ochre',(0,y,8),(l,6,6))
            for x in range(-78,80,26):box('black',(x,y+s*3,7),(12,1,6),.15)
    if i==0:
        plate('black',(15.5,-41.7,24),23,8,'METER',5.1)
        for y in [-17,17]:
            box('olive',(0,y,26),(45,30,38),2.2)
            box('black',(0,y,45),(46,31,4),1.45)
            rod('steel',(-9,y,48),(9,y,48),1.65)
    if i==1:
        for y in [-48,48]:
            for x in [-35,35]:rod('black',(x,y,6),(0,y,55),3)
            cyl('ochre',(0,y,53),43,5,'Y',32,1)
            cyl('iron',(0,1.07*y,53),32,4)
            cyl('teal',(0,1.13*y,53),15,5)
            screw((0,1.21*y,53),r=7)
        for y in range(-42,43,5):cyl('copper',(0,y,53),36,4.8,'Y',28,.6)
    if i==2:
        for x in [-55,47]:
            box('teal',(x,0,40),(88,120,66),2)
            for y in [-60,60]:
                box('black',(x,y,40),(90,4,60))
                box('teal',(x,y*1.04,40),(82,3,52))
                for dx in [-37,37]:box('steel',(x+dx,y*1.08,41),(5,4,64))
            for z in [11,69]:box('iron',(x,0,z),(91,134,7))
            for dx in [-25,25]:box('ochre',(x+dx,0,73),(5,130,2))
            plate('ivory',(x,-64,43),54,16,'RETURNS',9)
def truck(i,x,y):
    global root,node
    group(['01   Meter','02   Cable','03   Returns'][i])
    root=link('SV_Road / '+['Meter','Cable','Returns'][i],None,at(x,y))
    E,T,R,A,D,F,L,W,H=bases[i];k=['ochre','teal','oxide'][i]
    part('01  /  Ladder chassis')
    for s in S:
        box('black',(0,s*(T-28),D-17),(E*2,11,26),1.8)
        box('iron',(s*(E-6),0,D-18),(12,T*2-42,23),1.3)
        if s==1:
            for a in ([-A,A] if i!=2 else [-A,-A+94,A]):cyl('iron',(a,0,R),8,2*T)
        box('iron',(0,s*T,D-2),(2*E-4,[25,36,44][i],4),.7)
        box('iron',(0,s*(T-18),D-2),(2*E-5,14,4))
        box(k,(0,s*T,D+1),(2*E-6,[25,36,44][i],3),.55)
        for a in range(-E+15,E,25):screw((a,s*T,D+3.1),'Z',1.25)
        box('black',(E-3,s*(T-6),D+10),(10,18,17),1.5)
        cyl('steel',(E+2,s*(T-6),D+10),7.5,3,'X')
        cyl('lamp',(E+4,s*(T-6),D+10),5.5,1.5,'X')
        box('oxide',(-E+1,s*(T-24),D-12),(4,13,8))
    box('iron',(0,0,D-4),(E*2,T*2-42,8),1)
    if i==2:
        for s in S:
            cyl('iron',(39,s*73,53),19,88,'X',28,1.4)
            for x0 in [6,71]:cyl('steel',(x0,s*73,53),20,5,'X',24)
            for x0 in [6,71]:box('black',(x0,s*73,77),(7,13,13))
            for x0 in [-150,-110,-70,-30]:
                box('iron',(x0,107*s,95),(15,8,4),.8)
                screw((x0,107*s,98),'Z',1.8)
    for s in S:
        if i==1:
            part('02  /  Crawler cassette',(0,s*T,R));crawler(s)
        else:
            for a in ([-A,A] if not i else [-A,-A+94,A]):
                part('02  /  Road wheel',(a,s*T,R));roadwheel(R,[16,22,28][i],s)
    part('03  /  Cab',(F,0,D));cabin(i,L,W,H-D-2,k)
    part('04  /  Power pack',(E,0,D))
    height=[24,39,54][i];w=[66,103,142][i];l=E-F-L/2
    box(k,(-l*.5,0,height*.5),(l,w,height),1.8)
    box('iron',(-l*.5,0,height),(l+1,w+3,4),1.25)
    box('black',(.6,0,height*.5),(3,w-9,height-7),1)
    for n in range(-6,7):box('steel',(2,n*(w-16)/13,height*.5),(2,2,height-9),.4)
    if i==2:
        for s in S:
            cyl('black',(-20,s*78,52),6,104,'Z')
            cyl('steel',(-20,s*78,88),7,33,'Z')
            cyl('black',(-20,s*78,106),7,5,'Z')
            for z in [12,29]:rod('iron',(-20,s*70,z),(-20,s*78,z),2.5)
    part('05  /  Tool face',(E,0,D-19));nose(i,W,k)
    a,b=[(-93,-24),(-146,-20),(-209,4)][i]
    part('06  /  Bed',((a+b)/2,0,D));bed(i,b-a,[83,126,166][i],k)
    part('07  /  Service rail',(0,0,D))
    for s in S:
        box('black',(F,s*(T+5),6),(48,13,7),.7)
        for j in [-15,0,15]:box('steel',(F+j,s*(T+5),10),(6,11,2))
    report(root)
def report(r):
    bpy.context.view_layer.update()
    print('BOUNDS',r.name,limits(o.matrix_world@v.co-r.location for o in r.children_recursive if o.type=='MESH' for v in o.data.vertices),flush=True)
def reference(x,y):
    global root,node
    group('00  /  Existing Cart • reference only')
    root=link('Cart / stock assembly',None,at(x,y))
    for k,pp in [('Cart_Body',[(0,0,0)]),('Cart_Steer',[(28,0,112)]),('Cart_Wheel',[(112*s,76*t,38) for s in S for t in S])]:
        a=fbx(k);a.parent=root
        for c in list(a.users_collection):c.objects.unlink(a)
        col.objects.link(a)
        m=bpy.data.materials.new(k);m.use_nodes=True;nt=m.node_tree
        im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(here.parent/'Export'/k/('T_'+k+'_BaseColor.png')))
        im.image.pack()
        nt.links.new(im.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
        a.data.materials[0]=m
        for j,p in enumerate(pp):
            o=a
            if j:o=a.copy();col.objects.link(o)
            o.location=cm(p)
    report(root)
def fleet():
    setup('fleet',1200,960,38,24)
    reference(-288,99);truck(0,286,99);truck(1,-288,-328);truck(2,286,-334)
    for x,y,t,u in [(-288,-14,'00    /    YARD TUG','EXISTING CART    •    3.40 M'),(286,-14,'01    /    METER','ELECTRIC    •    MAGNET SHOE'),(-288,-437,'02    /    CABLE','CRAWLER    •    RECOVERY WINCH'),(286,-437,'03    /    RETURNS','SIX WHEELS    •    FOLDING PILOT')]:
        label(t,(x,y,0),23);label(u,(x,y-25,0),17.5,'rust',True,'CENTER',False)
    rule(0,-65,1120,1,'line')
    finish()
if 'fleet' in args:fleet()


def audit():
    # Read saved files from disk, independently of the model-building scene.
    for name,count in [('family',9),('sockets',4),('fleet',4)]:
        path=out/('SV_'+name+'.blend')
        bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
        s=bpy.context.scene
        roots=[o for o in s.objects if o.type=='EMPTY' and o.parent==None and o.name!='Stage']
        assert len(roots)==count
        for r in roots:
            if name!='fleet':
                assert len([o for o in r.children_recursive if o.type=='EMPTY' and o.name[:2].isdigit()])==9
            if r.name.startswith('SV_Road'):
                assert len({o.name[:2] for o in r.children if o.type=='EMPTY'})==7
            assert all(all(math.isfinite(x) for x in row) for o in r.children_recursive for row in o.matrix_world)
        assert all(f.packed_file for f in bpy.data.fonts if f.filepath and not f.filepath.startswith('<'))
        for im in bpy.data.images:
            if im.source=='FILE' and im.filepath:print('MAP',im.name,im.users,bool(im.packed_file))
        assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.filepath)
        im=bpy.data.images.load(str(path.with_suffix('.png')))
        assert tuple(im.size)==(s.render.resolution_x,s.render.resolution_y)
        print('READBACK',name,len(roots),'assemblies',len(s.objects),'objects',tuple(im.size),'pixels',flush=True)
if 'audit' in args:audit()

