light(1.15)
cases=[
 ('Back','Idle',.2,(0,0,898),153,2,782,1470,1910),
 ('Shoulder','Ladder',.25,'upperarm_r',-38,13,800,742,497),
 ('Reach','Push',.25,'upperarm_r',-125,16,776,715,497),
 ('Relaxed','Idle',.32,'upperarm_r',-32,12,752,744,465),
 ('Seat','Crouch',.25,'pelvis',153,-17,906,762,685),
 ('Crotch','Crouch',.25,'pelvis',26,-19,904,736,660),
 ('KneeBack','Walk',.65,'calf_r',-156,3,700,762,422),
 ('PouchRear','Wave',.5,'pelvis',-137,6,801,815,456),
 ('PouchInside','Idle',.45,'pelvis',133,-10,764,834,432)]
for name,act,t,station,az,el,w,hh,span in cases:
 if job=='joint' and name not in ('Shoulder','Reach','Seat','Relaxed'):continue
 motion.pose(arm,act,t);bpy.context.view_layer.update()
 if type(station)==str:
  c=arm.pose.bones[station].head*1000
  if name in ('PouchRear','PouchInside'):c+=V((42,-222,-46))
  if name=='PouchInside':
   for k,o in parts.items():o.hide_render=k not in ('Belt','Pouch','Cup','Chain','Clip','Rag')
  if name=='Seat':c+=V((-62,0,-6))
  if name=='Crotch':c+=V((81,0,-13))
  if name in ('Reach','Shoulder','Relaxed'):c+=V((0,0,-42))
 else:c=station
 shot(name,c,az,el,w,hh,span,5 if job=='joint' else 8)
