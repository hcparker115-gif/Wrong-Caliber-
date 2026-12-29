"""Wrong Caliber / design review. Blender 5.3 -b -t 14 -P landship.py -- 1 2 3
Optional arguments: draft, front, stern, catwalk, cutaway, scale, travel=<metres>.
Pass blend to write and reopen the packed review scenes, verify to audit existing ones.
Use LANDSHIP_WORK for temporary renders, coordinate files and reduced texture maps.
Run landship_plates.py with system Python afterwards for the diagram lettering.
Meters, Z up, +X bow. The ring and sorter are separate from the lift-out decks.
Track pads are instances, with origin at the pitch line, wheel pivots on axle Y.
Only the concept directory (or LANDSHIP_WORK for intermediates) is written.
"""
import bpy, os, sys, random, math, json, time
from math import pi, sin, cos, atan2, sqrt, ceil, radians, tau
from mathutils import Vector as V, Matrix as M, Euler
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import city_proof as proof, wckit as w, scenery_io as io
from bpy_extras.object_utils import world_to_camera_view
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='draft' in args
studio='blend' in args
dest=Path(w.ROOT)/'Concepts'/'LandShip'
work=Path(os.environ.get('LANDSHIP_WORK',str(dest/'proofs')))
for path in (dest,work):path.mkdir(parents=True,exist_ok=True)
travel=next((float(a.split('=')[1]) for a in args if a.startswith('travel=')),0.)
names=['breakwater','keel','highline','drumhouse']
S=(-1,1)
Z=V((0,0,1))
O=V((0,0,0))
R=lambda a:M.Rotation(a,3,'Z')
def at(p,a,l):return V(p)+R(a)@V(l)
def log(*a):print('LANDSHIP',*a,flush=True)
def init():
    global sc,cam,db,mats,font,cache,parts,layer
    bpy.ops.wm.read_factory_settings(use_empty=True);w.MATS.clear()
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    if 'gpu' in args:
        p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
        for d in p.devices:d.use=d.type=='OPTIX'
        sc.cycles.device='GPU'
    sc.cycles.samples=3 if draft else 12
    sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
    sc.cycles.use_denoising=True;sc.cycles.sample_clamp_indirect=4
    sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.075
    sc.render.resolution_x=1920;sc.render.resolution_y=1080
    sc.render.resolution_percentage=45 if draft else 100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.render.use_simplify=True;sc.cycles.texture_limit_render='1024' if draft else '2048'
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.55
    db={};mats={};cache={};parts={};layer='base'
    font=bpy.data.fonts.load('C:/Windows/Fonts/ARIALNB.TTF')
    cam=bpy.data.objects.new('Photographic survey',bpy.data.cameras.new('Survey'));sc.collection.objects.link(cam);sc.camera=cam
    cam.data.clip_start=.025;cam.data.clip_end=1500
    world=sc.world=bpy.data.worlds.new('Estuary');world.use_nodes=True
    n=world.node_tree.nodes;l=world.node_tree.links.new
    bg=n.get('Background');bg.inputs[1].default_value=1.06
    vec=n.new('ShaderNodeTexCoord').outputs['Normal']
    xyz=n.new('ShaderNodeSeparateXYZ');l(vec,xyz.inputs[0])
    mult=n.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=-3.2;l(xyz.outputs[2],mult.inputs[0])
    ramp=n.new('ShaderNodeValToRGB');l(mult.outputs[0],ramp.inputs[0])
    ramp.color_ramp.elements[0].color=(.98,1.04,1.14,1);ramp.color_ramp.elements[1].color=(.18,.36,.62,1)
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=6;noise.inputs['Detail'].default_value=6;l(vec,noise.inputs[0])
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.64;l(noise.outputs[0],mix.inputs[2]);l(ramp.outputs[0],mix.inputs[1]);l(mix.outputs[0],bg.inputs[0])
    for k,val in dict(iron='394449',shadow='202629',steel='899193',rubber='171a1c',deck='716e62',cream='f3e4c1',teal='147373',sea='338e88',patina='416263',yellow='f1ae20',orange='e55c1b',rust='85452b',red='ab3922',con='b2a992',slate='505c62',brass='e7ac48',copper='b96130',blue='2b71ce',glass='24464d',light='ffcd75',white='fff5ce',stop='fc3b16',green='70ffb5',chalk='d9d4c5',fog='9caba8',brick='804f40').items():
        m=bpy.data.materials.new(k);m.use_nodes=True;mats[k]=m
        t=m.node_tree;n=t.nodes;l=t.links.new;bs=n.get('Principled BSDF');color=w._hex('#'+val);bs.inputs[0].default_value=color
        bs.inputs['Metallic'].default_value=.75 if k in ['steel','brass','copper','glass'] else .28 if k in ['iron','slate','patina','shadow'] else .08
        bs.inputs['Roughness'].default_value=.27 if k in ['glass','brass','copper'] else .54
        if k in ('light','white','stop','green'):
            bs.inputs['Emission Color'].default_value=color;bs.inputs['Emission Strength'].default_value=4 if k=='white' else 2.8
        elif k not in ('blue','copper','brass','glass','fog','chalk'):
            coord=n.new('ShaderNodeTexCoord').outputs['Object']
            ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=2.8;ns.inputs['Detail'].default_value=6;ns.inputs['Roughness'].default_value=.72;l(coord,ns.inputs[0])
            grad=n.new('ShaderNodeValToRGB');l(ns.outputs[0],grad.inputs[0]);g=grad.color_ramp
            g.elements[0].position=.22;g.elements[0].color=(.035,.022,.016,1)
            g.elements[1].position=.68;g.elements[1].color=tuple(min(1,x*1.22) for x in color)
            g.elements.new(.36).color=tuple(x*.48 for x in color);g.elements.new(.51).color=color
            g.elements.new(.74).color=(.19,.12,.065,1)
            l(grad.outputs[0],bs.inputs[0])
            bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.32;bp.inputs['Distance'].default_value=.023;l(ns.outputs[0],bp.inputs['Height']);l(bp.outputs[0],bs.inputs['Normal'])
    log('ready')
def link(o):
    sc.collection.objects.link(o);parts.setdefault(layer,[]).append(o);return o
def place(k,p,a=0,tilt=0):
    if k not in db:
        o=proof.load(k);db[k]=o.data;bpy.data.objects.remove(o,do_unlink=True)
    o=link(bpy.data.objects.new(k,db[k]));o.location=p;o.rotation_euler=(0,tilt,a);return o
def text(s,p,h,k='cream',a=0,floor=False):
    c=bpy.data.curves.new(s,'FONT');c.font=font;c.body=s;c.size=h;c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=3
    o=link(bpy.data.objects.new(s,c));o.location=p;o.rotation_euler=(0 if floor else pi/2,0,a);c.materials.append(mats[k]);return o
def light(p,target,power,size,color=(1,.62,.31),sun=False):
    d=bpy.data.lights.new('Arc','SUN' if sun else 'AREA');d.energy=power;d.color=color
    if sun:d.angle=size
    else:d.shape='DISK';d.size=size
    o=link(bpy.data.objects.new('Arc',d));o.location=p;o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler();return o
def mesh(name,v,f,k,bev=0):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    if k:me.materials.append(mats[k])
    o=link(bpy.data.objects.new(name,me))
    if bev:
        b=o.modifiers.new('Worn arris','BEVEL');b.width=bev;b.segments=1;b.limit_method='ANGLE';b.use_clamp_overlap=False;b.harden_normals=True
    return o
buf={}
def geo(verts,faces,k,p,rot=None,b=0):
    v,f=buf.setdefault((k,b),([],[]));i=len(v);p=V(p)
    if rot is not None:
        if isinstance(rot,(float,int)):rot=R(rot)
        elif not isinstance(rot,M):rot=Euler(rot).to_matrix()
        v.extend(p+rot@V(q) for q in verts)
    else:v.extend(p+V(q) for q in verts)
    f.extend(tuple(i+j for j in face) for face in faces)
def flush(new='base'):
    global layer
    for (k,b),(v,f) in buf.items():mesh(layer+' / '+k,v,f,k,b)
    buf.clear();layer=new
boxfaces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def B(p,d,k='iron',a=None,b=0):
    x,y,z=[t*.5 for t in d];geo([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],boxfaces,k,p,a,b)
def C(p,r,h,k='iron',axis='Z',n=16,r2=None):
    if r2==None:r2=r
    key=(n,r,r2,h)
    if key not in cache:
        verts=[(rr*cos(i*tau/n),rr*sin(i*tau/n),z) for z,rr in ((-h/2,r),(h/2,r2)) for i in range(n)]
        faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        cache[key]=verts,faces
    rot={'Z':None,'X':(0,pi/2,0),'Y':(-pi/2,0,0)}[axis] if isinstance(axis,str) else axis
    geo(*cache[key],k,p,rot)
def beam(p,q,d,k='iron',e=None,b=0):
    p,q=V(p),V(q);v=q-p;B((p+q)/2,(d,e or d,v.length),k,v.to_track_quat('Z','Y').to_matrix(),b)
def rod(p,q,r,k='steel',n=10):
    p,q=V(p),V(q);v=q-p;C((p+q)/2,r,v.length,k,v.to_track_quat('Z','Y').to_matrix(),n)
def rail(p,q,k='yellow',h=1.04):
    p,q=V(p),V(q);n=max(1,ceil((q-p).length/2.1))
    for i in range(n+1):
        a=p.lerp(q,i/n);C(a+Z*h/2,.036,h,k);C(a+Z*.095,.061,.19,'iron');C(a+Z*.47,.046,.085,'steel')
    for z in (h,.47):rod(p+Z*z,q+Z*z,.039 if z==h else .023,k)
    beam(p+Z*.074,q+Z*.074,.105,'iron',.08)
