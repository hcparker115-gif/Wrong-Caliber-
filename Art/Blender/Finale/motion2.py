from math import *
from copy import deepcopy
def posed(name,rows,fit,u):
 result=deepcopy(rows);links=deepcopy(fit['runtimeLines'])
 for r in result:
  key=r['mesh'][len(name)+1:]
  if key in ('PinL_Lens','PinR_Lens'):r['scale'][2]=1+1.5*u
  if name=='FP_Churn' and 'Skirt' in key:r['position'][2]-=[20,40,65][int(key[5])-1]*u
  if name=='FP_Bag' and key in ('Bladder','Seam_Lens'):r['scale'][2]=.825+.175*u
  if name=='FP_Jack':
   h=177+45*u;a=sqrt(333**2-h**2)/2;s=-1 if 'Port' in key else 1
   if key.startswith(('Arm','Slide','Port_','Starboard_')):
    r['position'][0]=s*a
    if key.startswith('Arm'):r['pitch']=s*degrees(asin(h/333))
   if key.startswith(('Shoe','Heel','Sole_')):
    r['position'][2]=-54-h
    if key.startswith('Heel'):r['position'][0]=-s*a
   if key=='Cross':r['position'][2]=-54-h/2
 if name=='FP_Jack':
  for l in links:
   if l['kind']=='lower chain':
    for sign,k in zip((-1,1),['start','end']):l[k][0]=sign*.64*a;l[k][2]=-54-.82*h
    # Parabola with length 186. Its low point stays above the moving shoe.
    span=1.28*a;lo=0.;hi=100.
    for _ in range(30):
     sag=(lo+hi)/2;q=4*sag/span
     if span*.5*(sqrt(1+q*q)+asinh(q)/q)<186:lo=sag
     else:hi=sag
    l['via'][0][2]=-54-.82*h-sag
 return result,links
