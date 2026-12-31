# Geometric mean linear density from accumulated actual surface and UV triangle areas.
stats={}
for key,tagset in [('Boiler',{0,9,10}),('Drill',{12,13}),('Belt',{1,2,3}),('Sling',{0}),('Pouch',{1,3}),('Hood',{0}),('Glove_r',{8}),('Boot_r',{10}),('Drill:patch',{3})]:
 ob=parts[key.split(':')[0]];data=ob.data
 a=data.uv_layers['UVMap'].data;d=data.uv_layers['Fibre'].data
 resolution=data.materials[0].node_tree.nodes
 width=next(t.image.size[0] for t in resolution if t.label=='BaseColor')
 sums=np.zeros(3)
 for f in data.polygons:
  u,v=a[f.loop_start].uv
  if int(4*u)+4*(3-int(4*v)) not in tagset:continue
  def area(layer):
   p,q,r=[layer[i].uv for i in f.loop_indices]
   return .5*abs((q-p).cross(r-p))
  sums+=[f.area*10000,area(a)*width**2,area(d)*1024**2]
 stats[key]={'cm2':round(sums[0],2),'atlas_px_cm':round(sqrt(sums[1]/sums[0]),2),'detail_px_cm':round(sqrt(sums[2]/sums[0]),2)}
print('density',stats,flush=True)
(out/'TexelDensity.json').write_text(json.dumps(stats,indent=1))
