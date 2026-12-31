"""Pattern pieces in millimetres. All hard fittings and panel backs are closed."""
P='pelvis';B='head';S='spine_03';Z2=V((0,0,0));lin=lambda *a:np.linspace(*a).tolist()
def material(group,tone):
 m=bpy.data.materials.new('EX_'+group+('_'+tone if tone!='BaseColor' else ''));m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links.new;bs=n.get('Principled BSDF')
 bs.inputs['Specular IOR Level'].default_value=.25
 for i,tag in enumerate([tone,'Normal','Roughness','Metallic']):
  nd=n.new('ShaderNodeTexImage');nd.location=(-660,400-260*i)
  nd.image=bpy.data.images.load(str(out/'Maps'/group/('T_'+group+'_'+('Foil_' if tone=='Foil' and i else '')+tag+'.png')),check_existing=True)
  if i:nd.image.colorspace_settings.name='Non-Color'
  if i==1:
   nn=n.new('ShaderNodeNormalMap');nn.location=(-260,-158);nn.inputs[0].default_value=.82;l(nd.outputs[0],nn.inputs['Color']);l(nn.outputs[0],bs.inputs['Normal'])
  else:l(nd.outputs[0],bs.inputs[('Base Color','','Roughness','Metallic')[i]])
 return m
dye=dict(A='BaseColor',C='Ink',B='BaseColor',D='Peat',E='BaseColor',F='BaseColor',G='BaseColor',H='Peat')[code]
cloth=material('Overalls',dye);trim=material('Foundry','Sacking' if code=='D' else 'Foil' if code=='H' else 'Salvage' if code=='G' else 'BaseColor')
pieces=[];tags={}
def mark(obj,group):
 attr=obj.data.attributes.new('construction','INT','POINT')
 attr.data.foreach_set('value',np.full(len(obj.data.vertices),group,'i'))
 obj.hide_viewport=False;obj.hide_set(False);obj.hide_render=False;pieces.append(obj);return obj
def project(obj,tile=None):
 me=obj.data;data=me.uv_layers[0].data
 for f in me.polygons:
  a,b=data[f.loop_start].uv;k=tile if tile!=None else int(4*a)+4*(3-int(4*b))
  if k in (7,12) and tile==None:continue
  axes=sorted(range(3),key=lambda i:abs(f.normal[i]))[:2];axes.sort()
  span=.208 if k in (0,1,2,4,8,9,14,15) else .114
  if k in (5,6,13):span=.066
  pts=[me.vertices[me.loops[j].vertex_index].co for j in f.loop_indices]
  def chart(i):
   lo=min(p[i] for p in pts);hi=max(p[i] for p in pts);scale=min(.91/span,.93/max(hi-lo,1.e-6))
   center=(lo+hi)*.5;delta=.5+.72*((center/span+.133)%1-.5)-center*scale
   d=max(.03-lo*scale,min(.97-hi*scale,delta))
   return [p[i]*scale+d for p in pts]
  for j,u,v in zip(f.loop_indices,chart(axes[0]),chart(axes[1])):data[j].uv=uv(k,u,v)
