"""Smoked laminate. Fracture coordinates in the same chart as the visor panel."""
import numpy as np,cv2
def glass(u,v,rng):
 def sat(v):return np.clip(v,0,1)
 def noise(n):return cv2.resize(rng.standard_normal((n,n),dtype='f'),(1024,1024),interpolation=cv2.INTER_CUBIC)
 def poly(points,w):
  coords=np.round((np.array(points)*.46+.5)*1023).astype('int32')
  cv2.polylines(line,[coords],False,255,w,cv2.LINE_AA)
 line=np.zeros_like(u,dtype=np.uint8)
 for i,points in enumerate([[(-1,.61),(-.73,.48),(-.65,.51),(-.4,.17),(-.18,.29),(.36,-.57),(.51,-.49),(.81,-1)],[(-.4,.17),(-.45,-.18),(-.72,-.35),(-.87,-1)],[(-.4,.17),(-.23,.42),(-.26,.69),(-.11,1)],[(-.4,.17),(.21,.06),(.27,.24),(.79,.41),(1,.64)],[(.36,-.57),(.24,-.25),(.53,-.19)],[(-.4,.17),(-.53,.11),(-.66,.18),(-.79,.12)],[(-.4,.17),(-.58,-.09),(-.56,-.18)],[(-.26,.69),(-.52,.87)],[(-.72,-.35),(-.88,-.32)],[(-.18,.29),(-.19,.6)],[(-.44,.27),(-.36,.31),(-.23,.22),(-.26,.14),(-.42,.04),(-.52,.12),(-.44,.27)]]):
  poly(points,3 if i==0 else 2 if i<4 else 1)
 for j in range(72):
  t=rng.uniform(-3.14,3.14);r=rng.uniform(.012,.15);x,y=-.4+np.cos(t)*r,.17+np.sin(t)*r
  poly([(x,y),(x+np.cos(t+.42)*r*.43,y+np.sin(t+.42)*r*.43)],1)
 crack=line.astype('f')/255
 a,b,c,d=noise(8),noise(26),noise(177),noise(813)
 edge=np.minimum.reduce([u,1-u,v,1-v])
 dust=sat(.67-edge*4+.14*a+.113*b+.17*c+.15*d)
 fine=0*crack
 for j in range(38):
  x=rng.random();y=rng.random()
  fine+=np.exp(-((u-x+(v-y)*rng.uniform(-1,2))/.00068)**2-((v-y)/rng.uniform(.003,.09))**2)
 ht=-.68*crack+.023*d*dust-.21*fine
 dy,dx=np.gradient(ht);norm=np.stack([-dx,-dy,1+0*u],2)
 norm/=np.linalg.norm(norm,axis=2,keepdims=True)
 value=(65*dust+160*crack+34*fine+2*a+3*b+2*d)
 rgb=np.array([26,23,19],'f')+value[...,None]+np.array([-8,-3,3],'f')*dust[...,None]
 return rgb,norm,sat(.139+.07*b+.032*d+.47*dust+.33*crack+.41*fine)