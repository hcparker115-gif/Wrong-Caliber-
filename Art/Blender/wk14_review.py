"""Render only readbacks. Review positions are in Blender cm except the cameras (m)."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wk14_kit import *
import bt13_review as stage
from bt13_review import put

def light(p,energy,size,color):
    data=bpy.data.lights.new('Works practical','POINT')
    data.energy=energy
    data.color=color
    data.shadow_soft_size=size
    obj=bpy.data.objects.new('Works practical',data)
    bpy.context.collection.objects.link(obj)
    obj.location=V(p)*.01

def hall():
    put('WK_Press')
    put('WK_Press_Lens')
    for j,x in enumerate(stations):
        put('WK_Press_Ram',(x,-56,230-(4,60,27)[j]))
        put('WK_Press_Wheel',(x,-151,263),0,rd(j*39+11))
        light((x,-114,178),33,.42,(1,.68,.35))
    light((-351,-207,131),60,.48,(1,.16,.025))
    put('WK_Pocket',(-405,0,190)).rotation_euler.x=.13
    for s in S:
        for stem in ('BW_Belt100','BW_Belt100_Surface'):
            put(stem,(s*430,0,0))

def shop(detail):
    put('WK_Assembly')
    put('WK_Assembly_Lens')
    yaw=rd(-13 if detail else -27)
    shoulder=V((-79,94,260))
    put('WK_Assembly_Arm',shoulder,yaw)
    put('WK_Assembly_Fore',shoulder+Matrix.Rotation(yaw,3,'Z')@V((126,0,0)),yaw,rd(-10))
    light((10,-94,180),41,.32,(1,.74,.43))
    light((-52,0,280),64,.62,(1,.85,.59))
    if detail:
        put('WK_Receiver',(-5,0,95))
        put('WK_Drum',(-19,-69,129))
    else:
        put('WK_Barrel_Short',(-53,0,114))
        put('WK_Barrel_Long',(-53,46,114))

def placed(fn,loc,yaw=0):
    start=set(bpy.context.scene.objects)
    fn()
    rot=Matrix.Rotation(yaw,3,'Z')
    for o in set(bpy.context.scene.objects)-start:
        o.location=V(loc)*.01+rot@o.location
        o.rotation_euler.z+=yaw

def line():
    stage.bridge()
    stage.yard()
    for o in bpy.context.scene.objects:
        if o.name.startswith('FK_Gunsmith'):o.hide_render=True
        if o.name.startswith(('BW2_Crane_Bridge2','BW3_Crane_Sleeve','BW3_Crane_Boom_Tip','BW2_Crane_Head','BW2_Crane_Hook')):
            o.location.x+=5.6
    placed(hall,(-850,-1000,424.6))
    placed(lambda:shop(True),(400,-1000,424.6),-pi/2)
    stage.environment()
    for o in bpy.context.scene.objects:
        if o.name.startswith(('Ruin_','Water_Tower')):o.hide_render=True

def render():
    draft='--draft' in args
    for family,names in [('hall',['hall','hall_in']),('shop',['shop','shop_bench']),('yard',['deck','far'])]:
        if not set(args).intersection(names):continue
        init()
        stage.cache.clear()
        if family=='hall':hall()
        if family=='yard':line()
        for k in names:
            if k not in args:continue
            if family=='shop':
                init()
                stage.cache.clear()
                shop(k=='shop_bench')
            sc=bpy.context.scene
            sc.cycles.max_bounces=3
            sc.cycles.use_denoising=True
            sc.render.resolution_percentage=45 if draft else 100
            sc.render.image_settings.quality=96
            file='WK_'+k+('_proof' if draft else '')+'.jpg'
            if family!='yard':
                obs=[o for o in sc.objects if o.type=='MESH' and not o.get('studio')]
                ang,elev,centre,radius,lens,W,H={
                   'hall':(-18,15,(0,0,2.36),3.88,54,1830,1200),
                   'hall_in':(65,12,(-.82,0,2.24),4.12,52,1600,1270),
                   'shop':(-74,10,(0,0,2.0),3.06,55,1450,1360),
                   'shop_bench':(-86,9,(.02,0,1.58),1.54,45,1680,1150)}[k]
                w.render(obs,file,yaw=ang,pitch=elev,focus=centre,focus_radius=radius,
                         res=(W,H),samples=3 if draft else 10,lens=lens)
            else:
                target=V((-2.3,-10,6.55))
                eye,aim,lens,W,H={
                    'deck':((-12.6,-26.5,5.85),(-2.25,-9.4,8.46),26,2120,1100),
                    'far':(target+V((.24,-1,.34)).normalized()*80,(0,-5,7.5),43,2100,1150)}[k]
                cam=sc.camera
                cam.location=eye
                cam.data.lens=lens
                cam.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler()
                sc.render.resolution_x=W
                sc.render.resolution_y=H
                sc.cycles.samples=3 if draft else 8
                sc.render.filepath=str(Path(w.RENDERS)/file)
                bpy.ops.render.render(write_still=True)
if __name__=='__main__':render()
