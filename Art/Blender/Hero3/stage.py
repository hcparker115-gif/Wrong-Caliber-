def portrait():
 import inspect
 f=inspect.getsource(motion.pose).replace('Q(Z,-21)@Q(Y,-12)@Q(X,-13)','Q(Z,-4)@Q(Y,-8)@Q(X,-4)').replace('90+s*3,s*176+56,988+s*14','134+s*10,s*178+57,1042+s*15').replace('-.38,-s*.65,-.88','-.14,-s*.14,-.89').replace('curl=4;pole','curl=19;pole')
 f=f.replace('s*198-32','s*167+8').replace('-.42*s if name','0.14*s if name').replace('8,56,-15','8,29,-11').replace('s*178+57','s*169+40').replace('curl=19;pole','curl=14;pole').replace('-.14,-s*.14,-.89','-.10,-s*.21,-.92')
 # The cover pose is separate from the 19 actions. Leave the chain and sling clear.
 f=f.replace('134+s*10,s*169+40,1042+s*15','(175,-315,1035) if s<0 else (173,232,1046)')
 ns=dict(vars(motion));exec(f,ns);ns['pose'](arm,'Portrait',0)
def floorplane():
 bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-.0015));o=bpy.context.object;o.name='Shadow catcher for proof only'
 m=bpy.data.materials.new('Contact');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links.new
 ao=n.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.29;ao.samples=6;ao.inputs['Color'].default_value=(.285,.233,.211,1)
 e=n.new('ShaderNodeEmission');l(ao.outputs[0],e.inputs[0]);l(e.outputs[0],n.get('Material Output').inputs[0]);o.data.materials.append(m)