def stripes(p,width,h,a=0):
    B(p,(width,.064,h),'shadow',a)
    n=max(2,round(width/(h*1.4)))
    for i in range(n):B(at(p,a,(-width/2+(i+.5)*width/n,-.035,0)),(width/n*.48,.014,h*1.03),'yellow',R(a)@M.Rotation(-.39,3,'Y'))
def sign(s,p,width,h,a=0,k='teal',ink='cream'):
    B(p,(width,.095,h),k,a,.014)
    for z in S:B(at(p,a,(0,-.05,z*(h/2-.03))),(width-.03,.02,.021),ink,a)
    text(s,at(p,a,(0,-.055,0)),min(h*1.02,width*2.10/len(s)),ink,a)
def lamp(p,a=0,red=False):
    B(p,(.62,.2,.23),'shadow',a,.025);B(at(p,a,(0,-.108,0)),(.51,.034,.134),'stop' if red else 'white',a)
    for x in (-.19,0,.19):B(at(p,a,(x,-.131,0)),(.015,.025,.168),'iron',a)
def floor(x,y,z,l,d,k='deck',pitch=2):
    B((x,y,z-.19),(l,d,.32),'iron')
    n,m=ceil(l/pitch),ceil(d/pitch)
    for i in range(n):
        for j in range(m):
            X=x-l/2+(i+.5)*l/n;Y=y-d/2+(j+.5)*d/m
            B((X,Y,z-.028),(l/n-.015,d/m-.015,.056),random.choice([k]*8+['slate','patina']),None,.006)
            for s in S:
                C((X+s*(l/n*.5-.1),Y-d/m*.5+.1,z+.002),.024,.007,'shadow','Z',8)
def car(p,a=0):
    place('Cart_Body',p,a);place('Cart_Steer',at(p,a,(.28,0,1.12)),a)
    for s in S:
        for t in S:place('Cart_Wheel',at(p,a,(1.12*t,.76*s,.38)),a)
def person(p):
    before=set(sc.objects);proof.person(p)
    for o in set(sc.objects)-before:
        o.data.materials.clear();o.data.materials.append(mats.get(o['swatch'],mats['iron']));parts.setdefault(layer,[]).append(o)


def template(name,build):
    global buf
    old=buf;buf={};build();v=[];f=[];mi=[];materials=[]
    for (k,b),(vs,fs) in buf.items():
        j=len(v);v.extend(vs);f.extend([tuple(i+j for i in face) for face in fs]);mi.extend([len(materials)]*len(fs));materials.append(mats[k])
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    for m in materials:me.materials.append(m)
    me.polygons.foreach_set('material_index',mi);buf=old;db[name]=me
def templates():
    def shoe():
        B((0,0,0),(.35,2.94,.145),'iron');B((0,0,.098),(.133,2.97,.076),'steel')
        C((.188,0,0),.061,2.99,'rust','Y',10)
        for s in S:
            B((0,s*1.09,.062),(.29,.45,.088),'patina');C((.188,s*1.5,0),.044,.026,'steel','Y',8)
            B((0,1.34*s,-.088),(.145,.12,.11),'shadow')
    template('Pin shoe',shoe)
    def loads(mixed):
        for j in range(4):
            if j==2 and not mixed:continue
            for f in range(4):
                for u in range(7):
                    x=(j-1.5)*.25+(u-3)*.03;y=(f-1.5)*.157
                    if mixed and random.random()<.55:
                        C((x,y-.031,.012),.011,.066,'red','Y',7);C((x,y-.058,.012),.0115,.016,'brass','Y',7)
                    else:
                        C((x,y-.021,.0103),.0102,.096,'brass','Y',8,.0076)
                        C((x,y+.038,.0103),.0069,.024,'copper','Y',8,.0056)
                        C((x,y+.058,.0103),.0057,.017,'blue','Y',8,.0008)
            B(((j-1.5)*.25-.115,0,.012),(.009,.682,.024),'slate')
    template('Sorted .50',lambda:loads(False));template('Street mix',lambda:loads(True))
def tracks(D):
    # 24 pitches around the sprocket, 0.36652 m per link. Distance is signed.
    r=1.4;pitch=tau*r/24;z=r+.136
    n={1:31,2:19,3:72}[D];L=n*pitch;loop=2*L+tau*r
    cx={1:[-8.9,8.9],2:[-11,0,11],3:[0]}[D]
    def point(d):
        d%=loop
        if d<L:return -L/2+d,z+r,0
        d-=L
        if d<pi*r:return L/2+r*sin(d/r),z+r*cos(d/r),d/r
        d-=pi*r
        if d<L:return L/2-d,z-r,pi
        a=(d-L)/r+pi;return -L/2+r*sin(a),z+r*cos(a),a
    # Check loop closure, inter-unit clearance and floor clearance for either travel sign.
    assert abs((2*n+24)*pitch-loop)<1e-6
    assert all(b-a>L+2*(r+.136) for a,b in zip(cx,cx[1:]))
    assert z+r+.136<3.45-.35
    for d in (travel,-travel,0.,.5*pitch):
        assert all(abs(u-v)<1e-5 for u,v in zip(point(d)[:2],point(d+loop)[:2]))
    def spin(o,rad):
        if not studio:return
        for frame in range(1,50,4):
            o.rotation_euler.y=(travel+motion(frame))/rad
            o.keyframe_insert(data_path='rotation_euler',index=1,frame=frame,group='Axle')
    def motion(frame):return pitch*4*(1-cos(tau*(frame-1)/48))
    for s in S:
        y=11.26*s
        for x in cx:
            if studio:flush('Tracks / '+('Port' if s==1 else 'Starboard')+' '+str(cx.index(x)+1))
            B((x,y,1.62),(L,2.18,1.48),'shadow',None,.065)
            B((x,s*9.57,2.15),(L-.3,1.4,1.18),'slate')
            for i in range(n*2+24):
                dx,zz,a=point(i*pitch+travel);pad=place('Pin shoe',(x+dx,y,zz),0,a)
                if studio:
                    pad.name=layer.split(' / ')[1]+' link %03d'%(i+1)
                    for frame in range(1,50):
                        d=i*pitch+travel+motion(frame);dx,zz,a=point(d)
                        pad.location=(x+dx,y,zz);pad.rotation_euler.y=a+tau*math.floor(d/loop)
                        for prop,ix in [('location',0),('location',2),('rotation_euler',1)]:
                            pad.keyframe_insert(data_path=prop,index=ix,frame=frame,group='Pitch line')
            for t in S:
                X=x+t*L/2
                tag=('Drive sprocket' if t<0 else 'Bow idler')+(' P' if s==1 else ' S')
                def drum():
                    for rad,h,k in [(1.317,2.48,'rubber'),(1.214,2.57,'iron'),(1.08,2.64,'steel'),(.995,2.69,'patina'),(.74,2.72,'shadow'),(.49,2.77,'rust'),(.36,2.83,'steel'),(.24,2.89,'iron')]:C((0,0,0),rad,h,k,'Y',40)
                    for i in range(24):
                        a=i*pi/12
                        if t<0:B((0+1.29*sin(a),s*1.256,0+1.29*cos(a)),(.18,.095,.113),'steel',(0,a,0))
                        if i%2:continue
                        C((0+.86*sin(a),s*1.36,0+.86*cos(a)),.064,.1,'steel','Y',6)
                        B((0+.606*sin(a),s*1.38,0+.606*cos(a)),(.1,.074,.27),'iron',(0,a,0))
                if tag not in db:template(tag,drum)
                spin(place(tag,(X,y,z),0,travel/r),r)
            count=int((L-2.55)/1.43)
            for j in range(count):
                X=x+(j-(count-1)/2)*(L-2.64)/count
                for zz,rad in ((.91,.695),(2.44,.409)):
                    tag='Road wheel' if zz<1 else 'Return roller'
                    def wheel():
                        for ratio,h,k in [(1,2.47,'rubber'),(.82,2.55,'slate'),(.66,2.61,'patina'),(.38,2.665,'shadow'),(.22,2.72,'steel')]:C((0,0,0),rad*ratio,h,k,'Y',20)
                    if tag not in db:template(tag,wheel)
                    spin(place(tag,(X,y,zz),0,travel/rad),rad)
                beam((X,y+1.36*s,.91),(X+.45,y+1.36*s,1.82),.137,'rust')
                C((X,y+1.39*s,.91),.122,.11,'iron','Y',12)
            B((x,y+1.315*s,1.841),(L-2.4,.21,.36),'teal',None,.034)
            for i in range(ceil(L-2.5)):
                C((x-(ceil(L-2.5)-1)*.5+i,y+1.435*s,1.86),.054,.06,'steel','Y',6)
