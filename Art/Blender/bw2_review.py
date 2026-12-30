"""Stage the reimported kit. Frame 5 is the old ship. Frame 0 is the yard."""
import os,sys
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bw_kit_review as r
from bw_kit import *
from bw_kit_review import sc,section,get,track,cams,args,proof
batch=args[0];phase=6+ord(batch)-69
sc.frame_start=0;sc.frame_end=phase;sc.cycles.samples=3 if 'draft' in args else 6
sc.cycles.texture_limit_render='1024'
def put(k,p=(0,0,0),a=0,b=0,lo=6,hi=10):
    if not k.startswith(('Auto_','City_','EmpWater_','BW_','Ammo_')):k='BW2_'+k
    o=bpy.data.objects.new(k,get(k));r.coll.objects.link(o);o.location=p;o.rotation_euler=(0,b,a)
    r.inst.append((o,lo,hi))
    for t,v in [(lo-1,True),(lo,False),(hi,False),(hi+1,True)]:
        for prop in ('hide_render','hide_viewport'):
            setattr(o,prop,v);o.keyframe_insert(data_path=prop,frame=t)
    return o
def base():
    section('06   /   Two cuts, three keels')
    put('Hull');put('Rails');put('BlankingPlate',hi=6)
    put('BW_PadArm',(-6,0,0))
    put('City_House',(11.56,0,4.2));put('City_Depot',(4.83,0,4.2));put('City_Pad',(-20.2,0,4.2),pi/2,hi=8)
    put('BW_Stair_4',(-18,-4.46,4.2));put('BW_Stair_Gate',(-18,-3.56,4.2),pi/2)
    put('BW_Ramp_4',(-18,0,.92),0,-asin(.92/5.8))
    for s in S:
        for k in ('','_Surface'):put('BW_Intake_'+('R' if s<0 else 'L')+k,(6,0,0))
        put('City_Shoe',(18,s*4.4,1.6))
        put('BW_Plough_'+('R' if s<0 else 'L'),(-6,0,0))
        for k in ('','_Lens'):put('BW_Reverse_Lamp'+k,(-15.48,s*9.51,4.2))
        put('BW_Station',(0,s*9.35,4.2),s*pi/2)
        for i,k in enumerate(['Base','Yoke','50','Kit2','Kit3']):put('Auto_'+k,(0,s*9.35,5.75+(.3 if i>=2 else 0)),s*pi/2)
        for t in (-1,0,1):
            if t:
                p=V((t*17.59,s*9.59,4.2));a=atan2(s,t)
                put('BW_Tub',p,a)
                for i,k in enumerate(['Mount','Yoke','Gun','Belt','Barrel']):put('EmpWater_'+k,p+Z*(1.16 if i<2 else 2.11),a)
            for k,y,z in [('Base',10,4.2),('Yoke',11.02,3.47),('Gun',11.02,2.95)]:put('BW_Down_'+k,(t*13,s*y,z),s*pi/2)
            p=V((12.35*t,7.75*s,0));put('BW_Bogie',p)
            for u in S:
                put('BW_BigWheel',p+V((1.5*u,0,1.5)));put('BW_SmallWheel',p+V((0,0,1.5+u*.78)))
            for i in range(28):
                q,a=track(i*(6+tau*1.3)/28);put('BW_Link',p+q,0,a)
    section('06–08   /   Ring')
    for x,y,n,a in [(-14,7,28,0),(14.5,6.5,13,-pi/2),(14,-7,28,-pi),(-14.5,-6.5,13,pi/2)]:
        for j in range(n+1):
            t=j+.5 if j<n else n;p=(x+t*cos(a),y+t*sin(a),4.2);kind='100' if j<n else 'Turn'
            for suf in ('','_Surface'):put('BW_Edge'+kind+suf,p,a,hi=7)
            if phase>=8:
                for suf in ('','_Surface_A','_Surface_B'):put('Edge2_'+kind+suf,p,a,lo=8)
    section('06   /   Dockside delivery')
    put('Scaffold',(0,-4.12,0),lo=0,hi=4);put('Scaffold_L',(0,4.12,0),lo=0,hi=4)
    put('Section',lo=0,hi=4)
    p=V((0,0,3.75));put('BigSkiff',p,lo=0,hi=4);put('BigSkiff_Lens',p+V((4.007,0,.938)),lo=0,hi=4)
    for s in S:
        for t in S:put('BigSkiff_Fan',p+V((3.26*s,2.28*t,1.71)),lo=0,hi=4)
    section('Freight   /   Arm and pad')
    p=V((-20.2,-2.475,4.28))
    put('BW_Dock',p);put('BW_Dock_Lever',p+V((0,-.55,.96)),0,.37)
    for i in (-1,0):
        q=p+V((i,0,.08));put('BW_Crate',q);lid=put('BW_Crate_Lid',q+V((0,.43,.7)))
        lid.rotation_euler.x=-1.84 if i!=0 else 0
    put('BW_Board',(-21.79,1.46,4.28),hi=8);put('BW_PartBox',(-19.21,2.197,4.28),hi=8)
    if phase>=9:
        put('BW_Board',(-23.74,2.47,4.28),lo=9);put('BW_PartBox',(-19.34,3.24,4.28),lo=9)
