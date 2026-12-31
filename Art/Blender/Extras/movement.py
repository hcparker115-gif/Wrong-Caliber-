# Inject three new stances into the existing analytic two-bone solver.
extra={'Waiting':(150,0),'Leaning':(180,0),'Talking':(120,0)}
CLIPS.update(extra)
stance="""
 if name in ('Waiting','Talking','Leaning'):
  lean=name=='Leaning';talk=name=='Talking'
  offset=V((6+4*sn,-49+5*cs if lean else 16+11*sn,-24+3*cs if lean else -14+2*sn))
  roll=(10+1.6*sn if lean else -2+1.8*cs)
  yaw=(-7+2*cs if lean else 4*sin(phase-.44) if talk else -4+6*sn)
  tilt=(8+sn if lean else 4+1.5*sin(2*phase-.36) if talk else 2.1+sn)
"""
look="""
 if name in ('Waiting','Talking','Leaning'):
  rot['head']=Q(Z,(10*sn+4*sin(2*phase) if not talk else 7*sn))@Q(Y,(3+4*sin(2*phase-.9) if talk else -2+2*cos(phase)))@Q(X,4 if lean else -2*cs)
"""
hands="""
  if name in ('Waiting','Talking','Leaning'):
   foot=Q(Z,s*8)
   pole=V((-.78,.93*s,-.55));curl=14+3*s+3*sn
   target=shoulder+V((49+12*sn,124*s,-534+7*cs));direction=V((.15,-s*.17,-.97))
   if lean and s<0:
    target=V((260,-459,1066));direction=V((1,-.04,-.22));curl=6
   if lean and s>0:
    target=V((103,302,959+7*sn));direction=V((.13,-.21,-1))
   if talk:
    gesture=sin(2*phase+.92*s)*.59+sin(phase+.45*s)*.41
    target=V((348+55*gesture,s*(245+57*cs+29*gesture),1190+116*gesture+44*s*sn))
    direction=V((.9,-s*(.42+.27*cs),.44+.61*gesture));curl=15-9*gesture
"""
src=inspect.getsource(motion.pose).replace(' total=Q(Z,yaw)',stance+' total=Q(Z,yaw)').replace(" positions={'root'",look+" positions={'root'").replace("  chain('upperarm'+a",hands+"  chain('upperarm'+a")
src=src.replace("  chain('thigh'+a","  if name in ('Waiting','Talking','Leaning'):ankle.x=-21*s;ankle.y=127*s;foot=Q(Z,s*8)\n  chain('thigh'+a")
src=src.replace("rot['hand'+a]=hand","hand=hand@Q(Z,-s*(54+16*sn) if name=='Talking' else 0);rot['hand'+a]=hand")
exec(src,vars(motion))