def gun(p,a,idx,D):
    def q(x,y,z):return at(p,a,(x,y,z))
    for r,z,h,k in [(.54,.06,.12,'shadow'),(.45,.159,.08,'steel'),(.34,.49,.61,'teal'),(.35,.272,.071,'yellow'),(.31,.84,.14,'iron'),(.394,.944,.084,'yellow'),(.38,1.013,.06,'iron')]:
        C(q(0,0,z),r,h,k,'Z',28)
    for i in range(10):C(q(.455*sin(tau*i/10),.455*cos(tau*i/10),.141),.035,.048,'steel','Z',6)
    for k in ('Auto_Base','Auto_Yoke','Auto_50','Auto_Kit2','Auto_Kit3'):place(k,q(0,0,1.043 if k in ('Auto_Base','Auto_Yoke') else 1.343),a-pi/2)
    for s in S:
        B(q(s*.291,-.144,1.084),(.086,.428,.176),'patina',a,.014)
        B(q(s*.291,-.145,1.175),(.092,.412,.038),'steel',a)
        B(q(s*.291,-.353,1.086),(.083,.034,.114),'yellow',a)
        for j in range(3):C(q(s*.338,-.271+j*.123,1.091),.023,.024,'steel',R(a)@M.Rotation(pi/2,3,'Y'),6)
        rod(q(.23*s,.14,1.1),q(.23*s,.28,1.265),.032,'steel')
        rod(q(.23*s,.28,1.265),q(.23*s,.28,1.438),.038,'rubber')
    # Inboard takeoff, deck-level window over the subfloor trunk and short standpipe.
    B(q(0,2.025,.52),(.5,.39,1.04),'teal',a,.035)
    B(q(0,2.025,1.064),(.55,.44,.07),'yellow',a)
    B(q(0,2.029,.829),(.51,.43,.206),'iron',a)
    for u in S:
        B(q(u*.261,2.029,.79),(.025,.353,.28),'shadow',a)
        text('.50',q(u*.276,2.029,.796),.22,'cream',a+u*pi/2)
    if D==2:
        # The hanging run is clear to 2.18 m. The flexible last joint seats at the receiver.
        for y,z,h in [(2.024,1.694,1.29),(.27,1.76,1.213)]:
            B(q(-.256,y,z),(.14,.154,h),'red',a,.015)
            for dz in (-.41,.378):
                B(q(-.256,y,z+dz),(.184,.194,.064),'steel',a,.006)
            C(q(-.256,y,2.309),.131,.248,'iron',R(a)@M.Rotation(pi/2,3,'Y'),20)
            C(q(-.256,y,2.309),.084,.273,'yellow',R(a)@M.Rotation(pi/2,3,'Y'),16)
        B(q(-.256,1.149,2.229),(.237,1.756,.086),'iron',a,.012)
        B(q(-.256,1.149,2.281),(.162,1.744,.02),'rubber',a)
        B(q(-.256,1.149,2.375),(.231,1.756,.042),'yellow',a)
        B(q(-.193,2.028,1.16),(.266,.245,.134),'red',a,.018)
        for j in range(29):
            y=.411+j*.052
            C(q(-.256,y,2.302),.011,.102,'brass',R(a)@M.Rotation(pi/2,3,'Y'),8)
            C(q(-.319,y,2.302),.007,.031,'blue',R(a)@M.Rotation(-pi/2,3,'Y'),8,.001)
        for j in range(6):
            B(q(-.256,.464+j*.276,2.303),(.251,.031,.205),'steel',a)
        for j in range(6):
            z=1.309+j*.131
            B(q(-.331,.27,z),(.026,.16,.077),'yellow',a)
        sign('02    /    HIGHLINE',q(-.396,1.149,2.256),.842,.157,a-pi/2,'shadow','cream')
    else:
        for u in S:
            B(q(.21*u,1.19,.007),(.06,1.32,.014),'yellow',a)
        B(q(0,1.19,.005),(.361,1.32,.01),'shadow',a)
        for j in range(23):
            y=.58+j*.054
            C(q(0,y,.021),.011,.105,'brass',R(a)@M.Rotation(pi/2,3,'Y'),8)
            C(q(.067,y,.021),.007,.03,'blue',R(a)@M.Rotation(pi/2,3,'Y'),8,.001)
        for j in range(7):B(q(0,.552+.215*j,.021),(.371,.031,.022),'steel',a)
        for x in (-.29,.29):
            B(q(x,1.45,-.13),(.098,2.34,.264),'iron',a)
    B(q(-.282,.27,.6),(.169,.199,1.152),'orange',a,.022)
    for z in (.19,.67,1.12):B(q(-.282,.27,z),(.216,.25,.052),'iron',a)
    beam(q(-.282,.27,1.156),q(-.132,.008,1.33),.107,'steel')
    sign('.50   /   01',q(-.353,-.017,.503),.434,.163,a-pi/2,'shadow','yellow')
    for j in range(6):B(q(-.355,-.041,.663+j*.035),(.022,.192,.013),'steel',a)
    for t in S:C(q(-.375,-.154*t,.501),.016,.037,'steel',R(a)@M.Rotation(pi/2,3,'Y'),6)
    B(q(0,2.315,.998),(.321,.287,.083),'teal',a)
    C(q(0,2.06,1.116),.066,.062,'green')
    sign('M '+str(idx).zfill(2),q(0,.343,.537),.48,.226,a+pi,'shadow')
def ring(D):
    for s in S:
        floor(0,s*14.5,6,36,3,'deck' if D!=2 else 'slate')
        floor(s*19.5,0,6,3,32,'deck' if D!=2 else 'slate')
    for i,(center,a,L) in enumerate([((0,-13,6),0,36),((18,0,6),pi/2,26),((0,13,6),pi,36),((-18,0,6),-pi/2,26)]):
        def q(x,y,z):return at(center,a,(x,y,z))
        mounts=[-15,-8,0,8,15] if L==36 else [-10,-4,4,10]
        if i==3:mounts=[-10,-4,2,10]
        if studio:flush('Belts / Edge '+str(i+1))
        for j in range(L-1):
            x=j+1-L/2;p=q(x,0,.412)
            for k in ('BeltTile','BeltTile_Surface'):place(k,p,a)
            place('Sorted .50',p+Z*.44,a)
            for u in S:
                B(q(x+u*.28,0,.388),(.126,.838,.055),'steel',a)
                B(q(x+u*.28,-.32,.187),(.102,.12,.391),'patina',a)
                beam(q(x+u*.28,.36,.358),q(x+u*.28,-.36,-.122),.074,'iron')
            if j%4==2:sign('A   /   .50   >',q(x,-.443,.535),.91,.22,a,'shadow','yellow')
        for k in ('BeltTurn','BeltTurn_Surface'):place(k,q(L/2,0,.412),a-pi/2)
        B(q(L/2,-.17,.187),(1,.69,.385),'iron',a)
        if studio:flush('Catwalk / Side '+str(i+1))
        for u in (-2.84,-.68):
            B(q(0,u,.004),(L,.078,.008),'yellow',a)
        stops=[(-L/2-(3 if i%2 else 0),0)]+[(x,.69) for x in mounts]+[(L/2+(3 if i%2 else 0),0)]
        if i==3:stops.insert(2,(-6,1.08))
        for (x,r),(y,t) in zip(stops,stops[1:]):
            if y-x-r-t>.1:rail(q(x+r,-2.91,0),q(y-t,-2.91,0),'yellow' if D!=3 else 'sea')
        for j,x in enumerate(mounts):
            if studio:flush('Guns / Mount %02d'%(i*5+j+1))
            gun(q(x,-2.598,0),a,i*5+j+1,D)
            if studio:flush('Catwalk / Side '+str(i+1))
            if D==3:
                # Rounded gun sponsons and interrupted splash shields.
                C(q(x,-2.59,-.195),.901,.368,'patina','Z',32)
                C(q(x,-2.59,-.126),.922,.092,'yellow','Z',32)
                for t in S:
                    B(q(x+t*.924,-2.864,.311),(.496,.103,.596),'teal',a,.036)
                    B(q(x+t*.924,-2.86,.606),(.52,.163,.06),'steel',a)
            if D==2:
                for t in S:
                    B(q(x+t*.74,-2.702,.201),(.114,.361,.394),'red',a,.021)
        for j in range(0,L,2):
            x=j+1-L/2
            B(q(x,-2.975,-.364),(1.977,.16,.585),'teal' if D!=2 else 'red',a,.028)
            B(q(x,-3.039,-.143),(1.982,.099,.071),'steel',a)
            for u in S:C(q(x+u*.818,-3.076,-.373),.041,.07,'steel',R(a)@M.Rotation(pi/2,3,'X'),8)
            if j%6==0:lamp(q(x,-3.09,-.368),a)
            if i%2==0:
                beam(q(x,-.01,-1.86),q(x,-2.79,-.47),.195,'iron')
                B(q(x,-1.42,-.41),(.23,3.13,.19),'slate',a)
        if i%2==1:
            for s in S:
                B(q(s*(L/2+1.5),-2.975,-.31),(3,.152,.535),'patina',a)
                lamp(q(s*(L/2+1.5),-3.075,-.307),a,i==3)
    for s in S:
        for t in S:
            B((s*19.5,t*15.97,5.675),(3,.16,.53),'iron')
            rail((s*18,t*15.91,6),(s*20.91,t*15.91,6))


