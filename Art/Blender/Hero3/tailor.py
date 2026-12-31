"""Pattern pieces fitted on collision forms and pressed in the bind pose."""
from fabricate import *
from seams import smooth,dense,sew_yoke
def fold(x,w):
 return gauss(x,w)-.76*gauss(x+w*1.49,w*1.22)
def grid(spec,n,form):
 rows=[]
 for j,(z,x,y,w,r) in enumerate(spec):
  row=[]
  for a in sampleloop(n):
   p=V((x+w*sp(cos(a),.92),y+r*sp(sin(a),.92),z))
   row.append(form(p,a,z,j))
  rows.append(row)
 return rows
def radial(a):return V((cos(a),sin(a),0))
def block():
 data={}
 def chest(p,a,z,j):
  low=gauss(z-1082,93);ch=gauss(z-1280,151)
  dr=(2+3*low)*sin(7*a+.016*z)+2.6*sin(10*a-.014*z)+1.3*cos(16*a+.009*z)
  dr+=low*(11*fold(z-1086+26*sin(2*a),10)+8*fold(z-1120-16*sin(a),11))
  dr+=ch*(5*gauss(a-.75,.3)*sin(z*.037)+3.1*sin(5*a+z*.01))
  dr+=4.8*fold(z-1385+27*sin(a*2),10)*cos(a)
  return p+radial(a)*dr+Z*(3.7*sin(3*a+.007*z)-79*sat((z-1383)/109)*gauss(a,.40))
 pat=[(973,122,169),(990,124,171),(1007,126,173),(1026,128,173),(1040,129,175),(1055,132,176),(1063,135,179),(1070,137,179),(1078,136,181),(1087,138,182),(1098,137,181),(1110,137,180),(1120,135,179),(1132,135,176),(1150,135,178),(1174,132,176),(1200,131,176),(1230,130,177),(1260,127,178),(1290,126,180),(1320,123,184),(1345,121,187),(1366,117,188),(1385,114,190),(1402,111,195),(1419,105,199),(1434,99,193),(1446,93,181),(1459,88,165),(1473,84,148),(1485,78,122),(1495,73,101),(1502,68,84)]
 data[0]=grid([(z,2+4*gauss(z-1090,92),0,w,r) for z,w,r in pat],48,chest)
 for s in signs:
  def limb(p,a,z,j):
   boot=gauss(z-182,79);knee=gauss(z-457,85);hip=gauss(z-798,117)
   f=sin(a)*s;h=z+28*f+7*s;front=sat(.52+.52*cos(a))
   d=(2.7+boot*2)*sin(a*6+.009*z+s)+2.3*cos(8*a-.022*z)+1.65*sin(3*a+z*.03)
   d+=boot*(13*fold(h-163,15)+14*fold(z-216-27*f,18)+7*fold(z-263+15*cos(a),13))
   d+=knee*(7.7*fold(z-448+20*f,12)+5*fold(z-497-18*f,11))*(1-front*.72)
   d+=hip*(7.5*fold(z-797+31*f,18)+10.3*fold(z-844+43*f,18))*front
   p+=radial(a)*d+Z*((3.5+7*boot+3*hip)*sin(a*2+z*.017+s)+2.3*sin(3*a))
   # Press the inside return flat where both pieces meet the fly.
   if z>780:
    t=sat((z-780)/119);t=t*t*(3-2*t)
    out=sp(max(0,f),.87);c=cos(a)
    cap=V((sp(c,.84)*(129+4*gauss(z-923,64))+(3*sin(a*7+.014*z)+3*cos(4*a))*c-2,s*(out*(181+5*sin(a*6+s+.017*z))-2.2+min(f,0)*2.2),z+3.5*sin(a*3+z*.012)))
    p=p.lerp(cap,t)
   return p
  spec=[(113,79,72),(122,80,72),(135,78,72),(148,78,71),(159,79,71),(171,77,68),(184,75,69),(197,75,68),(210,73,67),(222,74,69),(236,73,67),(251,70,66),(267,69,63),(282,68,64),(301,67,62),(323,67,63),(344,67,62),(368,67,62),(389,68,62),(410,66,61),(426,67,61),(441,66,62),(454,67,61),(468,68,62),(480,69,63),(498,71,64),(517,71,64),(538,74,65),(562,74,67),(591,77,69),(626,81,71),(669,86,76),(706,90,77),(746,94,80),(773,97,83),(789,101,86),(807,103,88),(822,105,90),(837,108,92),(856,109,94),(882,111,95),(911,112,94),(944,114,94),(978,117,91),(1014,119,91),(1040,122,90)]
  data[12+(s>0)]=grid([(z,13*gauss(z-471,133)-4-5*sat((z-650)/220),s*(113-26*sat((z-585)/278)),w,r) for z,w,r in spec],32,limb)
  def sleeve(p,a,z,j):
   elbow=gauss(z-1140,75)
   d=2.2*sin(a*6+z*.016+s)+2.3*sin(a*4-.032*z)+1.4*cos(a*7+z*.014)
   d+=elbow*(7.3*fold(z-1102+22*sin(a),11)+9*fold(z-1148+23*cos(a+s),12)+6*fold(z-1181-18*sin(2*a),13))
   d+=4.3*fold(z-1243+16*sin(a),16)+3.1*gauss(z-1317,58)*cos(4*a+z*.016)
   return p+radial(a)*d+Z*(3*sin(a*2+s+z*.016)-16*gauss(z-1410,51)*sin(a)*s-7*elbow*cos(a))
  profile=[(1016,48),(1034,56),(1050,57),(1063,60),(1071,61),(1082,64),(1090,65),(1101,64),(1113,64),(1127,64),(1140,63),(1152,62),(1165,63),(1176,63),(1188,61),(1204,62),(1223,61),(1247,61),(1267,60),(1285,60),(1305,60),(1329,59),(1356,60),(1385,59),(1403,56),(1417,53),(1431,49),(1441,40),(1450,30),(1457,10)]
  data[9+(s>0)]=grid([(z,70*sat((1160-z)/260)-5*gauss(z-1156,63),s*(295+55*sat((1160-z)/260)-104*sat((z-1160)/289)-16*gauss(z-1430,65)),r,r*.98) for z,r in profile],32,sleeve)
 return data

