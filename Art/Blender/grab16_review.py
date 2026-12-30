"""Five scale photographs of the exported FBXs. -- draft | still [Open Closed Large Hopper Rest]"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sv16_kit import *
import random
from mathutils import Quaternion
init16()
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.render.threads_mode='FIXED'
scene.render.threads=3
scene.cycles.samples=3 if 'draft' in args else 7
scene.cycles.max_bounces=4
scene.cycles.use_denoising=True
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.36
scene.render.image_settings.file_format='PNG'
scene.render.resolution_percentage=48 if 'draft' in args else 88
scene.world=bpy.data.worlds.new('North light')
scene.world.color=(.47,.57,.67)
master={}
def declare(name,data):
    o=bpy.data.objects.new(name,data)
    scene.collection.objects.link(o)
    return o
def loc(p):return V((p[0],-p[1],p[2]))*.01

def inst(n,p=O,yaw=0,roll=0,scale=1):
    if n not in master:
        o=h.load(n)
        master[n]=o.data
        for c in list(o.users_collection):c.objects.unlink(o)
    o=declare(n,master[n])
    o.location=loc(p)
    o.rotation_euler=(-rd(roll),0,-rd(yaw))
    o.scale=(scale,)*3
    return o

def paint(name,c,rough=.58):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=w._hex('#'+c)
    b.inputs['Roughness'].default_value=rough
    return m
ground=w.mat('Concrete under the gantry','#887f70',.89,wear='#9a9586',wear_metal=0,wear_rough=.9,wear_amt=.14,
             dirt_amt=.02,var=.4,bump=.29,scale=.41,edge=.002)
rope=paint('Wire','37332f')
line=paint('Chalk','b5a887')
dark=paint('Sawcut','514939')
w.box((80,80,.12),(0,0,-.06),ground,0)
for j in (-2,2):
    w.box((40,.009,.0003),(0,j*.86,.00005),dark,0)
    w.box((.009,40,.0003),(j*.88,0,.00005),dark,0)
for i in range(-15,16):
    w.box((.29,.033,.0006),(i*.4,1.275,.0003),line,0)
cam=declare('Plate',bpy.data.cameras.new('Plate'))
scene.camera=cam
cam.data.type='ORTHO'
lights=[]
for j,c in enumerate([(1,.88,.73),(.78,.88,1),(1,.98,.9)]):
    obj=declare('Softbox',bpy.data.lights.new('Softbox','AREA'))
    obj.data.shape='DISK'
    obj.data.color=c
    lights.append(obj)
stage=set(scene.objects)
def grab(z,angle=0,large=False,cables=True):
    inst('SV_Grab_Head',(0,0,z))
    for s in S:
        inst('SV_Grab_JawL' if large else 'SV_Grab_Jaw',(0,s*16,z-112),180 if s<0 else 0,angle)
        if cables:w.cyl(.0228,5,(.231*s,0,z*.01+2.5),rope,'Z',10,0)
def heap():
    rng=random.Random(401)
    for x,y,z,rot in [(-28,-30,0,90),(24,26,0,38),(-24,31,0,-71),(30,-22,0,135),(0,1,13,12)]:
        inst('Pile_L0',(x,y,z),rot)
    for n in range(105):
        a=rng.uniform(0,tau)
        r=rng.uniform(76,153)
        x,y=r*cos(a),r*sin(a)
        k=rng.choice(('762','556','50','12ga','40mm'))
        o=inst('Ammo_'+k,(x,y,0),rng.uniform(0,360))
        o.rotation_euler.y=pi/2
        o.location.z=max(abs(p[0]) for p in o.bound_box)

def shot(name,z,az,el,span,barrel,ratio):
    t=rd(az)
    f=V((sin(t),-cos(t),0))
    right=V((cos(t),sin(t),0))
    up=V((0,0,1))
    v=f*cos(rd(el))+up*sin(rd(el))
    centre=up*z*.01+right*(.16 if name!='Open' else .095)
    cam.location=centre+v*12
    cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=span*.01
    pos=right*(barrel*.01)-f*.32
    drum=inst('Fuel_Drum',(pos.x*100,-pos.y*100,0),az*-1)
    print('SCALE drum cm',np.round(np.ptp(np.array(drum.bound_box),axis=0)*100,2),flush=True)
    for ob,(offset,power,size) in zip(lights,[(f*.54-right*.73+up*1.1,55,.78),
            (-f*.64+right*.51+up*.78,50,.59),(f*.8+right*.41+up*.4,9,1.23)]):
        ob.location=centre+offset*(span*.01)
        ob.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
        ob.data.energy=power*(span*.01)**2
        ob.data.size=size*span*.01
    scene.render.resolution_x,scene.render.resolution_y=ratio
    scene.render.filepath=str(out/('SV_Grab_'+name+'.png'))
    bpy.ops.render.render(write_still=True)
    for ob in set(scene.objects)-stage:ob.hide_render=True

def want(k):
    return k in args or not set(args).intersection(('Open','Closed','Large','Hopper','Rest'))
if want('Open'):
    grab(269,46)
    heap()
    shot('Open',125,66,16,501,204,(1640,1180))
if want('Closed'):
    grab(274)
    shot('Closed',137,40,13,385,162,(1400,1300))
if want('Large'):
    grab(305,0,True)
    shot('Large',153,56,16,467,196,(1480,1320))
if want('Hopper'):
    inst('SV_Grab_Hopper')
    shot('Hopper',66,29,43,440,191,(1540,1230))
if want('Rest'):
    inst('SV_Grab_Rest')
    shot('Rest',38,31,28,320,138,(1460,930))