def environment():
    # Continuous graded spoil banks. The road is clear between y=-16 and +16.
    def cloth(name,fun,n,m,scale):
        v=[fun(i/n,j/m) for i in range(n+1) for j in range(m+1)];f=[]
        for i in range(n):
            for j in range(m):
                t=i*(m+1)+j;f.append((t,t+m+1,t+m+2,t+1))
        obj=mesh(name,v,f,None);uv=obj.data.uv_layers.new()
        uv.data.foreach_set('uv',[c/scale for face in f for i in face for c in v[i][:2]])
        io.apply_maps(obj,name)
        for face in obj.data.polygons:face.use_smooth=True
    cloth('Ground_Yard',lambda i,j:(-610+1220*i,-610+1220*j,-.012),1,1,6)
    for s in S:
        def bank(i,j):
            x=-105+210*i;u=j if s>0 else 1-j
            y=18.64+10*u+.48*sin(x*.57)+.19*sin(x*2.3)
            z=(2.11+.56*sin(x*.31)+.35*sin(x*.95)+random.uniform(-.32,.32))*sin(pi*u)**1.6
            return (x,y*s,z-.019)
        cloth('PileGround_L2',bank,420,32,2.2)
        for j in range(148):
            x=random.uniform(-56,47);y=random.uniform(18.36,19.88)
            place('Pile_L2',(x,s*y,max(-.019,(y-18.57)*.125)),random.random()*tau)
        for x in range(-110,121,23):
            if s==-1 and abs(x)<75:continue
            k=random.choice(['Ruin_A','Ruin_B','Ruin_C'])
            place(k,(x,39*s,0),s*pi/2)
        for x in range(-120,121,17):
            h=random.uniform(4,11);B((x,72*s,h/2),(16.8,11,h),'fog')
            for j in range(5):
                B((x+3*j-6,s*66.4,h*.62),(2.42,.23,1.57),'slate')
            if x%3==0:
                H=h+random.uniform(7,15);C((x,s*69,H/2),.971,H,'brick','Z',16,.62)
                for t in range(3):C((x,s*69,H-.86-1.4*t),.775,.49,'cream')
        for x in range(-84,90,24):
            if s<0:continue
            C((x,s*27,5.5),.118,11,'slate');rod((x,s*27,10.9),(x,s*23.5,11.58),.077,'iron')
            B((x,s*23.5,11.49),(.5,1.1,.194),'slate')
            for j in range(2):rod((x,s*27,10.3-j*.45),(x+12,s*27,9.3-j*.45),.025,'shadow');rod((x+12,s*27,9.3-j*.45),(x+24,s*27,10.3-j*.45),.025,'shadow')
        for x in range(-90,21,5):B((x,s*3.8,.001),(2.73,.128,.004),'con')
        for x in range(-90,19,2):
            B((x,s*11.26,.001),(1.993,2.85,.005),'slate')
            for j in range(5):B((x-.8+.4*j,s*11.26,.005),(.115,2.82,.004),'iron')
    for x,y in [(-83,29),(74,39),(-89,-23),(94,-22)]:place('Water_Tower',(x,y,0))
    for x in (-120,120):
        for y in range(-46,46,12):
            h=random.uniform(4,11);B((x,y,h*.5),(14,11.7,h),'fog')
            for j in range(4):B((x*.941,y+2.6*j-3.9,h*.64),(.21,2.1,1.7),'slate')
        for y in range(-374,375,22):
            B((x*.75,y,4.98),(3,2,10.09),'con')
            B((x*.75,y,9.664),(5.55,2.521,.701),'slate')
            B((x*.75,y,.458),(3.74,2.86,.96),'slate')
        B((x*.75,0,10.5),(6,770,1),'slate')
        for side in S:B((x*.75+side*2.91,0,11.364),(.195,770,.743),'con')
    # Camera-distance extinction separates the salvage piles from the distant street.
    for k in ['Ruin_A','Ruin_B','Ruin_C','Water_Tower','fog','brick']:
        mat=db[k].materials[0] if k in db else mats.get(k)
        if not mat:continue
        nt=mat.node_tree;n=nt.nodes;l=nt.links.new
        out=next(node for node in n if node.type=='OUTPUT_MATERIAL')
        original=out.inputs[0].links[0].from_socket
        mix=n.new('ShaderNodeMixShader');l(original,mix.inputs[1])
        mist=n.new('ShaderNodeEmission');mist.inputs[0].default_value=(.511,.597,.704,1);l(mist.outputs[0],mix.inputs[2])
        fade=n.new('ShaderNodeMapRange');fade.inputs[1].default_value=32;fade.inputs[2].default_value=146;fade.inputs[3].default_value=.012;fade.inputs[4].default_value=.245
        l(n.new('ShaderNodeCameraData').outputs['View Distance'],fade.inputs[0]);l(fade.outputs[0],mix.inputs[0]);l(mix.outputs[0],out.inputs[0])
    def carpet(i,j):
        x=23.63+i*84+sin(j*19)*.86+1.62*cos(j*6.28-pi)-1.85*abs(2*j-1)
        return (x,j*41-20.5,-.021+min(1,i*21,j*9,(1-j)*9)*(.433+.153*sin(j*38)+random.uniform(-.133,.133)))
    cloth('PileGround_L1',carpet,180,80,2.32)
    for j in range(204):
        x=random.uniform(24.9,34);y=random.uniform(-15.8,15.8)
        place('Pile_L2',(x,y,max(-.027,min(.302,(x-25)*.081))),random.random()*tau)
def stern(D):
    # Stern gate projects past the tracks. Folding stairs sit outside the reverse blades.
    floor(-16.5,0,1.72,9,8,'slate')
    B((-15.013,0,5.484),(6.04,8.179,.277),'slate',None,.043)
    for x in [-17.57,-16.478,-15.386,-14.294,-13.202,-12.11]:
        B((x,0,5.662),(.124,8.11,.118),'patina')
    for s in S:
        B((-15.1,s*6.266,5.417),(5.84,.379,.32),'iron')
        B((-15.1,s*8.778,4.419),(5.85,.412,2.134),'patina')
    B((-12.06,0,3.46),(.21,8,3.82),'patina')
    for s in S:
        B((-16.58,s*4.1,3.525),(8.9,.41,4),'iron')
        B((-20.85,s*4.135,3.45),(.51,.59,4.05),'yellow',None,.062)
        for z in (2.14,3.02,3.9,4.78):B((-21.115,s*4.15,z),(.038,.557,.35),'shadow')
        for x in [-19.6,-16.5,-13.4]:
            B((x,s*3.87,3.61),(2.846,.137,2.83),'teal',None,.037)
            B((x,s*3.748,4.58),(2.33,.135,.084),'white')
            B((x,s*3.72,1.823),(2.93,.23,.215),'yellow')
        for x in [-14,-17,-19.8]:B((x,s*2.52,1.725),(2.56,.087,.009),'yellow')
        B((-19.55,s*8.75,4.48),(2.93,8.48,1.57),'patina',None,.113)
        for j in range(4):
            y=s*(5.5+j*2.12)
            B((-21.054,y,4.45),(.13,1.964,1.36),'teal' if D!=1 else 'con',None,.042)
            for u in S:B((-21.145,y+u*.861,4.48),(.097,.085,1.33),'iron')
            for z in (4.02,4.23,4.44,4.65,4.86):B((-21.148,y,z),(.118,1.285,.101),'shadow')
            lamp((-21.23,y,5.003),-pi/2,j%2==1)
        for y in (4.7,11.22):
            C((-21.07,s*y,3.53),.236,.44,'iron','X');C((-21.313,s*y,3.53),.176,.09,'white','X')
        # Outboard reversing wings park clear of the dry centre and the stair.
        p=(-22.19,s*7.32,1.02);q=(-20.18,s*16.13,1.02)
        for dz,k,d in [(-.782,'steel',.29),(0,'yellow',1.36),(.743,'iron',.171)]:
            u,v=V(p)+Z*dz,V(q)+Z*dz
            B((u+v)/2,((v-u).length,.36,d),k,atan2(v.y-u.y,v.x-u.x),.032)
        for j in range(6):
            pad=V(p).lerp(V(q),(j+.5)/6)
            for t in S:
                B(pad+V((-.185,t*.33,.006)),(.066,.158,1.12),'shadow',(t*-.24,0,0))
        for j in range(7):
            l=V(p).lerp(V(q),j/6);B(l,(.47,.156,1.67),'iron',None,.029)
            rod(l+Z*.1,(l.x+2.57,l.y*.79,3.743),.125,'slate')
    sign('BAY  01     /     BACK IN BUSINESS',(-21.21,0,5.38),7.78,.712,-pi/2)
    sign('NO   LOOSE   CHANGE',(-12.21,0,3.17),4.17,.63,-pi/2,'shadow','yellow')
    light((-19.5,0,5.11),(-16,0,1.7),440,3.1)
    for s in S:
        for x in (-19,-15.4):B((x,2.65*s,5.27),(1.85,.251,.066),'white')
    if studio:flush('Garage / Ramp and lip')
    # Ramp, proud traction bars and a lowering lip.
    a=-atan2(1.72,7.2);mid=(-24.6,0,.86);rot=M.Rotation(a,3,'Y')
    def ramp(x,y,z):return V(mid)+rot@V((x,y,z))
    B(ramp(0,0,-.104),(7.4,7.57,.199),'orange',rot,.031)
    for s in S:
        B(ramp(0,1.81*s,.009),(7.362,3.495,.026),'slate',rot)
        B(ramp(0,3.679*s,.065),(7.366,.171,.162),'yellow',rot)
        for j in range(19):B(ramp((j-9)*.38,1.804*s,.041),(.083,3.237,.047),'iron',rot)
        for j in range(6):B(ramp((j-2.5)*1.16,s*3.674,.154),(.465,.177,.015),'shadow',rot)
        rod((-21,3.793*s,3.63),(-25.35,3.793*s,.797),.051,'steel')
        rod((-21,3.793*s,3.63),(-23.71,3.793*s,1.862),.114,'orange')
    B((-28.18,0,.047),(.32,7.605,.093),'steel')
    if studio:flush('Garage / Boarding stair')
    stairs((-21,6,6),9.3,6,34,1.765)
    for s in S:
        C((-21,6+s*.97,6.62),.072,1.24,'yellow')
        B((-21+.59,6+s*.966,6.49),(1.18,.097,.917),'teal')
        lamp((-21.03,6+s*.971,7.201),-pi/2)
def stairs(p,L,H,n,width):
    for j in range(n):
        x=-(j+.5)*L/n;z=-j*H/n
        B(V(p)+V((x,0,z-.043)),(L/n-.006,width,.084),'slate')
        B(V(p)+V((x-.45*L/n,0,z+.004)),(.044,width,.022),'yellow')
    for s in S:
        y=width*.49*s;u=V(p)+V((0,y,0));v=V(p)+V((-L,y,-H))
        beam(u-Z*.117,v-Z*.117,.17,'iron')
        rail(u,v)
