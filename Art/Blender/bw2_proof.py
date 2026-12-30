"""Reopen the saved delivery in background and verify texture links and refit visibility."""
import sys,os,bpy,csv
from pathlib import Path
sys.dont_write_bytecode=True
art=Path(__file__).resolve().parents[1];out=art/'Concepts'/'Breakwater20'
bpy.ops.wm.open_mainfile(filepath=str(out/'hull02-kit.blend'))
sc=bpy.context.scene
linked=0
for im in bpy.data.images:
    if im.source=='FILE' and im.users and im.filepath:
        assert os.path.isfile(bpy.path.abspath(im.filepath)),im.filepath
        linked+=1
names=set()
for f in (0,5,6,7,8,9,10):
    sc.frame_set(f)
    objs=[o for o in sc.objects if o.type=='MESH' and not o.hide_render]
    assert all(not o.hide_viewport for o in objs)
    show=[o.name.split('.')[0] for o in objs];names.update(k for k in show if k.startswith('BW2_'))
    assert show.count('BW_Link')==(0 if f==0 else 112 if f==5 else 168)
    assert show.count('BW2_BigSkiff_Fan')==(4 if f==0 else 0)
    assert show.count('City_Shoe')==(0 if f==0 else 2 if f<7 else 3)
    assert show.count('BW2_BlankingPlate')==(f==6)
    assert show.count('BW2_Edge2_100')==(82 if f>=8 else 0)
    assert show.count('BW2_Silo')==(2 if f>=9 else 0)
    assert show.count('BW2_Crane_Bridge')==(f>=10)
    print('REOPEN',f,len(show),'objects',flush=True)
inventory={row['Mesh'] for row in csv.DictReader((out/'Hull02-kit-inventory.csv').open())}
assert names==inventory,(names-inventory,inventory-names)
print('REOPEN PASS',len(names),'meshes',linked,'file references',flush=True)
# Render targets in memory only. Timeline cameras would override close-ups at frame change.
sc.timeline_markers.clear()
sc.render.use_persistent_data=True
if 'views' in sys.argv:
    sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.cycles.samples=4
    for name in ('crane','hook','stern','walk'):
        sc.camera=bpy.data.objects[name]
        sc.render.filepath=str(art/'Renders'/('BW2_I-'+name+'.jpg'))
        bpy.ops.render.render(write_still=True)
from mathutils import Vector as V
from math import cos,sin
db={o.name.split('.')[0]:o.data for o in sc.objects if o.name.startswith('BW2_')}
def photos():
    for o in list(sc.objects):
        if o.type=='MESH' and o.name!='Sweep':bpy.data.objects.remove(o,do_unlink=True)
        elif o.type=='LIGHT' and o.data.type!='SUN':o.hide_render=True
    ground=bpy.data.objects['Sweep']
    camera=sc.camera;cam=camera.data;cam.type='ORTHO';cam.clip_start=.001;cam.clip_end=300
    sc.render.resolution_x=640;sc.render.resolution_y=480;sc.render.resolution_percentage=100
    sc.cycles.samples=2
    prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.get_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    sc.cycles.device='GPU';sc.render.use_persistent_data=True;sc.cycles.texture_limit_render='1024'
    sel=[a for a in sys.argv if a.startswith('BW2_')]
    for name,me in sorted(db.items()):
        if sel and name not in sel:continue
        obj=bpy.data.objects.new(name,me);sc.collection.objects.link(obj);bpy.context.view_layer.update()
        pts=[v.co.copy() for v in me.vertices]
        ground.location.z=min(p.z for p in pts)-.053
        for close in (False,True):
            yaw=-.98 if not close else -.58
            if 'Plough' in name or 'Stair_' in name or 'Ramp' in name or 'PadArm' in name:yaw=-2.25 if not close else -2.74
            pitch=.51 if not close else .78
            if 'Surface' in name or 'Pad' in name or 'Fill' in name:pitch=1.13
            u=V((cos(yaw)*cos(pitch),sin(yaw)*cos(pitch),sin(pitch)))
            r=(-u).to_track_quat('-Z','Y');inv=r.inverted()
            local=[inv@v for v in pts]
            corners=[V([fn(q[i] for q in local) for i in range(3)]) for fn in (min,max)]
            c=(corners[0]+corners[1])/2;size=corners[1]-corners[0]
            cam.ortho_scale=max(size.x,size.y*4/3)*1.12
            if close:
                cam.ortho_scale*=.57
                target=min(local,key=lambda v:abs(v.x-c.x-size.x*.12)+abs(v.y-c.y-size.y*.13)-.16*(v.z-c.z))
                c=c.lerp(target,.75)
            camera.location=r@c+u*51;camera.rotation_euler=r.to_euler()
            sc.render.filepath=str(art/'Renders'/(name+('_close' if close else '')+'.jpg'))
            bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(obj,do_unlink=True)
if 'photos' in sys.argv:photos()
