# Four leg meshes with fitted cuffs. The armature, maps and material stay unchanged.
dock.cleanpose(arm)
report={}
for name,ref in fitted.items():
 ob=parts[name];report[name]=[];folder=modules/name[:2]
 for j,factor in enumerate([1,.50,.20,.07]):
  clone=simplify(ob,factor) if j else ob
  row=audit(clone,j>0);report[name].append(row)
  send(clone,folder/('SK_'+name+('_LOD'+str(j) if j else '')+'.fbx'))
  if j:bpy.data.objects.remove(clone,do_unlink=True)
 p=folder/'Geometry.json';g=json.loads(p.read_text());g[name]=report[name];p.write_text(json.dumps(g,indent=1))
 p=folder/'Kit.json';kit=json.loads(p.read_text());kit['boot04']={ref:name}
 kit.setdefault('sockets',{})[name]=anchors[name];kit['files'][name]='Modules/'+name[:2]+'/SK_'+name+'.fbx'
 p.write_text(json.dumps(kit,indent=1));print('TUCK',name,[r['tris'] for r in report[name]],flush=True)
