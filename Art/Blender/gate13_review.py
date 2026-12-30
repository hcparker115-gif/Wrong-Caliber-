"""Review the exported gate against the assembled BW3 and BT tower. Camera units in metres."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bt13_review import *
from gate13 import PIERS,LEAVES,PIVOT,ZPIN

def stage():
    init();bridge();yard();environment()
    sc=bpy.context.scene
    sc.cycles.max_bounces=2
    sc.cycles.samples=3 if '--draft' in args else 8
    sc.render.resolution_percentage=48 if '--draft' in args else 100
    sc.render.image_settings.quality=96
    # Distant skyline stays behind the subject from the gallery and from the road.
    for o in bpy.context.scene.objects:
        if o.type=='MESH' and o.location.x>60:o.location.x+=57
    for n,p,a in [('Ruin_B',(-7900,-2200,0),.6),('Ruin_A',(-11900,5200,0),-.4),
                  ('Ruin_C',(-10800,1700,0),.1),('Water_Tower',(-8600,7200,0),-.7),
                  ('Ruin_A',(-9200,11600,0),2.1),('Ruin_B',(-11500,10300,0),1.25)]:
        put(n,p,a)
    # Worn edge lines locate the old checkpoint on the boulevard.
    for y in (-26.5,26.5):
        for i in range(-17,24):
            obj=w.box((4.6,.21,.008),(i*7,y,-.032),None,0)
            obj.data.materials.append(w.mat('road paint','#c4ad73',.84,wear='#5b5349',wear_amt=.48,scale=.018))
    pier=put(PIERS)
    leaves={s:put(n) for s,n in LEAVES.items()}
    cam=sc.camera
    shots={
        'closed':(39,0,(103,-42,16),(34,-3.7,9),37,1940,920),
        'half':(27,39,(94,-37,19),(22,-2.5,15.9),35,1860,1080),
        'open':(17.56,78,(94,-25,15),(16,-2.5,19.8),34,1860,1190),
        'deck':(61,0,(18.47,-2.08,9.05),(60,-1.65,7.35),18.5,1880,1060),
        'plate':(27,39,(28,-1,32.3),(26.45,8.24,31.34),67,1110,820),
        'bearing':(27,39,(36,-24,13),(26.4,-29.8,11.35),47,1170,800)}
    for k in args:
        if k not in shots:continue
        x,angle,eye,focus,lens,W,H=shots[k]
        pier.location.x=x
        for s,o in leaves.items():
            o.location=(x,s*PIVOT*.01,ZPIN*.01)
            o.rotation_euler.x=-s*rd(angle)
        cam.location=eye;cam.data.lens=lens
        cam.rotation_euler=(V(focus)-V(eye)).to_track_quat('-Z','Y').to_euler()
        sc.render.resolution_x=W;sc.render.resolution_y=H
        name='GATE_'+k+('_proof' if '--draft' in args else '')+'.jpg'
        sc.render.filepath=str(Path(w.RENDERS)/name)
        print('CAMERA',name,flush=True)
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':stage()

