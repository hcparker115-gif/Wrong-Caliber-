"""The right wrist pushes the feed loop across when it passes under the rifle."""
from fabricate import *
key='AirLine_Clearance'
def value(name):return .886 if name=="Drone" else float(name in ('Sit','Drone','LongGun','Reload'))
def pose(arm,name):
 if key in arm:arm[key]=value(name);arm.update_tag()
def shape(o,drivers=True,rest=None):
 global lookup,delta
 from mathutils.kdtree import KDTree
 p=np.empty(3*len(o.data.vertices),'f');o.data.vertices.foreach_get('co',p);p=p.reshape(-1,3)
 if drivers:
  target=p.copy();p[:len(rest)]=rest
  o.data.vertices.foreach_set('co',p.ravel());o.data.update();delta=target-p
  lookup=KDTree(len(p))
  for i,q in enumerate(p):lookup.insert(q,i)
  lookup.balance()
 else:
  target=p.copy()
  for i,q in enumerate(p):
   ns=lookup.find_n(q,4);wt=np.array([1/(d*d+1e-11) for _,k,d in ns])
   target[i]+=np.average([delta[k] for _,k,d in ns],axis=0,weights=wt)
 o.shape_key_add(name='Basis',from_mix=False);g=o.shape_key_add(name=key,from_mix=False)
 g.data.foreach_set('co',target.ravel())
 if drivers:
  drv=g.driver_add('value').driver;drv.type='AVERAGE';t=drv.variables.new();t.type='SINGLE_PROP';t.targets[0].id=o.parent;t.targets[0].data_path='["'+key+'"]'
def setup(arm,save):
 arm[key]=0.
 ob=parts['04_AirLine']
 for d in ob.data.shape_keys.animation_data.drivers:d.driver.variables[0].targets[0].id=arm
 if save:
  manifest=dict(fps=30,channels=[key],clips={})
  for clip,(n,_) in CLIPS.items():
   manifest['clips'][clip]=[[value(clip)]]*(n+1)
   arm.animation_data_create().action=bpy.data.actions['A_'+clip]
   for j in (1,n+1):
    arm[key]=value(clip);arm.keyframe_insert(data_path='["'+key+'"]',frame=j,group='Feed loop')
   arm.animation_data_clear()
  (out/'Modules/04/HoseCurves.json').write_text(json.dumps(manifest,separators=(',',':')))
 arm[key]=0.;arm.update_tag()
