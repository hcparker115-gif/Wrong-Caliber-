import random
random.seed(839)
portrait();bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
inv=(arm.pose.bones['pelvis'].matrix@arm.data.bones['pelvis'].matrix_local.inverted()).inverted()
trees={k:BVHTree.FromObject(parts[k],dg) for k in ['Drill','Pouch','Belt','Chain','Clip','Rag','Cup']}
def score(par):
 x,y,z,dx,dy,ang,pole=par
 portrait((x,y,z),(dx,dy,-.79),ang,pole);bpy.context.view_layer.update()
 hand=parts['Glove_r'].evaluated_get(dg)
 ht=BVHTree.FromObject(parts['Glove_r'],dg)
 hits={k:len(ht.overlap(trees[k])) for k in list(trees)[1:]}
 loc=np.array([list(inv@hand.data.polygons[i].center*1000) for i,j in ht.overlap(trees['Drill'])])
 if len(loc)<32:return 20000,[],hits
 a,b,c=loc.T
 ideal=924+.38*a+.27*(b+178)
 penalty=abs(c-ideal)
 tip=inv@arm.pose.bones['middle_03_r'].tail*1000
 cost=penalty.mean()+.55*np.quantile(penalty,.97)+abs(a.mean()-54)*.76+max(0,-tip.y-95)*1.2+max(0,tip.x-97)*1.5+max(0,tip.z-906)
 return float(cost+sum(17+min(230,h)*.5 for h in hits.values() if h)),[np.int32(q).tolist() for q in (loc.min(0),loc.max(0),tip)],hits
best=[]
for i in range(340):
 if i<95:
  p=[random.uniform(*bounds) for bounds in [(38,93),(-235,-191),(928,992),(-.31,.49),(.58,1.43),(-65,58),(.25,1.37)]]
 else:
  p=[v+random.uniform(-d,d)*(1-i/420) for v,d in zip(random.choice(best[:9])[1],(21,19,19,.26,.25,24,.31))]
 p=tuple(round(v,3) for v in p)
 result,stats,hits=score(p)
 if not best or result<best[0][0]:print('fit',i,round(result,2),p,stats,hits,flush=True)
 best.append((result,p));best.sort()
