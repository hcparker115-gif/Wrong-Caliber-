"""Lineup from reimported FBXs. Existing FK_sheet.jpg belongs to the first set."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from r2_kit import *
fk.init()
objects=[]
for k,y in [('Chemist',-4.24),('Welder',0),('Pawn',4.24)]:
    for suffix in ('','_Lens'):
        name='FK_'+k+suffix
        bpy.ops.import_scene.fbx(filepath=str(Path(w.EXPORT)/name/('SM_'+name+'.fbx')),use_image_search=False)
        o,=bpy.context.selected_objects
        io.apply_maps(o,name)
        if suffix:
            nt=o.data.materials[0].node_tree
            bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
            nt.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])
            bs.inputs['Emission Strength'].default_value=1.4
        o.location=(0,y,0)
        objects.append(o)
w.render(objects,'FK_R2_sheet.jpg',yaw=-78,pitch=19,res=(2160,900),samples=8,fill=1.035,lens=79)

