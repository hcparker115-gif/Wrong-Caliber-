"""One closed skirt blank. A convex blend of graded folds lifts the whole sheet.
Angles are sampled from the actual knee paths, in the unrotated pelvis frame."""
from fabricate import *
grades=[16,32,48,64,80,92]
layers=[(i,j) for i in grades for j in (-1,0,1)]
names=['Hide_%02d_%s'%(i,('R','Both','L')[j+1]) for i,j in layers]+['Hide_Splay']
paths=json.loads((here/'swingpaths.json').read_text())
def values(clip,t):
 w=[0.]*len(names)
 if clip not in paths:return w
 curve=paths[clip];row=curve[min(len(curve)-1,round((len(curve)-1)*t))]
 angles=[max(0,degrees(atan2(row[i],930-row[i+2]))-4) for i in (0,6)]
 a=max(angles);low=min(angles)
 if clip in ('Idle','Pistol','Wave','Point','LongGun','Drone','Reload'):a*=.38
 a=min(92,a)
 bias=sat((max(angles)-low)/32)*(.91 if clip!='Ladder' else .74)
 lead=-1 if angles[0]>angles[1] else 1
 prev=0
 for j,angle in enumerate(grades):
  if a<=angle:
   f=(a-prev)/(angle-prev)
   for k,v in ((j,f),(j-1,1-f)):
    if k<0:continue
    w[k*3+1]=v*(1-bias);w[k*3+1+lead]=v*bias
   break
  prev=angle
 w[-1]=sat((max(abs(row[1]),abs(row[7]))-146)/110)
 # Blender snaps very small driver weights to zero. Store exactly the same
 # inactive samples in the exported curves and the source action.
 return [v if round(v,7)>.0001 else 0. for v in w]
def pose(arm,name,t):
 if 'Hide_Splay' not in arm:return
 for k,v in zip(names,values(name,t)):arm[k]=float(v)
 arm.update_tag()
def setkeys(ob,arm,drivers):
 ob.shape_key_add(name='Basis',from_mix=False)
 p=np.empty(3*len(ob.data.vertices),'f');ob.data.vertices.foreach_get('co',p)
 x,y,z=(p.reshape(-1,3)*1000).T
 def clamp(u):return np.clip(u,0,1)
 def ease(u):
  a=clamp(u);return a*a*(3-2*a)
 d=930-z
 for idx,name in enumerate(names):
  sh=ob.shape_key_add(name=name,from_mix=False)
  if idx==len(layers):
   a=x;b=y+np.sign(y)*ease((866-z)/293)*ease((abs(y)-55)/154)*73;c=z
  else:
   angle,lead=layers[idx]
   # Ease into the loaded knee from the trailing one. The tab at the waist stays fastened.
   v=ease((1020-z)/154)
   t=np.radians(angle)*(1-(.47*ease((-lead*y-20)/163) if lead else 0))
   xc=x+(.071*abs(y)+5)*v
   a=x+v*(xc*np.cos(t)+d*np.sin(t)-x)
   c=z+v*(xc*np.sin(t)-d*np.cos(t)+d)
   b=y+np.sign(y)*ease((965-z)/275)*ease((abs(y)-93)/135)*11*np.sin(t)
   # Bend the last 12cm back down over the kneecap when seated.
   lip=ease((509-z)/153)*np.sin(t)**3
   a-=25*lip;c-=84*lip
   fold=np.sin(t)**2
   L=ease((1030-z)/100)
   # Gather behind the pouch. Clamp the lap around, rather than through, the upper thighs.
   a+=fold*(75*ease((z-733)/166)*L+30*ease((z-775)/90)*ease((abs(y)-80)/95))
   c-=fold*ease((865-z)/148)*47
   c-=fold*ease((z-712)/121)*ease((1007-z)/66)*ease((148-abs(y))/57)*(42+39*np.exp(-((z-859)/39)**2))
   c+=fold*ease((abs(y)-148)/50)*ease((z-603)/80)*22
   b-=np.sign(y)*ease((abs(y)-71)/127)*ease((z-600)/130)*ease((1033-z)/119)*(46+18*fold)*min(1,angle/24)
  sh.data.foreach_set('co',(np.column_stack((a,b,c))*.001).astype('f').ravel())
  if drivers:
   var=sh.driver_add('value').driver;var.type='AVERAGE'
   v=var.variables.new();v.name='fold';v.type='SINGLE_PROP';v.targets[0].id=arm;v.targets[0].data_path='["'+name+'"]'
def setup(arm,save=False):
 for k in names:arm[k]=0.
 ob=parts['02_SplitApron']
 if not ob.data.shape_keys:setkeys(ob,arm,True)
 else:
  for d in ob.data.shape_keys.animation_data.drivers:d.driver.variables[0].targets[0].id=arm
 if save:
  manifest=dict(fps=30,channels=names,clips={})
  for clip,(n,_) in CLIPS.items():
   rows=[[round(v,7) for v in values(clip,j/n)] for j in range(n+1)]
   manifest['clips'][clip]=rows
   action=bpy.data.actions['A_'+clip];arm.animation_data_create().action=action
   for j,w in enumerate(rows):
    for k,v in zip(names,w):
     if v==0 and 0<j<n and not rows[j-1][names.index(k)] and not rows[j+1][names.index(k)]:continue
     arm[k]=float(v);arm.keyframe_insert(data_path='["'+k+'"]',frame=j+1,group='Split hide')
   arm.animation_data_clear()
  (out/'Modules/02/ApronCurves.json').write_text(json.dumps(manifest,separators=(',',':')))
  pose(arm,'Bind',0)