def bow(D):
    # Dozer wings are swept back, with the knife and outermost teeth beyond track width.
    centers={1:[-2.08,2.08],2:[-4.11,0,4.11],3:[-2.08,2.08]}[D]
    for y in centers:
        x=21.1 if D!=2 or y==0 else 20.31
        place('City_Shoe',(x,y,1.6))
        for s in S:rod((x,y+1.62*s,1.6),(17,y+1.62*s,4.87),.166,'iron')
        if studio:flush('Belts / Intake '+str(round(y,2)))
        slope((x,y,1.64),(15.5,y,4.03),2.91,True)
        if studio:flush('Hull / Bow')
    # Hinge bulkheads behind the blades, clear of the intake troughs.
    for s in S:
        lo=6.18 if D==2 else 4.11
        B((16.93,s*(lo+12.79)*.5,4.346),(.44,12.79-lo,2.49),'patina',None,.055)
        B((16.85,s*(lo+12.79)*.5,4.781),(.56,12.79-lo,.144),'yellow')
        for y in (lo+.15,lo+1.95,11.99):
            B((16.712,y*s,4.332),(.27,.203,2.511),'iron')
        B((16.998,0,5.342),(.431,2*lo,.371),'iron')
        for y in centers:
            if y*s>=0:B((17.04,y,4.948),(.281,3.677,.473),'teal')
        p=V((24.3,(6.24 if D==2 else 4.23)*s,1.23));q=V((19.12,16.24*s,1.23))
        v=q-p;a=atan2(v.y,v.x)
        for h,d,k in [(-1.046,.221,'steel'),(-.53,.86,'yellow'),(.36,.944,'yellow' if D!=3 else 'teal'),(.976,.23,'iron')]:
            B((p+q)/2+Z*h,(v.length,.463,d),k,a,.052)
        for j in range(9):
            r=p.lerp(q,(j+.5)/9)
            B(r+V((.227,.138*s,.257)),(.902,.065,.528),'orange' if D==2 else 'patina',a,.024)
            for t in (-1,0,1):
                rr=r+v.normalized()*t*.225+V((.281,.173*s,.257))
                B(rr,(.11,.049,.43),'cream' if D==3 else 'yellow',R(a)@M.Rotation(.39,3,'Y'))
        for j in range(10):
            r=p.lerp(q,j/9);B(r,(.15,.59,2.27),'patina',a,.034)
            for zz in (.7,-.76):C(r+Z*zz+V((.278,-.161*s,0)),.069,.088,'steel','X',8)
            if j%3==0:
                rod(r+Z*.48,(17,s*min(12,abs(r.y)),4.14),.202,'iron')
                rod(r-Z*.42,(17,s*min(12,abs(r.y)),3.66),.113,'steel')
        for j in range(3):
            y=s*(7.53+j*2.3)
            B((19.17,y,4.489),(3.53,2.23,1.75),'teal' if D!=1 else 'con',None,.094)
            B((21,y,4.45),(.165,1.88,1.19),'iron',None,.029)
            for t in range(5):B((21.11,y,4.09+t*.18),(.128,1.62,.063),'slate')
            lamp((21.19,y,4.776),pi/2)
        if D==3:
            for j in range(2):
                y=s*(6.5+4.53*j);C((19.18,y,3.54),1.89,3.29,'teal','Z',36)
                for z in (2.31,3.46,4.817):C((19.18,y,z),1.944,.221,'yellow' if z==3.46 else 'iron','Z',36)
    sign(names[D].upper()+'     /     0'+str(D),(21.22,0,5.55),7.15,.814,pi/2,'shadow')


def slope(p,q,width,mixed=False):
    p,q=V(p),V(q);v=q-p;L=v.length;a=atan2(v.y,v.x);rot=R(a)@M.Rotation(-atan2(v.z,v.xy.length),3,'Y')
    def pt(x,y,z):return p+rot@V((x,y,z))
    B(pt(L/2,0,-.091),(L,width,.182),'rubber',rot)
    for s in S:
        B(pt(L/2,s*(width/2+.042),-.12),(L+.12,.092,.39),'teal',rot,.019)
        B(pt(L/2,s*(width/2+.043),.088),(L+.086,.109,.044),'yellow',rot)
        for x in (0,L):
            C(pt(x,0,-.137),.136,width+.22,'steel',rot@M.Rotation(pi/2,3,'X'),20)
            C(pt(x,s*(width/2+.125),-.137),.083,.064,'orange',rot@M.Rotation(pi/2,3,'X'),12)
    for j in range(int(L/.234)):
        B(pt(.117+j*.234,0,.027),(.027,width-.012,.059),'patina',rot)
    for j in range(int(L)):
        for lane in ([-.79,0,.79] if width>2 else [0]):
            o=place('Street mix' if mixed else 'Sorted .50',pt(.5+j,lane,0));o.rotation_euler=rot.to_euler()
def picker(x,s,D):
    y=s*.73
    for dx in S:
        B((x+.73*dx,y,3.773),(.138,.296,1.53),'iron')
        B((x+.73*dx,y,4.396),(.17,.38,.214),'yellow')
    B((x,y,4.732),(1.76,.783,.519),'orange',None,.057)
    B((x,y,5.046),(1.886,.84,.13),'iron',None,.018)
    for t in S:
        B((x+t*.52,y,4.288),(.097,.176,.517),'steel')
        C((x+t*.52,y,4.064),.101,.277,'yellow','Y')
    C((x,y,5.21),.129,.223,'green');C((x,y,5.121),.171,.069,'shadow')
    sign('PICK   /   .50',(x,y+.418*s,4.734),1.55,.397,0 if s<0 else pi,'shadow')
    rod((x,y,4.96),(x,y*.19,4.55),.111,'teal')
    last={1:5.6,2:11.45,3:10.23}[D]
    slope((x,s*1.02,3.84),(x,s*last,3.84),.72)
    for j in range(2,int(last)+1,2):
        for t in S:B((x+.318*t,s*j,3.3 if j<10 else 3.546),(.093,.12,.62 if j<10 else .21),'slate')
    if D==1:
        slope((x,s*5.6,3.84),(x,s*12.58,6.855),.72)
        for t in S:
            for j in [7,9,11]:
                h=.68+(j-5.6)*.432
                B((x+t*.36,j*s,3+h/2),(.12,.156,h),'patina')
                beam((x+t*.36,j*s,3.1),(x+t*.36,(j+1.5)*s,3+h+.47),.093,'iron')
    elif D==2:
        for t in S:
            B((x+t*.51,11.81*s,5.061),(.14,.862,4.111),'red',None,.023)
            for z in (3.83,6.69):C((x+t*.55,11.81*s,z),.293,.159,'yellow','X',24)
        for z in (3.84,6.69):C((x,11.81*s,z),.327,.946,'iron','X',24)
        B((x,11.81*s,5.264),(.797,.647,2.85),'rubber')
        for j in range(8):
            z=3.932+.371*j
            B((x,11.325*s,z),(.747,.377,.089),'yellow')
            B((x,11.165*s,z+.092),(.747,.055,.178),'orange')
            for t in S:B((x+t*.36,11.331*s,z+.089),(.04,.378,.157),'yellow')
            for u in range(16):C((x+(u-7.5)*.036,s*11.326,z+.059),.011,.137,'brass','Y',8)
        slope((x,12.08*s,6.953),(x,12.59*s,6.854),.723)
    else:
        Y=10.24*s;z=5.385
        C((x,Y,z),.334,1.48,'iron','X',24)
        for t in S:
            X=x+t*.562
            for j in range(24):
                a=tau*j/24
                def r(rr,b):return (X,Y+rr*cos(b),z+rr*sin(b))
                beam(r(1.49,a),r(1.49,a+tau/24),.128,'orange')
                if j%3==0:beam(r(.28,a),r(1.48,a),.122,'teal')
                if t==1:
                    C((x,Y+1.45*cos(a),z+1.45*sin(a)),.105,.993,'yellow','X',10)
                    B((x,Y+1.45*cos(a),z+1.45*sin(a)),(.946,.223,.062),'iron',(a,0,0))
            for u in S:beam((X,Y,z),(X,Y+u*.962,3.072),.187,'teal')
            C((x+t*.743,Y,z),.244,.164,'yellow','X',16)
        slope((x,10.23*s,6.956),(x,12.58*s,6.854),.721)
