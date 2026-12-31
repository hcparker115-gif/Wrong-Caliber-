# A first-frame glove collision in Fall warranted checking the whole clip.
results=[]
for j in range(CLIPS['Fall'][0]+1):
 motion.pose(arm,'Fall',j/CLIPS['Fall'][0]);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 hand=BVHTree.FromObject(parts['Glove_r'],dg)
 counts={k:len(hand.overlap(BVHTree.FromObject(parts[k],dg))) for k in ['Pouch','Chain','Cup','Clip','Rag']}
 results.append({'frame':j+1,'glove_r_overlaps':counts})
(out/'FallSweep.json').write_text(json.dumps(results,indent=1))
print('Fall swept',len(results),'overlaps',sum(sum(s['glove_r_overlaps'].values()) for s in results),flush=True)
