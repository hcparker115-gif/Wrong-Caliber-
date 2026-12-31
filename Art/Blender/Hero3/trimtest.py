exec((__import__('pathlib').Path(__file__).parent/'testrag.py').read_text().split('for y in [-196')[0])
for shift in [22,32,42,52]:
 cup=bind[items['Cup'][0]].copy()+np.array([5,4,-shift])
 chain=bind[items['Chain'][1]].copy()
 chain[:,0]+=shift*.55;chain[:,1]-=shift*.55
 for k in ('Glove_r','Rag','Pouch'):
  hits=[test(pos[items[k][1]][::2],(cup@M[:3,:]+M[3,:])) for M,pos in zip(Ms,poses)];print('cup',k,shift,sum(hits),max(hits),flush=True)
 r=np.c_[chain[::2],np.ones(len(chain[::2]))]
 hits=[test(r@M,pos[items['Drill'][0]]) for M,pos in zip(Ms,poses)];print('chain',shift,sum(hits),flush=True)