def machine(D):
    floor(1.63,0,3,27.24,19.33,'deck')
    for s in S:
        floor(1.63,s*11.348,3.45,27.24,3.35,'slate')
        floor(-15.41,s*6.997,3,6.83,5.31,'slate')
        B((.3,8.84*s,2.077),(35.3,1.525,1.154),'iron',None,.061)
        B((.3,s*12.912,3.755),(35.57,.23,.96),'patina',None,.035)
        for j in range(18):
            x=-17+j*2
            B((x,s*12.982,3.776),(1.91,.175,.693),'teal' if D==2 else 'con' if D==1 else 'red',None,.024)
            for t in S:B((x+t*.839,s*13.09,3.8),(.087,.12,.838),'iron')
        for j in range(10):
            x=-17.65+j*3.922
            B((x,s*12.82,4.76),(.255,.32,1.96),'iron')
            if D==2:beam((x,s*12.76,3.87),(x+1.934,s*12.76,5.73),.176,'yellow')
        for x in (-9,0,10):light((x,s*6,6.63),(x,s*4,3),392,3.6)
        for y in (1.44,8.78):B((1.62,s*y,3.011),(26.6,.071,.017),'yellow')
    for x in range(-10,16,3):B((x,0,2.399),(.34,18,.52),'slate')
    B((1,0,2.118),(23.8,12,.947),'shadow',None,.115)
    # Side lighting and a continuous torsion box above each set of drive units.
    for s in S:
        B((0,s*11.385,3.22),(35.73,3.05,.216),'patina',None,.041)
        for x in (-12,0,12):
            light((x,s*16.7,2.74),(x,s*11.64,1.57),108,4.7,(.77,.873,1))
        if D==1:
            for x in range(-16,17,4):
                B((x,s*13.296,4.119),(3.872,.527,1.331),'con',(-.32*s,0,0),.081)
                for t in S:
                    u=x+t*1.684
                    B((u,13.574*s,4.129),(.143,.175,1.408),'iron',(-.32*s,0,0))
                    for z in (-.47,.47):C((u,(13.706+z*.32)*s,4.114+z),.078,.088,'steel','Y',6)
                B((x,s*13.722,4.699),(3.864,.093,.087),'yellow')
                if x%8==0:lamp((x,s*13.65,4.17),0 if s<0 else pi)
        elif D==2:
            truss((-17.4,13.221*s,3.547),(17.4,13.221*s,3.547),1.772,.164,'yellow',18)
        else:
            for x in (-12,-6,0,6,12):
                for j in range(8):
                    a=pi*j/8
                    def arc(t):return (x+2.755*cos(t),13.224*s,3.504+1.68*sin(t))
                    beam(arc(a),arc(a+pi/8),.239,'teal')
                    C(arc(a),.107,.299,'steel','Y',8)
    if studio:flush('Belts / Mixed trunk')
    # Metering throat and twin-pocket mixed trunk.
    width=12.12 if D==2 else 8.18
    B((14.83,0,3.717),(1.38,width,.48),'orange',None,.05)
    for s in S:
        beam((15.33,s*width/2,4.12),(13.42,s*.83,4.12),.228,'yellow')
        for t in range(4):C((14.617,s*(.64+t*.777),4.03),.223,.644,'steel','Y',16)
    for j in range(24):
        x=13.5-j
        for s in S:
            p=(x,s*.421,3.4)
            g=(x,s) in [(4.5,-1),(-4.5,-1),(.5,1)]
            place('BeltGate' if g else 'BeltTile',p,pi)
            if g:place('BeltGate_Arm',at(p,pi,(-.3,.38,.48)),pi-.28);place('BeltGate_Lens',p,pi)
            place('BeltTile_Surface',p,pi);place('Street mix',V(p)+Z*.44,pi)
            B((x,s*.424,3.192),(.89,.662,.381),'teal')
            B((x,s*.856,3.718),(.969,.052,.096),'yellow')
    for x,s in [(4.5,-1),(-4.5,-1),(.5,1)]:
        if studio:flush('Belts / Picker and lift '+str(x))
        picker(x,s,D)
    if studio:flush('Hull / Courier hold')
    for s in S:place('Courier_Bin',(-10.66,.667*s,3))
    B((-11.48,0,4.307),(.231,3.52,2.613),'teal')
    for y in (-1.48,1.48):B((-10.637,y,3.307),(1.56,.147,.615),'yellow')
    sign('LAST  BITE',(-11.305,0,4.719),3.08,.64,pi/2,'shadow')
    for x in (-7.5,8.5):
        for s in S:
            place('Dress_Crates',(x,6.86*s,3));place('Dress_Generator',(x+1.15,6.74*s,3))
def tower(x,y,z,h,r,k='teal'):
    C((x,y,z+h/2),r,h,k,'Z',40)
    for d in [.17,.38,h*.51,h-.32,h-.105]:C((x,y,z+d),r+.054,.13,'iron','Z',40)
    C((x,y,z+h+.18),r+.059,.36,'slate','Z',40,r*.56)
    C((x,y,z+h+.47),r*.39,.24,'iron','Z',28)
    for i in range(12):
        a=tau*i/12;C((x+r*cos(a),y+r*sin(a),z+h/2),.039,h-.337,'steel')
def stack(x,y,z,h):
    C((x,y,z+h/2),.488,h,'iron','Z',24)
    for d in (.3,.74,h-.75,h-.16):C((x,y,z+d),.536,.12,'steel','Z',24)
    C((x,y,z+h-.47),.501,.38,'yellow','Z',24)
    C((x,y,z+h+.018),.419,.037,'shadow','Z',24)
def bridge(x,y,z,l,d,h):
    B((x,y,z+h/2),(l,d,h),'teal',None,.155)
    for height,k,wid in [(.12,'iron',.24),(h-1.7,'cream',.18),(h-.22,'cream',.32),(h+.08,'iron',.48)]:
        B((x,y,z+height),(l+wid,d+wid,.16 if k=='iron' else .29),k,None,.038)
    for a,L,W in [(0,l,d),(pi,l,d),(pi/2,d,l),(-pi/2,d,l)]:
        def q(u,v,t):return at((x,y,z),a,(u,-W/2+v,t))
        n=round(L/1.12)
        for j in range(n):
            u=(j+.5)*L/n-L/2
            B(q(u,-.045,h-1),(L/n-.073,.135,1.244),'shadow',a,.037)
            B(q(u,-.122,h-1),(L/n-.192,.036,1.084),'glass',a,.014)
            B(q(u,-.155,h-1.017),(.047,.061,1.143),'patina',a)
            B(q(u,-.151,h-.731),(L/n-.128,.031,.037),'steel',a)
            B(q(u,-.037,.536),(.058,.08,.818),'sea',a)
            if j%3==0:lamp(q(u,-.23,h-.203),a)
        B(q(0,-.18,h-1.63),(L,.334,.074),'steel',a)
    for t in S:
        C((x+t*.368*l,y,z+h+1.34),.052,2.423,'iron')
        for j in range(4):C((x+t*.368*l,y,z+h+1.83+j*.182),.023,1.41-.241*j,'steel','Y')
        C((x+t*.368*l,y,z+h+2.64),.068,.166,'stop')
    B((x,y,z+h+.41),(2.421,1.338,.532),'slate',None,.072)
    for t in S:C((x+t*.56,y,z+h+.711),.472,.106,'iron','Z',24)
def truss(p,q,h,d,k='red',n=8):
    p,q=V(p),V(q)
    for z in (0,h):beam(p+Z*z,q+Z*z,d,k)
    for i in range(n):
        u=p.lerp(q,i/n)+Z*(h*(i%2));v=p.lerp(q,(i+1)/n)+Z*(h*(1-i%2))
        beam(u,v,d*.64,k);B(u,(d*1.39,d*1.39,d*1.39),'iron')
