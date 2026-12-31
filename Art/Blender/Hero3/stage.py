def portrait(point=(75.657,-202.806,973.608),direction=(.017,1.054,-.79),twist=41.282,pole=1.262):
 import inspect
 f=inspect.getsource(motion.pose).replace('Q(Z,-21)@Q(Y,-12)@Q(X,-13)','Q(Z,-4)@Q(Y,-8)@Q(X,-4)').replace('90+s*3,s*176+56,988+s*14','134+s*10,s*178+57,1042+s*15').replace('-.38,-s*.65,-.88','-.14,-s*.14,-.89').replace('curl=4;pole','curl=19;pole')
 f=f.replace('s*198-32','s*167+8').replace('-.42*s if name','0.14*s if name').replace('8,56,-15','8,29,-11').replace('s*178+57','s*169+40').replace('curl=19;pole','curl=14;pole').replace('-.14,-s*.14,-.89','-.10,-s*.21,-.92')
 # The cover pose is separate from the 19 actions. Leave the chain and sling clear.
 f=f.replace('134+s*10,s*169+40,1042+s*15','(45,-185,1002) if s<0 else (222,167,1074)')
 f=f.replace('-.10,-s*.21,-.92','(.24 if s<0 else -.15),(.88 if s<0 else -.34),(-.79 if s<0 else -.92)').replace('curl=14;pole','curl=3 if s<0 else 14;pole').replace('-.82,s*.68,-.15','-1,s*(.56 if s>0 else .51),-.32')
 f=f.replace("rot['hand'+a]=hand","hand=hand@Q(Z,-94 if s>0 and name=='Portrait' else 0);rot['hand'+a]=hand")
 f=f.replace("(45,-185,1002)",str(point)).replace("(.24 if s<0 else -.15),(.88 if s<0 else -.34),(-.79 if s<0 else -.92)","("+str(direction[0])+" if s<0 else -.15),("+str(direction[1])+" if s<0 else -.34),("+str(direction[2])+" if s<0 else -.92)").replace("else 0);rot['hand'","else "+str(twist)+");rot['hand'").replace("else .51)","else "+str(pole)+")")
 ns=dict(vars(motion));exec(f,ns);ns['pose'](arm,'Portrait',0)
def floorplane():
 bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-.0015));o=bpy.context.object;o.name='Shadow catcher for proof only'
 m=bpy.data.materials.new('Contact');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links.new
 ao=n.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.29;ao.samples=6;ao.inputs['Color'].default_value=(.285,.233,.211,1)
 e=n.new('ShaderNodeEmission');l(ao.outputs[0],e.inputs[0]);l(e.outputs[0],n.get('Material Output').inputs[0]);o.data.materials.append(m)
