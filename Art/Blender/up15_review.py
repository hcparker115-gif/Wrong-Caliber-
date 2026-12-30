"""Review readbacks in Blender cm. Cameras are in metres. No source meshes in these stills."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from up15_kit import *
from up15_models import seats
import bt13_review as stage
from bt13_review import put
from wk14_review import light,placed
def up(k,p=O,yaw=0,pitch=0):
    return put('UP_'+k,p,rd(yaw),rd(pitch))

def train(loaded=True):
    up('Train_Loco')
    up('Train_Lens')
    for x in (-308,-608):up('Train_Wagon',(x,0,0))
    up('Train_Claw',(-693,0,74),-9 if loaded else 0)
    if loaded:
        for x in (-365,-258):
            put('BW_Crate',(x,0,74))
            put('BW_Crate_Lid',(x,43,144))
    for s in S:light((158,46*s,135),6,.11,(1,.72,.38))

def dock():
    up('Cradle')
    for y in (816,1116):up('Davit',(-2510,y,385))
    placed(lambda:train(False),(-2750,658,385),-pi/2)

def station(x,y,z,cal='50',tilt=0):
    p=(x,y,z)
    for k in ('BW_Station','Auto_Base','Auto_Yoke','Auto_'+cal):
        put(k,(x,y,z+(0 if k=='BW_Station' else (155 if k in ('Auto_Base','Auto_Yoke') else 185))),-pi/2,rd(tilt if k=='Auto_'+cal else 0))
def bucket(t):
    t%=752+48*pi
    if t<376:return (24,0,44+t),0
    if t<376+24*pi:a=(t-376)/24;z=420
    elif t<752+24*pi:return (-24,0,420-(t-376-24*pi)),pi
    else:a=(t-752)/24;z=44
    return (24*cos(a),0,z+24*sin(a)),a
def elevator(x):
    up('Lift',(x,-1300,420))
    for j in range(28):
        p,a=bucket((752+48*pi)*j/28)
        put('BW2_Lift_Bucket',V((x,-1300,420))+V(p),0,-a)
def gallery():
    for x in (-1350,-450,450,1350):
        for k in ('Gallery','Gallery_Rail','Trough'):up(k,(x,-1500,420))
        for k,z in [('Top',0),('Mid',-102),('Low',-204)]:
            up('Ladder_'+k,(x,-1482,420+(z if x in (-450,1350) else 0)),-90)
        for i,t in enumerate(seats):
            if i in ((0,2) if x<0 else (1,3)):
                station(x+t,-1525,751,'50' if i%3==0 else '762',-7+i*4)
        for t in range(-414,420,18):
            if (t//18)%11>7:continue
            put('Ammo_50',(x+t,-1382,779),-pi/2)
        for t in (-220,220):station(x+t,-1525,420,'50',3)
        light((x,-1440,712),58,.35,(1,.8,.48))
    for x in (-1800,1800):up('Gallery_End',(x,-1500,420),180 if x>0 else 0)
    for x in range(-1950,2000,100):
        if x in (-650,1150):
            elevator(x)
            continue
        for k in ('','_Surface_A','_Surface_B'):put('BW2_Edge2_100'+k,(x,-1300,420),pi)
def street():
    for i,x in enumerate((-1550,-1050,-550,-50,450,950)):
        put('BW3_Plot',(x,-1000,420))
        shop=('Pawn','Welder','Kiosk','Chemist','Gunsmith','Kiosk')[i]
        for s in ('','_Lens'):put('FK_'+shop+s,(x,-1000,424.6),-pi/2)
    for x in (-1300,-800,-300,200,700):
        for k in ('StreetLamp','StreetLamp_Lens'):up(k,(x,-1226,420),-90)
        light((x,-1302,726),48,.24,(1,.66,.27))
        if x<700:up('Bunting',(x+250,-1226,760))
    for x,k in [(-1300,'Planter'),(-800,'Bench'),(-300,'Planter'),(200,'Bench'),(700,'Planter')]:
        up(k,(x,-1052,420),90)
    up('PostBox',(-300,-1179,420))
    up('Sign',(-683,-1230,420))
    up('PostBox',(700,-1185,420))
def road():
    # Simple broken verges, worn stop line and individual curb stones.
    def paving(mat,p,size):
        bpy.ops.mesh.primitive_cube_add(size=1,location=p)
        o=bpy.context.object
        o.dimensions=size
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        o.data.materials.append(mat)
    asphalt=w.mat('Tarred road','#4e5050',.9,wear='#74706a',wear_metal=0,var=.28,bump=.32,scale=.07)
    stripe=w.mat('Old road paint','#d7bb81',.8,wear='#5b534b',wear_amt=.25,scale=.13)
    kerb=w.mat('Kerb','#958674',.86,wear='#756451',var=.21,scale=.2)
    paving(asphalt,(0,0,-.08),(140,7,.16))
    for i in range(-14,15):
        paving(stripe,(i*3.1,1.56,.001),(1.57,.105,.002))
        paving(kerb,(i*1.2,3.54,.07),(1.18,.29,.22))
    for y in (-2.73,2.99):paving(stripe,(0,y,.001),(140,.08,.002))
    for k,p,a in [('Ruin_A',(-2750,1830,0),.42),('Ruin_C',(1090,2380,0),.48),
                  ('Water_Tower',(-450,6100,0),-.15),('Dress_Cone',(-1130,294,0),.2),
                  ('Dress_Crates',(-950,456,0),-1.1)]:put(k,p,a)
    train()
def ship():
    stage.yard()
    for o in list(bpy.context.scene.objects):
        if o.name.startswith(('BW3_Plot','FK_Gunsmith','GS_')):o.hide_render=True
    stage.bridge()
    dock()
    street()
    gallery()
    placed(gallery,O,pi)
def render():
    draft='--draft' in args
    target=V((0,0,7))
    views={
        'train':((6.75,-8.7,3.65),(-2.23,0,1),46,1900,1050),
        'gallery':((-13.95,-28.45,11.25),(-5.05,-14.9,6.91),36,1920,1080),
        'walk':((-11.55,-14.02,5.85),(-5.3,-14.36,5.87),20,1720,1080),
        'up':((-11.11,-14.52,9.15),(-5.25,-15.4,8.4),22,1770,1090),
        'street':((-10.95,-17.24,6.1),(-6.12,-11.87,6.21),29,1860,1100),
        'stern':((-39.3,3.45,9.31),(-26.3,9.7,4.73),39,1880,1120),
        'far':(target+V((-.55,-1,.46)).normalized()*80,(-1,0,7.2),40,2040,1180)}
    for names in [('train',),('street',),('gallery','walk','up','stern','far')]:
        if not set(args).intersection(names):continue
        init()
        stage.cache.clear()
        stage.environment()
        if 'train' in names:road()
        elif 'street' in names:
            for k in ('Hull','Rails'):put('BW3_'+k)
            street()
            stage.bridge()
        else:ship()
        sc=bpy.context.scene
        sc.cycles.max_bounces=3
        sc.cycles.samples=3 if draft else 9
        sc.render.resolution_percentage=48 if draft else 100
        sc.render.image_settings.quality=96
        sc.cycles.texture_limit_render='1024' if draft else '2048'
        for k in names:
            if k not in args:continue
            eye,aim,lens,W,H=views[k]
            cam=sc.camera
            cam.location=eye
            cam.data.lens=lens
            cam.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler()
            sc.render.resolution_x=W
            sc.render.resolution_y=H
            if k=='far':
                for o in sc.objects:
                    if o.name.startswith(('Ruin_','Water_Tower')):o.hide_render=True
            print('CAMERA',k,flush=True)
            sc.render.filepath=str(Path(w.RENDERS)/('UP_'+k+('_proof' if draft else '')+'.jpg'))
            bpy.ops.render.render(write_still=True)
if __name__=='__main__':render()