def deck(D):
    # Lift-out plot cassettes leave a sight line from the belt to each branch.
    floor(-14.86,0,7.5,5.78,23.2,'con')
    floor(13.68,0,7.5,8.14,23.2,'con')
    floor(-1.194,0,7.5,21.56,6 if D!=2 else 3.7,'con')
    for s in S:
        rail((-11.93,s*(2.89 if D!=2 else 1.77),7.5),(9.53,s*(2.89 if D!=2 else 1.77),7.5))
        for x in (-16.8,-12.43,10.15,16.81):
            B((x,8.64*s,5.048),(.522,.53,4.24),'teal')
            beam((x,8.64*s,5.136),(x,11.26*s,7.137),.267,'iron')
        for x in [-10,-2,7.67]:
            B((x,1.86*s,5.076),(.293,.316,4.15),'patina')
            beam((x,1.86*s,5.14),(x+1.71,1.86*s,7.158),.174,'iron')
        for x in [-14.93,13.865]:
            # Short overpasses allow the ring to stay continuous below the access stair.
            x=-12.84 if x<0 else 12.48
            step=1 if x<0 else -1
            B((x,s*12.957,7.382),(1.48,2.76,.236),'iron')
            for u in S:rail((x+u*.69,s*11.55,7.5),(x+u*.69,s*(13.36 if u==step else 14.28),7.5))
            rail((x-.69,s*14.28,7.5),(x+.69,s*14.28,7.5))
            for j in range(9):
                X=x+step*(.874+j*.262)
                B((X,s*13.837,7.458-j/6),(.258,.922,.084),'slate')
                B((X+step*.105,s*13.837,7.505-j/6),(.042,.924,.016),'yellow')
            for y in (13.406,14.278):
                u=(x+step*.73,s*y,7.5);v=(x+step*3.11,s*y,6)
                beam(V(u)-Z*.091,V(v)-Z*.091,.121,'iron');rail(u,v)
        for x in (-17.67,17.651) if s<0 else ():
            rail((x,-11.5,7.5),(x,11.5,7.5))
        rail((-17.65,s*11.52,7.5),(-13.567,s*11.52,7.5))
        rail((13.211,s*11.52,7.5),(17.65,s*11.52,7.5))
    place('City_Pad',(-14.83,0,7.5),pi/2)
    for x in (-14.81,13.61):
        for y in (-7.64,7.64):
            for s in S:
                B((x+2.24*s,y,7.508),(.05,5.065,.015),'yellow')
                B((x,y+2.51*s,7.508),(4.51,.05,.015),'yellow')
    if D==1:
        bridge(13.48,0,7.5,5.56,13.88,2.91)
        for s in S:
            place('Container',(-14.75,s*7.88,7.5),pi/2)
            for j in (-1,1):stack(-14.87+1.08*j,s*5.167,7.5,4.86 if j==1 else 4.17)
            for j in range(7):
                x=-10.29+j*3.012
                B((x,s*3.021,7.22),(2.91,.5,1.17),'con',(s*-.225,0,0),.071)
                for t in S:B((x+t*1.24,s*3.28,7.22),(.108,.117,1.29),'iron',(s*-.225,0,0))
        place('City_House',(-7.2,0,7.5))
        for t in S:
            tower(1.734*t,0,7.5,2.12,1.42,'patina')
        sign('01    /    KEEL',(16.376,0,8.11),5.84,.783,pi/2)
    elif D==2:
        for s in S:
            y=s*9.86
            truss((-15,y,7.84),(14,y,7.84),2.46,.28,'yellow',12)
            for x in (-15,14):
                B((x,y,8.99),(.711,.72,3.022),'iron')
                for t in S:beam((x+1.76*t,y,7.5),(x,y,10.29),.232,'red')
            for x in [-9,-3,3,9]:
                beam((x,y,8.03),(x,12.75*s,5.65),.163,'yellow')
                rod((x,y,10.39),(x,12.77*s,5.682),.053,'iron')
            for t in S:
                beam((6.31+t*3.12,y,10.29),(6.31+t*.81,s*8.17,16.73),.464,'red')
                beam((6.31+t*.81,s*8.17,16.73),(6.31+t*.81,s*8.17,18.53),.363,'red')
            B((6.31,y,10.554),(7.518,.714,.511),'iron')
        for x in (5.5,7.12):
            for j in range(15):
                y=-10.5+j*1.5
                C((x,y,18.989),.029,.855,'yellow')
            for z in (18.946,19.399):C((x,0,z),.035,21.1,'yellow','Y')
        for y in (-10.54,10.54):
            for x in (5.5,7.12):
                C((x,y,18.847),.106,.427,'iron');C((x,y,19.164),.093,.227,'stop')
        for t in S:truss((6.31+t*.81,-10.62,16.76),(6.31+t*.81,10.62,16.76),1.78,.298,'red',12)
        for y in (-10,-7,-4,-1,2,5,8,10):beam((5.5,y,16.76),(7.12,y,16.76),.263,'iron')
        B((6.31,3.37,16.395),(2.59,2.484,.645),'yellow',None,.068)
        for u in S:rod((6.31+u*.589,3.37,16.16),(6.31+u*.589,3.37,12.33),.046,'shadow')
        B((6.31,3.37,12.27),(1.661,.84,.698),'orange',None,.066)
        for u in S:beam((6.31+u*.61,3.37,12.11),(6.31+u*1.12,3.37,10.807),.235,'iron');beam((6.31+u*1.12,3.37,10.807),(6.31+u*.31,3.37,10.32),.226,'iron')
        bridge(13.28,-3.92,7.5,4.66,6.25,3.94)
        sign('HIGHLINE    /    02',(7.33,0,17.628),7.55,1.32,pi/2,'red')
        for s in S:place('City_House',(-14.57,6.334*s,7.5),pi)
    else:
        for s in S:
            for x in (-14.78,13.69):
                y=s*7.191;r=2.621 if x<0 else 3.132
                tower(x,y,7.5,7.01 if x<0 else 5.12,r,'teal' if x<0 else 'cream')
                H=14.51 if x<0 else 12.62
                for j in range(24):
                    a=tau*j/24
                    def foot(t,z):return (x+(r+.06)*cos(t),y+(r+.06)*sin(t),H+z)
                    rod(foot(a,.05),foot(a,.84),.034,'yellow')
                    for z in (.44,.84):rod(foot(a,z),foot(a+tau/24,z),.035,'yellow')
                for a in ((pi,pi/2) if x<0 else (0,pi/2)):
                    sign(('B' if x<0 else 'F')+('1' if s<0 else '2'),at((x,y,9.18),a,(0,-r-.1,0)),1.43,1.15,a,'iron','cream')
                for u in S:
                    C((x+u*.285,y+s*(r+.155),.5*(H+7.54)),.036,H-7.42,'steel')
                for j in range(int((H-7.5)/.284)):C((x,y+s*(r+.155),7.76+j*.284),.026,.6,'steel','X')
                for j in range(2):C((x,y,10.38+j*.425),r+.072,.293,'orange','Z',48)
                for j in range(2):
                    dx=(1 if x<0 else -1)*(r+.51+j*.405)
                    rod((x+dx,y,3.025),(x+dx,y,11.87),.168,'rust')
                    rod((x+dx,y,11.87),(x,y,11.87),.168,'rust')
            for j in range(4):
                x=-8.2+j*5.2
                C((x,s*3.45,5.073),1.64,4.153,'teal','Z',28)
                C((x,s*3.45,7.328),1.76,.382,'slate','Z',28)
                C((x,s*3.45,7.56),1.533,.104,'patina','Z',28)
                for z in [3.54,6.81]:C((x,s*3.45,z),1.72,.225,'orange','Z',28)
        B((-7.94,0,10.761),(4.83,4.174,6.522),'patina',None,.21)
        for z in (8.18,10.54,13.77):
            B((-7.94,0,z),(5.08,4.39,.173),'iron',None,.025)
        for a in (0,pi):
            for x in (-9.736,-8.117,-6.495):
                for j in range(9):B((x,2.107*(1 if a else -1),11.028+j*.232),(1.271,.133,.124),'iron',(.19,0,0))
        for y in (-1.136,-.742,.742,1.136):
            C((-5.428,y,10.679),.107,6.232,'orange')
            for j in range(4):C((-5.428,y,8.286+j*1.547),.144,.146,'steel')
        sign('03',(-5.486,0,11.38),1.156,1.605,pi/2,'shadow')
        bridge(-7.94,0,14.02,6.565,7.308,3.216)
        for s in S:stack(-1.18,s*1.436,7.5,5.76)
        sign('03    /    DRUMHOUSE',(-4.543,0,14.676),6.2,.774,pi/2)
        place('City_House',(13.461,0,7.5))


def breakwater():
    for k,p in [('City_Hull',O),('City_House',(9.4,0,4.2)),('City_Depot',(2.5,0,4.2)),('City_Stairs',(-12,0,4.2)),('City_Ramp',(-1,-8,.9))]:place(k,p)
    for t in S:
        for u in S:place('City_Track',(7.4*t,6.6*u,0))
        for k in ('City_Shoe','City_Trunk','City_Trunk_Surface'):place(k,(12,4.4*t,1.6))
    for x in (-8.8,-5.79,5.48,8.49):place('City_Panel',(x,-7.595,4.2),-pi/2)
def shot(D,kind):
    closed=kind not in ('cutaway','scale')
    hidden=set()
    if not closed:hidden.add('street')
    if kind!='front':hidden.add('frontcar')
    if kind!='stern':hidden.add('sterncar')
    if kind=='cutaway':hidden.add('roof')
    for group,obs in parts.items():
        for o in obs:o.hide_render=group in hidden
    cam.data.type='PERSP';sc.view_settings.exposure=.57
    sc.render.film_transparent=not closed
    if kind=='front':eye=(56,-49,18.1);target=(1,-1,4.7 if D==1 else 6.61);lens=41.5
    if kind=='stern':eye=(-61,-31,15.4);target=(-5,0,4.24 if D==1 else 6.15);lens=40
    if kind=='catwalk':
        eye=(-3.14,-13.816,7.65);target=(3.432,-12.695,5.81);lens=13.37
        if D==2:eye=(-2.967,-13.703,7.65);target=(3.432,-12.86,6.32);lens=13.19
        if D==3:eye=(-2.74,-13.791,7.65);target=(3.432,-13.15,5.97);lens=13.57
    if kind=='cutaway':
        eye=(17,-69,89);target=(.6,0,3.4);lens=48;cam.data.type='ORTHO';cam.data.ortho_scale=74
    if kind=='scale':
        eye=(54,-84,38);target=(1,0,5.2);lens=45;cam.data.type='ORTHO';cam.data.ortho_scale=62
    if kind=='stern':sun.location=(-38,-18,37)
    elif kind=='catwalk':sun.location=(13,-19,25)
    else:sun.location=(35,-29,39)
    sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
    cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
    sc.render.image_settings.color_mode='RGB' if closed else 'RGBA'
    sc.render.image_settings.compression=15
    sc.render.resolution_percentage=(45 if draft else 100) if kind!='scale' else (38 if draft else 63)
    out=work if draft or not closed else dest
    path=out/(str(D)+'-'+names[D]+'-'+kind+'.png')
    sc.render.filepath=str(path);bpy.context.view_layer.update()
    if studio:return
    if kind=='cutaway':
        marks={'SCOOPS':(23,1,1.4),'MIXED BELT':(8.7,0,3.87),'PICKER':(.5,.75,4.85),'RISER':(4.5,-10.58 if D!=2 else -11.69,5.88),'EDGE BELT':(-8,-13,6.86),'GUN':(0,-15.63,7.4),'COURIER':(-10.63,.64,3.97)}
        coords={k:list(world_to_camera_view(sc,cam,V(v)))[:2] for k,v in marks.items()}
        path.with_suffix('.json').write_text(json.dumps(coords))
    log('render',path);bpy.ops.render.render(write_still=True);log('done',kind)
def pack_review_maps():
    # Pack the actual reduced PNG bytes, rather than reopening a source-size FBX map.
    cache_dir=work/'review_textures'
    cache_dir.mkdir(exist_ok=True)
    for im in list(bpy.data.images):
        if im.source!='FILE' or not im.users:continue
        lim=1024 if any(k in im.name for k in ['City_','Cart_Body','Ruin_','PileGround','Ground_Yard','BeltTile','Auto_50']) else 512
        file=cache_dir/im.name
        x,y=im.size
        assert x*y,im.name
        if not file.exists():
            if max(x,y)>lim:
                scale=lim/max(x,y);im.scale(round(x*scale),round(y*scale))
            im.save(filepath=str(file),save_copy=True)
        if im.packed_file:im.unpack(method='REMOVE')
        raw=file.read_bytes()
        assert raw[:4]==bytes([137,80,78,71]),file
        im.filepath_raw='//textures/'+im.name
        im.pack(data=raw,data_len=len(raw))
        assert im.packed_file and im.packed_file.size==len(raw),im.name
