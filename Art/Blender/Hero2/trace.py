"""Orthographic registration of the retopo cage, using measured landmarks on the supplied sheet."""
from pathlib import Path
import sys,os,json
import numpy as np
stage=int(sys.argv[1])
folder=Path(os.environ['TEMP'])/'wc2_ellis'
pack=np.load(folder/('sculpt%d.npz'%stage))
xyz=pack['points'];f=json.loads((folder/('faces%d.json'%stage)).read_text())
links=np.unique(np.array([sorted((face[k-1],face[k])) for face in f for k in range(len(face))]),axis=0)
a,b=xyz[links].transpose(1,2,0)
xs=[];ys=[];errors={}
# reference manual tracings. Rear scalp includes the outer curls.
for view,axis,origin,points in [
 ('front',1,210,[(28,135,289),(60,106,313),(94,89,323),(130,82,331),(160,91,324),(185,83,331),(210,81,333),(238,90,318),(265,121,296),(288,126,290),(329,127,289),(367,126,290),(405,102,322)]),
 ('profile',0,936,[(28,873,1025),(60,827,1061),(94,806,1081),(130,788,1095),(158,783,1090),(180,784,1112),(205,790,1135),(218,798,1131),(230,806,1112),(247,819,1128),(256,826,1125),(273,842,1126),(287,855,1118),(309,863,1121),(324,863,1117),(352,861,1034),(372,856,1031),(397,841,1016)])]:
 trace=[]
 for z in range(9,424):
  m=(a[2]>=-z)!=(b[2]>=-z)
  if not m.any():continue
  t=(-z-a[2,m])/(b[2,m]-a[2,m])
  p=origin+a[axis,m]+t*(b[axis,m]-a[axis,m])
  trace.append([z,float(p.min()),float(p.max())])
 np.savetxt(folder/(view+str(stage)+'.csv'),trace,fmt='%.3f',delimiter=',')
 xx=np.array(trace)
 err=np.array([[z,float(l-xx[xx[:,0]==z,1][0]),float(r-xx[xx[:,0]==z,2][0])] for z,l,r in points])
 errors[view]={'mean_absolute_outline_px':float(np.mean(np.abs(err[:,1:]))),'reference_minus_model_px':np.round(err,1).tolist()}
 print(view,errors[view]['mean_absolute_outline_px'],np.round(err[:,2],1))
(Path(__file__).resolve().parents[2]/'ExportHero2'/'Ellis'/('fit_%d.json'%stage)).write_text(json.dumps(errors,indent=2))