def borrowpart(key,group=1,tile=None,scene=None):
 ob=bpy.data.objects.get(key) if not scene else None
 if not ob:
  with bpy.data.libraries.load(str(scenes/((scene or 'Hero3')+'.blend'))) as (lib,d):d.objects=[key]
  ob=d.objects[0];sc.collection.objects.link(ob)
 ob.parent=arm
 for md in ob.modifiers:
  if md.type=='ARMATURE':md.object=arm
 if ob.data.shape_keys:ob.shape_key_clear()
 me=ob.data
 if tile==None:
  mat=me.materials[0].name.split('_')[0]
  g=['Drill','Leather','Head','Yard'].index(mat)
  u=me.uv_layers[0].data;data=np.empty(len(u)*2,'f');u.foreach_get('uv',data);data=data.reshape(-1,2)
  data[:]=data*.5+np.array([.5*(g%2),.5*(1-g//2)]);u.foreach_set('uv',data.ravel())
 else:project(ob,tile)
 while len(me.uv_layers)>1:me.uv_layers.remove(me.uv_layers[-1])
 me.materials.clear();me.materials.append(cloth if tile==None else trim)
 for f in me.polygons:f.material_index=0
 return mark(ob,group)
def end(label,group=5,auto=True):
 ob=mesh.finish(label,arm);ob.data.materials.append(trim)
 if auto:project(ob)
 bm=bmesh.new();bm.from_mesh(ob.data);signed(bm,True);bm.to_mesh(ob.data);bm.free();ob.data.update()
 print(label,tris(ob),flush=True);return mark(ob,group)
def radial(a):return V((cos(a),sin(a),0))
def ring(c,n,r,w,t,b,N=24,k=6):
 n=V(n).normalized();u=n.orthogonal().normalized();v=n.cross(u)
 wire([V(c)+r*(u*cos(a)+v*sin(a)) for a in sampleloop(N)],w,t,b,k)
def scalevec(p):return V(p)*.001
def tree(ob):return BVHTree.FromPolygons([v.co*1000 for v in ob.data.vertices],[p.vertices[:] for p in ob.data.polygons])
def front(y,z,h=0):
 q=chest.ray_cast(V((430,y,z)),-X,720)[0]
 return (q if q else V((82,y,z)))+h*X
def panel(grid,t,b=trunk,depth=6,edge=2.1,thread=None):
 rim=sheet(grid,-X*depth,t,b)
 if edge:wire(rim,edge,11 if t==2 else t,b,5)
 if thread!=None:sewing([v+X for v in rim+[rim[0]]],.81,thread,b,12)
 return rim
def button(q,r=6.2,b=trunk,t=6):
 studset(q,X,r,b,t,12);lathe(q,X,[(2,r*.69),(3.6,r*.62)],t,b,10)
def band(path,width,axis,b=trunk,t=3,thread=9):
 stripe(path,width,t,b,axis,5)
 for s in signs:
  edge=[V(q)+s*axis*(width*.48) for q in path]
  tube(edge,1.64,11,b,5)
  if thread is not None:sewing([p+X*2.6 for p in edge],.72,thread,b,11)
def collar(tag=1,height=1518,r=113,piping=3,drop=41,flare=6):
 rings=[]
 for u in (0,.08,.22,.52,.83,.956,1):
  row=[]
  for a in sampleloop(46):
   f=gauss(a,.47);z=1406+u*(height-1406-drop*f+4*sin(2*a+.31))
   row.append(V(((r+flare*u+7*sin(u*pi))*cos(a)+f*8,(r+flare*u)*sin(a),z)))
  rings.append(row)
 skin(rings,tag,trunk);wire(rings[-1],2.36,piping,trunk,6)
 sewing(rings[-2]+[rings[-2][0]],.79,9,trunk,13)
def cuff(s,tag=3,long=146,width=1.,buttoned=True):
 b=mesh.arm(s);d=V((-.236,-s*.21,1)).normalized();c=V((70,350*s,891))
 rr=weltband(c,d,[0,5,13,long*.4,long*.71,long-11,long-4,long],[40,46,45,47*width,50*width,53*width,53*width,50*width],b,tag,24)
 sewing(rr[2]+rr[2][:1],.81,9,b,13)
 if buttoned:
  q=c+d*47+X*44*width+Z*9
  stripe([q-Z*36-X*3,q,q+Z*38-X*6],21,tag,b,Y,4);button(q,5.4,b)
def plume(s,tag):
 b='upperarm'+side(s);c=V((0,s*231,1439))
 rows=[]
 for j in range(6):
  rows.append([c+V((86*cos(a),s*68*sin(a),j*4-21*sin(a)-8*cos(a)**2)) for a in sampleloop(32)])
 skin(rows,tag,b);wire(rows[-1],4,6,b,6)
 for i,q in enumerate(rows[0]):
  a=sampleloop(32)[i];d=V((cos(a),s*sin(a),0))
  tube([q+Z*6,q+d*8-Z*15,q+d*12-Z*(43+5*sin(i*5)),q+d*10-Z*(66+9*sin(i*4))],[4.6,5.4,4.3,2],6 if i%3 else 9,b,5)
 for x in (-45,0,45):stud(c+X*x+Z*19,6,6,b,Z)
def fringe(path,t,b,length=15):
 for i,q in enumerate(path):
  f=sin(i*15.3);tube([q+Z*4,q,q+V((2*f,f*5,-length*(1.1+.63*f)))],[1.95,1.69,.45],t,b,4)
def base(torso=None,sleeve=None,patch=True,boots=True,belt=True,scale=1.):
 global chest,jacket,legs,arms,hood,gloves
 jacket=borrowpart('03_Undercoat',1,torso);arms=borrowpart('03_Sleeves',1,sleeve)
 if scale!=1.:
  for ob in [jacket,arms]:
   for v in ob.data.vertices:
    p=v.co;w=sat((p.z-1.025)/.12)*sat((1.51-p.z)/.12)
    if ob==arms:w*=sat((abs(p.y)-.22)/.046)
    else:w*=sat((.2-abs(p.y))/.06)
    p.x*=1+w*(scale-1);p.y+=copysign(w*(scale-1)*.065,p.y)
   ob.data.update()
 chest=tree(jacket);legs=borrowpart('03_Drill',2);hood=borrowpart('Hood',6)
 if patch:borrowpart('03_Offcuts',2)
 if belt:borrowpart('Belt',7)
 gloves=[]
 for s in signs:
  if boots:borrowpart('Boot'+side(s),3)
  gloves.append(borrowpart('03_Glove'+side(s),4))
def pocket(s,y,z,w,l,t,flap=True):
 grid=[[front(s*(y+u*w*.5),z+v*l*.5+2*u*s,5+5*(1-u*u)*(1-v*v)) for u in lin(-1,1,9)] for v in lin(-1,1,9)]
 panel(grid,t,thread=9)
 if flap:
  lid=[[front(s*(y+u*w*.5),z+l*.5-26*v+6*abs(u),12) for u in lin(-1,1,9)] for v in lin(0,1,4)]
  panel(lid,t,depth=11);button(lid[2][4],5.4)
def placket(tag=3,offset=0):
 grid=[[front(y+offset,z,5.6) for y in (-15,0,15)] for z in lin(1031,1418,24)]
 panel(grid,tag,depth=9)
 for i in range(2,len(grid),4):button(grid[i][1],8.5)
def lens(c,n,r,b=B,tag=6,N=32):
 n=V(n).normalized();c=V(c)
 lathe(c,n,[(-13,r*.97),(-6,r+2),(-2,r+1),(1,r),(1,r-3),(-6,r-4)],tag,b,N,True)
 lathe(c,n,[(-6,r-1),(0,r-2.2),(2,r*.69),(3,r*.27)],7,b,N)
 ring(c,n,r-2.3,1.23,5,b,N,5)
def glasses(r=31,z=1652):
 for s in signs:
  c=V((109,44*s,z));n=V((.93,.36*s,.02)).normalized()
  lens(c,n,r);tube([c+Y*s*r-X*12,(65,s*88,z+2),(16,94*s,z+1),(-62,74*s,z-9)],3.1,6,B,7)
  bolt((92,s*(44+r),z),Y*s,4.3)
 tube([(109,-45+r,z),(116,-9,z+5),(117,0,z+6),(116,9,z+5),(109,45-r,z)],3,6,B,7)
def toe(t):
 for s in signs:captoe(s,t)
def smallbook(c,rot,b,w=160,l=209):
 def q(x,y,z):return V(c)+rot@V((x,y,z))
 for x in (-26,26):box(q(x,0,0),(8,w,l),3,b,4,rot)
 box(c,(46,w-12,l-10),9,b,4,rot)
 for j in range(4):box(q(-14+j*9,-w/2+2,0),(4,9,l-1),2,b,2,rot)
 for j in range(5):box(q(-18+9*j,-38+18*j,l*.49+(j%3)*8),(2,42,42),4 if j%2 else 9,b,.9,rot)
 for i in signs:
  for j in signs:box(q(30,(w/2-14)*i,(l/2-14)*j),(5,26,24),6,b,3,rot);stud(q(33,(w/2-12)*i,(l/2-12)*j),4,6,b,rot@X)
 for z in (9,16):wire([q(x,y,z+.038*y) for x,y in ((32,-w/2),(32,w/2),(-32,w/2),(-32,-w/2))],3,9,b,5)
 for s in signs:
  wire([q(36,18*s*(1+cos(a)),13+11*sin(a)+5*cos(a)) for a in sampleloop(15)],2.1,9,b,5)
  tube([q(37,0,13),q(37,12*s,-12),q(36,33*s,-54)],2.3,9,b,6)

def visor(z=1645,w=1,h=38,t=6):
 def q(a,u,r):return V(((123+r)*cos(a*w),(99+r)*sin(a*w),z+u*(h-9*abs(a)**4)-.072*(a*10)**2))
 for off,tag,scale in ((0,3,1.18),(5,7,1)):
  grid=[[q(a,v*scale,off+4*(1-v*v)) for a in lin(-1.14,1.14,31)] for v in lin(-1,1,8)]
  rim=sheet(grid,lambda p:V((-p.x,-p.y,0)).normalized()*10,tag,B);wire(rim,3.48,t if tag==7 else 11,B,6)
 for a in (-1.1,-.78,.78,1.1):
  for v in (-1,1):bolt(q(a,v,6),radial(a*w),3.8,B)
def mug(c,t,b=P):
 c=V(c)
 lathe(c,Z,[(-61,42),(-58,48),(-53,51),(36,51),(40,55),(46,54),(46,43),(52,41),(54,35),(56,12)],t,b,32)
 for z in (-55,19,42):ring(c+Z*z,Z,52,3,5,b,24)
 for s in signs:
  box(c+s*Y*49+Z*28,(19,12,32),3,b,4)
  bolt(c+Y*56*s+Z*31,Y*s,6,b)
 tube([c+V((0,54*cos(a),26+72*sin(a))) for a in lin(0,pi,19)],3,13,b,6)
def stitchmask(tag=9,k=1):
 def pad(u,v):
  a=u*1.16
  return V(((120+12*(1-v*v))*cos(a)+2,96*sin(a),1576+v*(55-18*u*u)+5*u*u))
 grid=[[pad(u,v) for u in lin(-1,1,25)] for v in lin(-1,1,13)]
 rim=sheet(grid,lambda p:V((-.17*p.x,-.15*p.y,0)),tag,B)
 wire(rim,2.6,3,B);sewing(rim+rim[:1],1.35,4,B,12)
 if k:
  for f in (-1,1):
   for i in range(-4,5):
    pts=[pad(u,1.95*f*u+i*.54)+X*1.5 for u in lin(-.91,.91,41) if abs(1.95*f*u+i*.54)<.965]
    if len(pts)>1:tube(pts,1.09,3,B,4)
  tube([pad(0,u)+X*2 for u in lin(-1,1,11)],3.7,3,B,6)
  for i in range(5):
   a=pad(.126,-.75+i*.37)+X*4;b=pad(-.126,-.75+i*.37)+X*4
   for p in (a,b):ring(p,X,5.2,1.76,6,B,12,5)
   tube([a-X*5,a,a.lerp(b,.5)+X*8+Z*5,b,b-X*5],2.55,9,B,6)
def handpatch(s,t=3):
 b='hand'+side(s);c=V((68,376*s,849))
 grid=[[c+V((32*u,s*(3-7*u*u),v*19)) for u in lin(-1,1,8)] for v in lin(-1,1,5)]
 edge=sheet(grid,-Y*s*7,t,b);wire(edge,1.15,11,b,5)
 for i in range(-3,4):
  a=c+V((i*8,s*(3-.4*i*i),0))
  tube([a-X*5-Z*18-Y*s*4,a-X*3-Z*12,a+X*4+Z*13,a+X*6+Z*18-Y*s*4],1.02,9,b,4)
def headstrap(z=1650,t=3):
 rr=loft([(z+j,0,0,105+r,91+r) for j,r in ((-15,0),(-11,3),(11,3),(15,0))],t,B,36)
 for r in (rr[1],rr[-2]):wire(r,1.6,11,B,5)
 for s in signs:buckle((19,s*95,z),X,Z,B,36,29,2)
def ribbed(c,normal,axis,r,t,b,N=22):
 for u in range(N):
  n=normal.cross(axis).normalized();q=V(c)+u*axis
  ring(q,axis,r,1.8,t,b,16,4)