def repack(D):
    file=dest/(str(D)+'-'+names[D]+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=True,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    pack_review_maps()
    bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
    verify_review(D)
def save_review(D):
    global cam
    from mathutils import Matrix
    label=names[D].title()
    bpy.context.preferences.filepaths.save_version=0
    sc.name=label+' | Land ship study'
    sc.frame_start=1;sc.frame_end=49;sc.render.fps=24
    sc.timeline_markers.new('Forward',frame=1);sc.timeline_markers.new('Reverse',frame=25)
    sc.frame_set(1)
    cams={}
    for kind in ('stern','catwalk','cutaway','front'):
        shot(D,kind)
        o=cam.copy();o.data=cam.data.copy();o.name=o.data.name=kind.title()
        o.data.display_size=.64;sc.collection.objects.link(o);cams[kind]=o
    bpy.data.objects.remove(cam,do_unlink=True);cam=cams['front'];sc.camera=cam
    sc.render.filepath='//'+names[D]+'-inspection.png'
    sc.render.use_simplify=True;sc.cycles.texture_limit='1024'
    sc.view_layers[0].name='Whole ship'
    sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='METERS'
    # Convert sign outlines for portability. No dependency on installed fonts.
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    for group,obs in parts.items():
        for i,o in enumerate(obs):
            if o.type=='FONT':
                me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)
                title='Stencil • '+o.name
                a=bpy.data.objects.new(title,me);sc.collection.objects.link(a)
                a.matrix_world=o.matrix_world.copy()
                if not me.materials:me.materials.append(o.data.materials[0])
                bpy.data.objects.remove(o,do_unlink=True);obs[i]=a
    # Consolidate by function. Repeated FBXs, shoes, wheels and trays share their data.
    groups={}
    def coll(key):
        if key not in groups:
            tokens=key.split(' / ')
            parent=coll(' / '.join(tokens[:-1])) if len(tokens)>1 else sc.collection
            c=bpy.data.collections.new(tokens[-1]);parent.children.link(c);groups[key]=c
        return groups[key]
    for j,k in enumerate(('Hull','Tracks','Catwalk','Guns','Belts','Garage','Top deck','Street','Cameras','Lighting')):
        coll(k).color_tag='COLOR_0'+str(1+j%8)
    def sortobj(o,key):
        c=coll(key)
        c.objects.link(o)
        for p in list(o.users_collection):
            if p!=c:p.objects.unlink(o)
        o.hide_render=False;o.hide_viewport=False
    for o in cams.values():sortobj(o,'Cameras')
    mapping={'roof':'Top deck','frontcar':'Street / Scout and scale figure','sterncar':'Street / Arriving scout','street':'Street','base':'Hull'}
    for layername,obs in parts.items():
        key=mapping.get(layername,layername)
        for o in obs:
            k=key
            if o.type=='LIGHT':
                k='Lighting';o.name='Daylight' if o==sun else 'Work light'
            elif key=='Street':
                if o.data.name.startswith(('Pile','SM_Pile')) or o.name.startswith('Pile'):k='Street / Loose ammo ground'
                else:k='Street / Road and skyline'
            if ' / ' in o.name:
                o.name=o.name.replace('roof / ','Upper works / ').replace('street / ','Roadside / ')
            if layername=='frontcar' and not o.name.startswith('Cart'):o.name='1.80 m figure • '+o.name
            sortobj(o,k)
        if key.startswith('Guns / '):
            base=next(o for o in obs if o.name.startswith('Auto_Base'))
            anchor=bpy.data.objects.new(key.split(' / ')[1]+' • move station',None)
            anchor.empty_display_type='CIRCLE';anchor.empty_display_size=.63
            anchor.location=base.location-Z*1.043;coll(key).objects.link(anchor)
            inv=Matrix.Translation(-anchor.location)
            for o in obs:o.parent=anchor;o.matrix_parent_inverse=inv
    # Simpler, no-script visibility controls. Each layer references the same model.
    main=sc.view_layers[0]
    main.layer_collection.children['Street'].children['Arriving scout'].exclude=True
    back=sc.view_layers.new('Stern approach')
    back.layer_collection.children['Street'].children['Scout and scale figure'].exclude=True
    cut=sc.view_layers.new('Cutaway')
    for k in ('Top deck','Street'):cut.layer_collection.children[k].exclude=True
    for l in (back,cut):l.use=False
    bpy.context.window.view_layer=main
    sc.frame_set(1);bpy.context.view_layer.update()
    for k,m in mats.items():
        bs=m.node_tree.nodes.get('Principled BSDF')
        if bs:m.diffuse_color=bs.inputs[0].default_value
    for k,me in db.items():
        if k not in ['Pin shoe','Street mix','Sorted .50'] and len(me.materials)==1:
            me.materials[0].diffuse_color=mats['orange' if k.startswith('Cart') else 'yellow' if k=='City_Shoe' else 'slate' if k.startswith(('Belt','Auto')) else 'patina'].diffuse_color
    # The saved viewport orbits the hull, independent of camera selection.
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            space=area.spaces.active;space.clip_start=.035;space.clip_end=1600
            space.lens=50;space.overlay.show_overlays=False
            space.shading.type='SOLID';space.shading.color_type='MATERIAL'
            space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
            region=space.region_3d;region.view_location=(1,0,5.5);region.view_distance=49
            region.view_rotation=cam.rotation_euler.to_quaternion();region.view_perspective='PERSP'
    bpy.ops.object.select_all(action='DESELECT')
    note=bpy.data.texts.new('START HERE')
    note.write(label.upper()+'   /   WRONG CALIBER\n\nOrbit with the middle mouse button. Z, then M opens Material Preview.\n'
        'Select a camera in Cameras, then Ctrl Numpad 0. Front is active on opening.\n'
        'Use the view layer menu for Whole ship, Stern approach or Cutaway.\n'
        'Choose the matching camera separately. Hide Street, or only Loose ammo ground, to speed up inspection.\n'
        'The Guns collection contains one move handle per station. All belt modules retain their original scale.\n'
        'Frames 1 to 49 show a stationary track test, forward then reverse. Frame 1 is the design pose.\n'
        'The ammo, crane, plough and garage are static studies. No game code or external assets required.\n')
    bpy.data.orphans_purge(do_recursive=True)
    pack_review_maps()
    sc.frame_set(1)
    file=dest/(str(D)+'-'+names[D]+'.blend')
    log('saving',file)
    bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
    verify_review(D)
def verify_review(D):
    file=dest/(str(D)+'-'+names[D]+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=True,use_scripts=False)
    s=bpy.context.scene
    images=[i for i in bpy.data.images if i.source=='FILE' and i.users]
    missing=[im.name for im in images if not im.packed_file or not im.size[0] or not im.size[1]]
    assert len(images)>60 and not missing,missing
    assert max(max(im.size) for im in images)<=1024,[(i.name,i.size[:]) for i in images if max(i.size)>1024][:3]
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=True,packed=False),bpy.utils.blend_paths(absolute=True,packed=False)
    assert s.camera.name=='Front' and {o.name for o in s.objects if o.type=='CAMERA'}=={'Front','Stern','Catwalk','Cutaway'}
    assert all(len(bpy.data.collections[k].all_objects)>0 for k in ('Hull','Tracks','Catwalk','Guns','Belts','Garage','Top deck','Street','Loose ammo ground'))
    assert all(not o.hide_render and not o.hide_viewport for o in bpy.data.collections['Top deck'].all_objects)
    assert s.view_layers['Cutaway'].layer_collection.children['Top deck'].exclude
    assert not s.view_layers['Whole ship'].layer_collection.children['Top deck'].exclude
    pads=[o for o in s.objects if ' link ' in o.name and o.type=='MESH']
    assert len(pads)=={1:344,2:372,3:336}[D] and len({o.data for o in pads})==1,len(pads)
    s.frame_set(1);p=pads[0].location.copy()
    s.frame_set(25);delta=(pads[0].location-p).length;assert delta>2
    s.frame_set(49);assert (pads[0].location-p).length<.001
    s.frame_set(1)
    assert all(abs(n-1)<1e-5 for o in bpy.data.collections['Belts'].all_objects for n in o.scale)
    log('REOPEN PASS',s.name,len(s.objects),'objects',len(images),'packed images, no external paths',len(pads),'links',round(delta,3),'m of travel',round(file.stat().st_size/1e6,1),'MB')


def build(D):
    global sun
    random.seed(317);init();sun=light((33,-30,35),O,3.65,.143,(1,.822,.638),True)
    if not D:breakwater()
    else:
        templates();tracks(D);log('running gear')
        if studio:flush('Hull / Machine deck')
        machine(D)
        if studio:flush('Hull / Bow')
        bow(D)
        if studio:flush('Garage / Reverse gear and bay')
        stern(D);log('machine')
        if studio:flush('Catwalk / Ring')
        ring(D);flush('roof');log('ring');deck(D);flush('street')
        if any(v in views for v in ('front','stern','catwalk')):
            environment();flush('frontcar');car((14.94,-16.68,.014),.18);person((17.51,-16.44,.015));flush('sterncar');car((-31.07,-.663,.02),.146)
        flush();log('assembled',len(sc.objects))
    for o in sc.objects:
        if o.name.startswith('Belt'):assert all(abs(n-1)<.00001 for n in o.scale),o.name
    if D and studio:
        save_review(D)
    else:
        for k in views if D else ['scale']:shot(D,k)
allviews=['front','stern','catwalk','cutaway','scale']
views=[k for k in allviews if k in args] or allviews
for D in [int(a) for a in args if a in ('1','2','3','0')] or ([1,2,3] if studio else [1,2,3,0]):
    if 'repack' in args:repack(D)
    elif 'verify' in args:verify_review(D)
    else:build(D)

