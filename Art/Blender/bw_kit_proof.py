"""Reopen the deliverable, validate every referenced file and shoot the mounted parts individually.
blender -b --factory-startup -P Art/Blender/bw_kit_proof.py -- [check] [BW_Piece ...]
"""
from pathlib import Path
import sys,os,math
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bw_kit import *
bpy.ops.wm.open_mainfile(filepath=str(out/'breakwater-kit.blend'))
sc=bpy.context.scene
for im in bpy.data.images:
    if im.source=='FILE' and im.users and im.filepath:assert os.path.isfile(bpy.path.abspath(im.filepath)),im.filepath
for f in range(1,6):
    sc.frame_set(f)
    show=[o for o in sc.objects if o.type=='MESH' and not o.hide_render]
    assert all(not o.hide_viewport for o in show)
    assert sum(o.name.startswith('BW_Link') for o in show)==112
    assert sum(o.name.startswith('BW_Tub') for o in show)==(4 if f==5 else 0)
    print('REOPEN',f,len(show),flush=True)
db={}
for o in list(sc.objects):
    if o.name.startswith('BW_'):db[o.name.split('.')[0]]=o.data
assert len(db)==55,len(db)
print('VERIFIED 55 pieces and texture references',flush=True)
def photos():
    for o in list(sc.objects):
        if o.type=='MESH' and o.name!='Sweep':bpy.data.objects.remove(o,do_unlink=True)
        elif o.type=='LIGHT' and o.data.type!='SUN':o.hide_render=True
    ground=bpy.data.objects['Sweep']
    camera=sc.camera;cam=camera.data;cam.type='ORTHO';cam.clip_start=.001;cam.clip_end=300
    sc.render.resolution_x=864;sc.render.resolution_y=648;sc.render.resolution_percentage=100
    sc.cycles.samples=3
    prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.get_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    sc.cycles.device='GPU';sc.render.use_persistent_data=True;sc.cycles.texture_limit_render='1024'
    sel=[a for a in sys.argv if a.startswith('BW_')]
    for name,me in sorted(db.items()):
        if sel and name not in sel:continue
        obj=bpy.data.objects.new(name,me);sc.collection.objects.link(obj);bpy.context.view_layer.update()
        pts=[v.co.copy() for v in me.vertices]
        ground.location.z=min(p.z for p in pts)-.053
        for close in (False,True):
            yaw=-.98 if not close else -.58
            if 'Plough' in name or 'Stair_' in name or 'Ramp' in name or 'PadArm' in name:yaw=-2.25 if not close else -2.74
            pitch=.51 if not close else .78
            if 'Surface' in name:pitch=.94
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
if 'check' not in sys.argv:photos()