def press():
 data=block();sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=16;sc.gravity=(0,0,-9.81)
 cloth={};stats={}
 for k,raw in data.items():
  q=np.array(raw,'f')*.001;l,n,_=q.shape
  fs=[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(l-1) for i in range(n)]
  def add(name,pts):
   me=bpy.data.meshes.new(name);me.from_pydata(pts.reshape(-1,3).tolist(),[],fs);me.update()
   ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob);return ob
  # Collision mannequin has the same shoulder, ankle and pelvic stations, smoothed under the cloth.
  proxy=q.copy();center=q.mean(axis=1,keepdims=True)
  proxy[:,:,:2]=center[:,:,:2]+.854*(q[:,:,:2]-center[:,:,:2])
  for _ in range(3):
   proxy[1:-1]=(proxy[1:-1]*2+proxy[2:]+proxy[:-2])*.25
   proxy=(proxy*2+np.roll(proxy,1,axis=1)+np.roll(proxy,-1,axis=1))*.25
  obs=add('Body form '+str(k),proxy);obs.modifiers.new('Contact','COLLISION');obs.collision.thickness_outer=.002
  o=add('Cloth '+str(k),q);cloth[k]=o
  pin=o.vertex_groups.new(name='Waist and seam anchors')
  for j in range(l):
   z=q[j,:,2].mean()
   for i in range(n):
    f=.034
    if j<2 or j>l-3 or k==0 and (z<1.055 or z>1.42) or k>=12 and z>.845:f=1
    elif i in [0,n//4,n//2,3*n//4] or k in (9,10) and z>1.35:f=.46
    elif k>=12 and z<.18:f=.3
    pin.add([j*n+i],f,'REPLACE')
  md=o.modifiers.new('Gravity and seam tension','CLOTH');a=md.settings;a.quality=5;a.mass=.262;a.air_damping=3.2
  a.vertex_group_mass=pin.name;a.tension_stiffness=26;a.compression_stiffness=19;a.shear_stiffness=14;a.bending_stiffness=.42
  md.collision_settings.use_collision=True;md.collision_settings.distance_min=.002;md.collision_settings.collision_quality=3
  # Isolate each collision block, including the inside legs.
  coll=bpy.data.collections.new('Mannequin '+str(k));sc.collection.children.link(coll);coll.objects.link(obs);md.collision_settings.collection=coll
  md.point_cache.frame_start=1;md.point_cache.frame_end=16
 for frame in range(1,17):
  sc.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get()
  for o in cloth.values():o.evaluated_get(dg).data.vertices[0].co.copy()
  if frame%4==0:print('Drape',frame,flush=True)
 result={}
 for k,o in cloth.items():
  orig=np.array(data[k],'f')
  fitted=np.array([v.co[:] for v in o.evaluated_get(dg).data.vertices],'f').reshape(orig.shape)*1000
  diff=fitted-orig;length=np.linalg.norm(diff,axis=-1,keepdims=True);assert np.isfinite(diff).all()
  result[str(k)]=orig+diff*np.minimum(1,11/np.maximum(.01,length))
  stats[k]={'mean_mm':float(np.minimum(length,11).mean()),'peak_mm':float(length.max()),'clamped':int((length>11).sum())}
 print(stats,flush=True)
 np.savez_compressed(temp/'panels.npz',**result)
 (out/'drape.json').write_text(json.dumps(stats,indent=1))

def panels():
 with np.load(temp/'cut.npz') as f:return {int(k):[[V(p) for p in r] for r in f[k]] for k in f.files}
def lookup(rows,j,u,off=0):
 i=min(int(j),len(rows)-2);n=len(rows[0]);k=floor(u);p=rows[i][k%n].lerp(rows[i][(k+1)%n],u-k);q=rows[i+1][k%n].lerp(rows[i+1][(k+1)%n],u-k)
 return p.lerp(q,j-i)+off*radial(tau*u/n-pi)
def hem(rows,a,e,b):
 w=len(rows[0]);vals=[a,.65*a+.35*e,.35*a+.65*e,e]
 rr=[[lookup(rows,t,u,3.55) for u in range(w)] for t in vals]+[[lookup(rows,t,u,-.85) for u in range(w)] for t in vals[::-1]]
 connect(rr,[1,11,1,1,1,1,1,1],b)
def chest(rows):
 b=trunk
 # The yoke and sleeves are a single cut surface.
 for i in (12,36):tube([r[i] for r in rows[:21]],1.95,2,b,5)
 for j in (3,4):wire(smooth(rows[j]),1.65,2,b,5)
 for s in signs:
  def p(u,v,dx=0):
   ang=24+s*(1.49+u*4.35+.19*sin(3*v));j=13.45+v*8.45-u*(.58+1.39*v)-s*.23
   return lookup(rows,j,ang,2.4+dx+9.6*sin(pi*u)*sin(pi*v)+v*5+1.81*sin(u*8+v*3))
  grid=[[p(i/8,k/8) for i in range(9)] for k in range(9)]
  rim=sheet(grid,-X*3.2,2,b)
  wire(rim,1.56,2,b,5)
  for u in (.057,.945):sewing([p(u,j/9,1.04) for j in range(10)],.71,7,b,8.7)
  lid=[[p(i/9,.787+k*.119,5.1)-Z*(4.5*sin(i/9*pi)) for i in range(10)] for k in range(4)]
  edge=sheet(lid,-X*4,2,b);wire(edge,1.55,2,b,5)
  sewing([q+X*1+Z*3 for q in lid[0]],.75,7,b,8.5)
  for j in (1,8):stud(lid[1][j]+X*1.1,5.3,6,b,X,12)
  # Open lapels with substantial rolled returns.
  flap=[]
  for x,y,z,dx,dy,dz in [(-7,82,1520,6,19,-26),(31,76,1517,8,29,-24),(68,57,1504,7,38,-24),(91,34,1474,17,57,-23),(99,26,1432,13,39,-16),(122,6,1386,2,9,-7)]:
   flap.append([V((x+t*dx+6*sin(pi*t),s*(y+t*dy),z+t*dz+3.5*sin(pi*t))) for t in (0,.22,.55,.83,1)])
  flap=[smooth(r,False) for r in flap]
  for _ in range(2):flap=[list(r) for r in zip(*[smooth(col,False) for col in zip(*flap)])]
  edge=sheet(flap,V((-6,-3*s,-5)),0,b);wire(edge,3.25,2,b,8)
  sewing([r[6]+X*1.7 for r in flap],.8,7,b,8.7)
  stud(flap[12][4]+X*3,5.2,6,b,X,12)
  # Rear patch pockets double turned at the opening.
  rear=[[lookup(rows,15+j*.69,.1+s*(1.21+k*.81),2.92+3.3*sin(j*.5)) for k in range(9)] for j in range(8)]
  tube(rear[0],1.89,2,b,4)
 # Undershirt and standing collar.
 loft([(1387,0,0,100,99),(1436,4,0,96,93),(1462,5,0,83,88),(1475,5,0,80,80),(1481,6,0,76,75),(1475,6,0,60,61)],15,b,32)
 r=[]
 for x,y,z in [(98,107,1451),(91,99,1493),(84,90,1517),(82,85,1520),(75,80,1515),(68,76,1484)]:
  r.append([V((x*cos(a),y*sin(a),z-28*max(0,cos(a))**2)) for a in [.51+j*(tau-1.02)/32 for j in range(33)]])
 sheet(r,lambda p:V((p.x,p.y,0)).normalized()*-3.4,2,b)
 tube(r[2],2.3,2,b,5)
 path=[row[24]+X*4.1 for row in rows[:25]]
 stripe(path,25,2,b,Y,5)
 for s in signs:tube([p+X*2+Y*s*10.3 for p in path],1.6,2,b,4)
 for z in (13,16,19,22,24):stud(path[z]+X*3,5,6,b,X,10)
def trouser(rows,s):
 from mathutils.bvhtree import BVHTree
 b=leg(s)
 for _ in range(2):
  rows=rows[:2]+[[p.lerp((a+c)*.5,.35) for p,a,c in zip(rows[j],rows[j-1],rows[j+1])] for j in range(2,11)]+rows[11:]
 outer=[smooth(r) for r in rows]
 if s<0:
  # Slash and turn a slant pocket into the front panel. The two returns
  # close into a recessed pocket bag within the same trouser shell.
  slit=[];vv=[]
  for j in list(range(42))+[42,42.16,42.32,42.6,42.78,43,44,45]:
   row=[]
   for i in range(64):
    u=i/2;f=sat((u-7.85)/5.48)
    w=sin(pi*f)**.68
    n=radial(tau*u/32-pi)
    target=41.22+2.07*f
    d={42:-.22,42.16:-.085,42.32:-.01,42.6:.14,42.78:.22,43:.39}.get(j)
    if d is not None:
     h=j+sat(w*2.8)*(target+d-j)
    elif j<42:h=j+sat(w*2.8)*sat((j-37)/5)*(target-.22-42)
    else:h=j+sat(w*2.8)*sat((45-j)/2)*(target+.39-43)
    extra={42:7,42.16:10.6,42.32:6.7,42.6:-19,42.78:-5,43:.2}.get(j,6.2*gauss(j-41,1.88))
    p=lookup(outer,h,i)+w*extra*n
    row.append(p)
   vv.append(j/45);slit.append(row)
  skin(slit,12,b,vv=vv)
  lip=slit[43][16:27]
  tube(lip,2.75,2,b,6)
  sewing([p+radial(tau*(i+16)/64-pi)*1.6-Z*4.8 for i,p in enumerate(lip)],.73,7,b,8.8)
 else:skin(outer,13,b)
 def surface(grid,wrap):
  m=len(grid[0]);return BVHTree.FromPolygons([p for r in grid for p in r],[(j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i) for j in range(len(grid)-1) for i in range(m-1+int(wrap))])
 twill=surface(outer,True)
 tube([r[16+s*8]+Y*s*1.25 for r in rows],2.16,2,b,5)
 for j in (1,2):wire(rows[j],1.75,2,b,5)
 hem([smooth(r) for r in rows],11.9,15.05,b)
 def repair(u,v):
  k=16+(.31 if s<0 else -.24)+u*((5.12 if s<0 else 4.72)-.71*abs(v)**5)+.23*sin(v*3+s)
  j=22.82+s*.31+v*((5.74 if s<0 else 5.21)-.43*abs(u)**4)+.39*u*s
  return lookup(rows,j,k,4.27+1.13*sin(4*u+2*v)+.72*sin(v*8))
 grid=[[repair(k/6-1,j/6-1) for k in range(13)] for j in range(13)]
 leather=surface(grid,False)
 border=sheet(grid,lambda p:-V((p.x-9,p.y-113*s,0)).normalized()*4,3 if s<0 else 8,b)
 wire(border,1.65,8,b,5)
 for i,p in enumerate(border):
  if i%17==2:continue
  q=border[(i+1)%len(border)];n=V((p.x-9,p.y-113*s,0)).normalized();t=(q-p).normalized();perp=n.cross(t)
  a=p.lerp(q,.53);skew=perp*(3.85+.54*sin(i*3))+t*(1.03+.85*sin(i*1.379+s))
  if skew.dot(grid[6][6]-a)<0:skew=-skew
  inside=leather.find_nearest(a+skew)[0]
  outside=twill.find_nearest(a-skew)[0]
  tube([inside-n*2.9,inside+n*.42,a+n*1.84,outside+n*.38,outside-n*3.2],.9,7,b,5)
 if s<0:
  tube([p+X*1.5 for p in grid[6]],1.52,8,b,4)
  sewing([p+X*2.8 for p in grid[6]],.7,7,b,9)
  tube([r[16]+X*1.4 for r in rows[38:]],2,2,'pelvis',6)
 # Gusseted cargo and rear wallet pockets are sewn directly onto the pressed leg.
 for k,j,width,height,fill in [(16+s*8,28.5,3.5,5.1,6 if s>0 else 7),(0,39.2,3.1,4.4,6)]:
  def pt(a,t,h):
   u=k+a*width
   if not k:u=s*(2.9+a*2.63)
   return lookup(rows,j+height*t+.17*sin(3*a+s),u,h-1.4+fill*cos(a*pi*.5)*sin(2.88*t))
  r=[[pt(i/4-1,l/6,2.8) for i in range(9)] for l in range(7)]
  n=Y*s if k else -X
  line=sheet(r,-n*6,2,b);wire(line,1.67,2,b,4)
  lid=[[pt(i/4-1,l,6.8) for i in range(9)] for l in (.80,.89,1.04,1.13)]
  line=sheet(lid,-n*4,2,b);wire(line,1.4,2,b,4)
  for p in [lid[1][1],lid[1][-2]]:stud(p+n*1.55,4,6,b,n,8)
def sleeve(rows,s):
 b=arm(s)
 # Underlay the set-in sleeve. This closed return follows the humeral socket
 # while the outer cloth interpolates into the yoke above it.
 aft='upperarm'+side(s)
 # Mobile internal gusset lives inside the continuous armscye.
 oval((0,s*196,1413),(33,31,26),9+int(s>0),aft,13,8)
 if s<0:
  # Concealed elbow return, attached to the upper sleeve at the armature hinge.
  def elbow_return(q):
   groups=b(q)
   return {key:.87*w+(.13 if key==aft else 0) for key,w in groups.items()}
  oval((0,-294,1167),(29,29,40),9,elbow_return,13,8)
 # Armscye sewn into the torso in seams.sew_yoke.
 # The safety band is bonded to the sleeve loops in sew_yoke.
 # A stitched set-in seam replaces the circumferential shoulder band.
 # The continuous set-in cord follows the yoke vertices in sew_yoke.
 # Rolled hem has a turned inner wall. The fold winds slightly towards the outside.
 cuff=[]
 for j,(z,r) in enumerate([(1009,48),(1010,55),(1015,61),(1026,66),(1041,68),(1052,65),(1059,69),(1068,68),(1076,63),(1076,56),(1061,51),(1023,44)]):
  row=[]
  for a in sampleloop(36):
   rr=r+4*sin(3*a+s+.4*j)+1.81*cos(6*a+.7*j)+1.35*sin(a*8)
   p=V((36-.232*(z-1020)+rr*cos(a),s*(326-.204*(z-1020))+rr*.965*sin(a),z+7.7*sin(a)*s+4.3*cos(2*a+s)+3*sin(a*3+.2*j)))
   if s<0:
    p.x-=rr*.081*cos(a);p.y-=rr*.08*sin(a)
   row.append(p)
  cuff.append(row)
 connect(cuff,8,b)
 for k in (2,6):wire(cuff[k],1.9,2,b,5)
 sewing(cuff[3]+[cuff[3][0]],.8,7,b,9)
 fore=[(877,74,354,31,28),(899,71,350,34,31),(916,67,348,34,31),(935,64,344,35,32),(961,57,338,37,34),(985,48,333,39,36),(1006,41,329,42,38),(1030,34,323,43,39),(1064,24,316,39,35),(1083,18,311,30,28)]
 loft([(z,x,y*s,r,w) for z,x,y,r,w in fore],14,b,28,.94,lambda p,j,a:p+radial(a)*(1.06*cos(3*a+.021*p.z)+1.2*gauss(a-1*s,.22)))
def build():
 q=panels()
 begin();sew_yoke(q);chest(q[0])
 for s in signs:sleeve(q[9+int(s>0)],s)
 close('Boiler','spine_03',(0,0,1416),'Drill')
 begin()
 for s in signs:trouser(q[12+int(s>0)],s)
 close('Drill','pelvis',(0,0,998),'Drill')
