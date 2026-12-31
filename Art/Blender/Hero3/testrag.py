exec((__import__('pathlib').Path(__file__).parent/'clearance.py').read_text().split('results=[]')[0])
poses=[np.fromfile(tmp/f'p{j}.dat','f').reshape(-1,3).astype('d') for j in range(39)]
bind=poses[0];i=items['Belt'][1];orig=bind[items['Rag'][1]]
inv=np.linalg.pinv(np.c_[bind[i],np.ones(len(i))])
Ms=[inv@pos[i] for pos in poses]
for y in [-196,-207,-218]:
 r=orig.copy();t=(910-r[:,2])/210
 r[:,0]+=35-18*t
 r[:,1]=y+.25*(orig[:,1]+121+49*t)-13*t
 s=np.c_[r[::5],np.ones(len(r[::5]))]
 for k in ('Drill','Cup','Pouch','Glove_r'):
  hits=[test(s@M,pos[items[k][0]]) for M,pos in zip(Ms,poses)]
  print(y,k,sum(hits),max(hits),[j for j,e in enumerate(hits) if e][:10])