def old():
    section('05   /   Before the splice')
    with bpy.data.libraries.load(str(out/'breakwater-kit.blend')) as (src,dst):
        dst.objects=[k for k in src.objects if k.startswith(('BW_','Auto_','EmpWater_','City_'))]
    # Evaluate inherited visibility before making a local still of phase five.
    for o in dst.objects:r.coll.objects.link(o)
    sc.frame_set(5);bpy.context.view_layer.update()
    for o in dst.objects:
        hidden=o.hide_render;o.animation_data_clear()
        if hidden:r.coll.objects.unlink(o);continue
        for t,v in [(4,True),(5,False),(6,True)]:
            for prop in ('hide_render','hide_viewport'):
                setattr(o,prop,v);o.keyframe_insert(data_path=prop,frame=t)
def studio():
    r.studio()
    for o in sc.objects:
        if o.type=='LIGHT' and o.data.type=='AREA':o.location.x=-15
    views={'bow':((46,-58,32),(-1,0,2.6),49),'stern':((-53,-47,29),(-2,0,2.64),47),
        'walk':((-13.8,-8.15,6.01),(2,-6.83,5.32),24),'splice':((3,-13,16),(-1.5,-3.6,4),39),
        'yard':((14,-19,13),(0,0,2.1),46),'skiff':((8,-10,10),(0,0,4.76),42),
        'garage':((-29,-5,2.9),(-16,0,2.42),34),'mouth':((30,-8,8),(18,0,2.13),24),
        'throat':((6.86,-.1,8.45),(8.57,0,4.72),35),'edge':((15.16,-7.96,5.98),(14.15,-6.73,4.53),44),
        'lift':((-0.94,-7.24,6.68),(-2.5,-9.19,5.21),24),
        'silo':((10.26,-12.88,8.7),(4.48,-5,6.81),29),'pad':((-28,-6,10),(-21.2,0,4.19),35),
        'crane':((-13,-17,15),(-8,0,7.3),34),'hook':((-6,-4,9),(-8,0,7.46),37)}
    for k,(p,q,lens) in views.items():
        if k not in cams:
            cam=bpy.data.cameras.new(k);cam.display_size=.32;cams[k]=bpy.data.objects.new(k,cam);r.coll.objects.link(cams[k])
        o=cams[k];o.location=p;o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler();o.data.lens=lens
def render(view):
    f=0 if view in ('skiff','yard') else 5 if view=='before' else phase
    sc.frame_set(f);sc.camera=cams['bow' if view=='before' else view]
    sc.render.resolution_x,sc.render.resolution_y=(864,486) if 'draft' in args else (1440,810)
    sc.render.filepath=str(proof/('BW2_'+batch+'-'+view+'.jpg'))
    bpy.ops.render.render(write_still=True)

def save():
    sc.frame_set(phase);sc.camera=cams['bow'];sc.render.use_persistent_data=False
    for i,n in enumerate(['Before','The splice','Bigger mouth','Second lane','Savings account','Finders, keepers'],5):
        sc.timeline_markers.new(n,frame=i)
    sc.timeline_markers.new('In the yard',frame=0).camera=cams['yard']
    next(m for m in sc.timeline_markers if m.frame==5).camera=cams['bow']
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.overlay.show_overlays=False;space.region_3d.view_perspective='CAMERA'
            space.shading.color_type='TEXTURE';space.shading.light='STUDIO'
            space.clip_end=1000;space.region_3d.view_distance=42
    bpy.context.preferences.filepaths.save_version=0
    for im in bpy.data.images:
        if im.source=='FILE' and im.filepath and im.users:
            path=bpy.path.abspath(im.filepath,library=im.library)
            assert os.path.isfile(path),path
            im.filepath=bpy.path.relpath(path,start=str(out))
    sc.render.filepath='//../../Renders/BW2_Review_'
    sc.render.resolution_x=1600;sc.render.resolution_y=900
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'hull02-kit.blend'),relative_remap=False,compress=True)
    sc.render.use_persistent_data=True
def main():
    base()
    if 'before' in args or 'save' in args:old()
    if phase>6:
        from bw2_mount import mount
        mount(put,phase)
    studio();sc.frame_set(phase);bpy.context.view_layer.update()
    if 'audit' in args:
        from bw2_audit import audit
        audit(r,phase)
    if 'save' in args:
        save()
        sc.timeline_markers.clear()
    for v in args[1:]:
        if v in cams or v=='before':render(v)
if __name__=='__main__':main()
