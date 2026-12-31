# Measure areas on the triangulated shell using deterministic barycentric quadrature.
im=bpy.data.images['T_Head_Metallic.png'];width=im.size[0];pixels=np.empty(width*width*4,dtype='f');im.pixels.foreach_get(pixels)
image=pixels.reshape(width,width,4)[:,:,0];stats={}
for kind in ('HardHat','Filter_r','Filter_l'):
 me=parts[kind].data;uvdata=me.uv_layers['UVMap'].data
 area=exposed=0;coords=[];weights=[]
 for f in me.polygons:
  uv0=np.array([uvdata[i].uv[:] for i in f.loop_indices])
  u,v=uv0[0];tile=int(u*4)+4*(3-int(v*4))
  if tile not in (1,8,15):continue
  coords.append(uv0);weights.append(f.area)
 rng=np.random.default_rng(1912);ix=rng.choice(len(coords),size=180000,p=np.array(weights)/sum(weights));uvs=np.array(coords)[ix]
 w=rng.dirichlet([1,1,1],len(ix));xy=(np.sum(w[:,:,None]*uvs,axis=1)*width).astype('i')
 val=image[xy[:,1],xy[:,0]]
 stats[kind]={'samples':len(ix),'exposed_steel_percent':round(float((val>.41).mean())*100,2)}
print('enamel coverage',stats,flush=True)
(out/'Enamel.json').write_text(json.dumps(stats,indent=1))