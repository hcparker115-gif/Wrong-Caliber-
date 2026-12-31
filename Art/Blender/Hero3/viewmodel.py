from fabricate import *
def build():
 for cloth in [True,False]:
  begin()
  for s in signs:
   b='hand'+side(s);origin=V((226,0,-36) if s>0 else (-4,0,-66))
   def local(q):
    x,y,z=q;return origin+V((y,-x,-z) if s>0 else (x+y*.16,-z,y))
   wrist=local((-69,-5,23));elbow=V((-448,225 if s>0 else -190,-267))
   d=(elbow-wrist).normalized();u=d.cross(Z).normalized();v=u.cross(d)
   def ring(t,r,k):
    return [wrist+d*t+(u*cos(a)+v*sin(a))*(r+k*(1.4*sin(4*a+t*.08)+2.3*sin(3*a+t*.03)+2*cos(6*a-t*.05)))+d*(k*4*sin(a*2+t*.034)) for a in sampleloop(32)]
   if cloth:
    rows=[ring(t,r,k) for t,r,k in [(-14,31,0),(60,36,.12),(93,38,.18),(119,42,.25),(148,44,.26),(173,44,.4)]]
    skin(rows,14,b)
    rolls=[ring(t,r,1) for t,r in [(127,45),(130,57),(137,62),(146,64),(158,62),(166,66),(177,67),(185,58),(178,52),(165,47)]]
    connect(rolls,8,b);wire(rolls[2],2,2,b);wire(rolls[6],1.6,2,b);sewing(rolls[3]+[rolls[3][0]],.84,7,b)
    sleeve=[ring(t,59+7*sat((t-155)/290)+4*cos(.1*t)+1.9*cos(.242*t),1.55) for t in range(154,650,11)]
    skin(sleeve,9+int(s>0),b);tube([row[15] for row in sleeve],2,2,b,6)
    band=[]
    for j in [18,19,20,21,22,23,24,24,18]:
     row=sleeve[j]
     band.append([p+(p-wrist-d*(p-wrist).dot(d)).normalized()*(2.1 if len(band)<7 else -1.4) for p in row])
    connect(band,[1,1,11,11,1,1,1,1,1],b)
   else:
    path=[local((x,-2,23)) for x in [-89,-68,-41,-17,2,13]]
    tube(path,[30,34,40,45,41,32],8,b,24,.57,Z if s>0 else Y)
    cuff=[ring(t,r,.3) for t,r in [(-24,34),(-18,39),(-5,40),(14,39),(38,41),(44,43),(51,41)]]
    skin(cuff,1,b);wire(cuff[1],2.5,3,b);wire(cuff[-1],2,3,b)
    for i in range(4):
     y=31-i*21
     path=[local((x,y,z)) for x,z in [(-21,24),(-6,28),(7,28),(21,21),(29,5),(26,-15),(14,-26),(-6,-27),(-15,-20)]]
     if i==0 and s<0:path=[local((x,y,z)) for x,z in [(-21,24),(-6,28),(12,28),(28,25),(39,22),(50,20),(58,18),(63,16)]]
     tube(path,([13,13,12,11,11,10.8,10.6,9,5] if len(path)==9 else [13,12,12,11,11,10,9,5]),8,b,12,1.03,X if s>0 else Z)
     tube([q+(X if s>0 else -Z)*8 for q in path],.94,3,b,5)
    tube([local(q) for q in [(-54,12,22),(-49,32,12),(-37,43,-7),(-21,44,-23),(-4,43,-26),(9,44,-23)]],[21,20,17,14,13,8],3,b,12)
  ob=close('FP_Boiler' if cloth else 'FP_Hide','root',(0,0,0),'Drill' if cloth else 'Leather');ob.hide_render=True;ob.hide_set(True)
