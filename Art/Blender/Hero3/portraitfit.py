# A first-frame glove collision in Fall warranted checking the whole clip.
results=[]
for j in range(CLIPS['Fall'][0]+1):
 motion.pose(arm,'Fall',j/CLIPS['Fall'][0]);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 hand=BVHTree.FromObject(parts['Glove_r'],dg)
 counts={k:len(hand.overlap(BVHTree.FromObject(parts[k],dg))) for k in ['Pouch','Chain','Cup','Clip','Rag']}
 rag=BVHTree.FromObject(parts['Rag'],dg)
 hits={k:len(rag.overlap(BVHTree.FromObject(parts[k],dg))) for k in ['Pouch','Cup','Drill','Belt','Glove_r']}
 m=parts['Rag'].evaluated_get(dg).data
 pos=np.array([v.co[:] for v in m.vertices])*1000
 gap=pos[:19].mean(0)-pos[342:361].mean(0)
 if any(hits.values()) or j==CLIPS['Fall'][0]:print('Fall',j+1,hits,gap,flush=True)
 results.append({'frame':j+1,'glove_r_overlaps':counts,'rag_overlaps':hits,'rag_drop_mm':gap.round(2).tolist()})
(out/'FallSweep.json').write_text(json.dumps(results,indent=1))
print('Fall swept',len(results),'overlaps',sum(sum(s['glove_r_overlaps'].values()) for s in results),flush=True)
