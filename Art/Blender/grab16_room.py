"""Pack an articulated, centimetre-accurate inspection layout using the FBXs and smaller map copies."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sv16_kit import *
init16()
sc=bpy.context.scene
sc.unit_settings.length_unit='CENTIMETERS'
sc.world=bpy.data.worlds.new('Inspection')
sc.world.color=(.45,.52,.6)
assets={}
def inst(name,p,parent=None):
    if name not in assets:
        obj=h.load(name)
        assets[name]=obj.data
        for node in obj.data.materials[0].node_tree.nodes:
            if node.type=='TEX_IMAGE':
                im=node.image
                im.scale(768,768)
                im.pack()
    else:
        obj=bpy.data.objects.new(name,assets[name])
        sc.collection.objects.link(obj)
    obj.parent=parent
    obj.location=V((p[0],-p[1],p[2]))*.01
    obj['FBX']=name
    return obj

def pair(x,z,k,angle):
    head=inst('SV_Grab_Head',(x,0,z))
    head.name='16 L | parked' if k.endswith('L') else '16 | over throat'
    head['Opening']=float(angle)
    head.id_properties_ui('Opening').update(min=0.,max=46.,description='Degrees about each local hinge. Lift before opening on the stand.')
    for s in S:
        o=inst('SV_Grab_'+k,(0,16*s,-112),head)
        o.rotation_euler.z=pi if s<0 else 0
        dr=o.driver_add('rotation_euler',0).driver
        var=dr.variables.new()
        var.name='angle'
        var.targets[0].id=head
        var.targets[0].data_path='["Opening"]'
        dr.expression='-angle * 0.017453292519943295'
    return head

inst('SV_Grab_Hopper',(-280,0,0))
main=pair(-280,402,'Jaw',46)
for x in (40,300):inst('SV_Grab_Rest',(x,0,0))
pair(40,321,'JawL',0)
inst('BW2_Crane_Hook',(300,0,263.9))
inst('Fuel_Drum',(180,80,0))
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=main
main.select_set(True)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.region_3d.view_distance=10.7
        space.region_3d.view_location=(-.32,0,1.75)
        space.region_3d.view_rotation=V((-.35,1,-.39)).to_track_quat('-Z','Y')
        space.region_3d.view_perspective='ORTHO'
        space.shading.color_type='TEXTURE'
        space.shading.show_cavity=True
bpy.context.preferences.filepaths.save_version=0
file=str(out/'SV_Grab.blend')
bpy.ops.wm.save_as_mainfile(filepath=file,compress=True)
bpy.ops.wm.open_mainfile(filepath=file,load_ui=False)
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.filepath)
for root in [o for o in bpy.context.scene.objects if 'Opening' in o]:
    assert len(root.children)==2
    for a in (0,23,46):
        root['Opening']=float(a)
        root.update_tag()
        bpy.context.view_layer.update()
        for child in root.children:
            assert abs(child.rotation_euler.x+rd(a))<.00001
            print('Verified',child.name,a,'degrees')
print('PASS packed grab inspection room')
