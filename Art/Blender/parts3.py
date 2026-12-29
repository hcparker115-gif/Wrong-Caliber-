"""Render the finished workers in matched framing. Append -- draft for material previews."""
import sys, os
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import zombie as z
from zombie import kit

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='draft' in args
for code in [a for a in args if a in list('ABCD')] or 'DABC':
    kit.reset()
    scene=bpy.context.scene
    i='ABCD'.index(code)
    if draft:
        body=z.build_body(i);arm=z.rig(body);meshes=[body]
    else:
        name='Zombie_'+code
        with bpy.data.libraries.load(os.path.join(z.OUT,name+'.blend')) as (_,dst):
            dst.objects=['Armature',name+'_LOD0',name+'_LOD1']
        arm,*meshes=dst.objects
        for o in dst.objects:
            bpy.context.collection.objects.link(o);o.hide_set(False)
        z.rest(arm)
        # Measure BC at interior fabric samples, excluding tiny UV triangles
        # whose centroids can hit padding or an unrelated island.
        import numpy as np
        with bpy.data.libraries.load(os.path.join(z.OUT,name+'_Source.blend')) as (_,src):
            src.objects=[name+'_LOD0']
        me=src.objects[0].data
        raw=np.empty(len(me.loops)*2,np.float32)
        me.uv_layers[0].uv.foreach_get('vector',raw)
        tri=raw.reshape(-1,3,2)*2048
        fabric=np.array([me.materials[f.material_index].name.split('.')[0] in
                         ('Drill','Canvas','Glass bead tape') for f in me.polygons])
        sides=np.roll(tri,1,axis=1)-tri
        h=abs(sides[:,0,0]*sides[:,1,1]-sides[:,0,1]*sides[:,1,0])/np.maximum(np.linalg.norm(sides,axis=2).max(axis=1),1e-7)
        x,y=tri[fabric & (h>6)].mean(axis=1).astype(int).T
        bc=bpy.data.images.load(os.path.join(z.OUT,name+'_LOD0','T_'+name+'_LOD0_BaseColor.png'))
        pix=np.empty(len(bc.pixels),np.float32);bc.pixels.foreach_get(pix)
        maximum=pix.reshape(2048,2048,4)[y,x,:3].max()
        # Blender 5.3 exposes byte images in their stored colour space.
        assert bc.colorspace_settings.name=='sRGB' and not bc.is_float
        linear=((maximum+.055)/1.055)**2.4
        print('FABRIC',code,len(x),maximum,linear,flush=True)
        assert len(x)>100 and linear<.46
    if not draft:z.setpose(arm,'Shamble',[.25,.22,.26,.24][i])
    # An unlit sweep hides the floor horizon behind the jaw.
    bg=bpy.data.meshes.new('Backdrop')
    bg.from_pydata([(-1.8,-5,-1),(-1.8,5,-1),(-1.8,5,5),(-1.8,-5,5)],[],[(0,1,2,3)])
    wall=bpy.data.objects.new('Backdrop',bg);scene.collection.objects.link(wall)
    wall.visible_shadow=False;wall.visible_diffuse=False;wall.visible_glossy=False
    ink=bpy.data.materials.new('Slate');ink.use_nodes=True
    em=ink.node_tree.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.06,.078,.09,1)
    ink.node_tree.links.new(em.outputs[0],ink.node_tree.nodes['Material Output'].inputs[0])
    bg.materials.append(ink)
    h=arm.pose.bones['head']
    center=h.matrix@h.bone.matrix_local.inverted()@Vector((.080,0,1.630))
    for lod,ob in enumerate(meshes):
        for other in meshes:other.hide_render=other!=ob
        suffix='draft' if draft else 'LOD'+str(lod)
        # Crowd normals come from the VAT, without the tangent detail sampler.
        if lod==1:
            nt=ob.data.materials[0].node_tree
            p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
            for link in list(p.inputs['Normal'].links):nt.links.remove(link)
        size=660 if draft else 1000
        scene.render.image_settings.quality=96
        kit.render(ob,'parts3_'+code+'_'+suffix+'.jpg',[-77,-107,-100,-74][i],3,
                   res=(size,size),samples=6 if draft else 20,lens=85,
                   focus=center,focus_radius=.206 if i==0 else .195)

if not args:
    kit.reset()
    group=[]
    for i,code in enumerate('ABCD'):
        name='Zombie_'+code
        with bpy.data.libraries.load(os.path.join(z.OUT,name+'.blend')) as (_,dst):
            dst.objects=['Armature',name+'_LOD0']
        arm,ob=dst.objects
        for o in dst.objects:bpy.context.collection.objects.link(o)
        z.rest(arm);z.setpose(arm,'Shamble',[.23,.66,.85,.18][i])
        arm.location=(0,.84*(i-1.5),0)
        arm.location.z=-min(p.z for p in z.posed(ob))
        group.append(ob)
    kit.render(group,'parts3_workwear.jpg',-90,3,res=(2200,1300),samples=16,lens=80,
               focus=(.08,0,.89),focus_radius=1.07)

